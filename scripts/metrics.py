"""Records what each jdd run cost and what it found.

Tokens come from the Claude Code transcripts, so recording costs the agent almost nothing.
Costs are estimates at API list prices.
"""
import argparse
import glob
import json
import os
import statistics
import sys
import uuid
from collections import defaultdict
from datetime import datetime, timezone

HOME = os.path.expanduser("~")
DATA_DIR = os.environ.get("JDD_METRICS_DIR") or os.path.join(HOME, ".agents", "metrics", "jdd")
PROJECTS_DIR = os.environ.get("CLAUDE_PROJECTS_DIR") or os.path.join(HOME, ".claude", "projects")
REVIEW_FILE = os.path.join(DATA_DIR, "last-review.json")
REVIEW_EVERY = 10
STEPS = ("tests", "review", "security", "browser", "user")
TOKEN_KINDS = ("input", "cache_write", "cache_read", "output")

# USD per million tokens: input, output, cache read. Checked 2026-12-26.
PRICES = {
    "claude-opus-5-6": (4, 20, 0.20),
    "claude-opus-5-5": (4, 20, 0.20),
    "claude-sonnet-5-6": (2, 10, 0.10),
    "claude-sonnet-5-5": (2, 10, 0.10),
    "claude-fable-5-2": (8, 40, 0.20),
}


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def parse_time(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def run_path(run_id):
    return os.path.join(DATA_DIR, f"{os.path.basename(run_id)}.json")


def load(run_id):
    try:
        with open(run_path(run_id), encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        sys.exit(f"No run {run_id} in {DATA_DIR}")


def save(run):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(run_path(run["id"]), "w", encoding="utf-8") as file:
        json.dump(run, file, indent=1, ensure_ascii=False)


def all_runs():
    runs = []
    for path in sorted(glob.glob(os.path.join(DATA_DIR, "run-*.json"))):
        with open(path, encoding="utf-8") as file:
            runs.append(json.load(file))
    return runs


def current_session():
    return os.environ.get("CLAUDE_CODE_SESSION_ID")


def open_window(run):
    session = current_session()
    if session and not any(w["session"] == session and not w.get("end") for w in run["windows"]):
        run["windows"].append({"session": session, "start": now(), "end": None})


def agent_name(transcript):
    try:
        with open(transcript[: -len(".jsonl")] + ".meta.json", encoding="utf-8") as file:
            return json.load(file).get("agentType") or "unknown agent"
    except (OSError, ValueError):
        return "unknown agent"


def transcripts(session):
    escaped = glob.escape(PROJECTS_DIR)
    for path in glob.glob(os.path.join(escaped, "*", f"{session}.jsonl")):
        yield "main session", path
    for path in glob.glob(os.path.join(escaped, "*", session, "subagents", "**", "*.jsonl"), recursive=True):
        yield agent_name(path), path


def calls_in(path, start, end):
    """One entry per API call: a call is logged on several lines that repeat its usage."""
    calls = {}
    with open(path, encoding="utf-8", errors="ignore") as file:
        for line in file:
            if '"usage"' not in line:
                continue
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            message = entry.get("message")
            if entry.get("type") != "assistant" or not isinstance(message, dict) or not message.get("usage"):
                continue
            if message.get("model") == "<synthetic>" or not entry.get("timestamp"):
                continue
            if start <= parse_time(entry["timestamp"]) <= end:
                calls[message.get("id")] = (message.get("model"), message["usage"])
    return calls


def measure(run):
    agents = defaultdict(lambda: {**dict.fromkeys(TOKEN_KINDS, 0), "cost": 0.0})
    unpriced = set()
    counted = set()
    for window in run["windows"]:
        start = parse_time(window["start"])
        end = parse_time(window["end"]) if window.get("end") else datetime.now(timezone.utc)
        for name, path in transcripts(window["session"]):
            for call_id, (model, usage) in calls_in(path, start, end).items():
                if call_id in counted:
                    continue
                counted.add(call_id)
                written = usage.get("cache_creation_input_tokens") or 0
                hour_long = (usage.get("cache_creation") or {}).get("ephemeral_1h_input_tokens") or 0
                tokens = {
                    "input": usage.get("input_tokens") or 0,
                    "cache_write": written,
                    "cache_read": usage.get("cache_read_input_tokens") or 0,
                    "output": usage.get("output_tokens") or 0,
                }
                for kind in TOKEN_KINDS:
                    agents[name][kind] += tokens[kind]
                if model not in PRICES:
                    unpriced.add(model)
                    continue
                price_in, price_out, price_read = PRICES[model]
                agents[name]["cost"] += (
                    tokens["input"] * price_in
                    + (hour_long * 2 + (written - hour_long) * 1.25) * price_in
                    + tokens["cache_read"] * price_read
                    + tokens["output"] * price_out
                ) / 1e6
    return {name: {**usage, "cost": round(usage["cost"], 4)} for name, usage in agents.items()}, sorted(map(str, unpriced))


def new_tokens(usage):
    return usage["input"] + usage["cache_write"] + usage["output"]


def total_cost(run):
    return sum(usage["cost"] for usage in run.get("agents", {}).values())


def helper_cost(run):
    return sum(usage["cost"] for name, usage in run.get("agents", {}).items() if name != "main session")


def short(tokens):
    return f"{tokens / 1e6:.1f}M" if tokens >= 1e6 else f"{tokens / 1e3:.0f}k"


def start(args):
    run = {
        "id": f"run-{datetime.now():%Y%m%d-%H%M%S}-{uuid.uuid4().hex[:4]}",
        "task": args.task,
        "project": os.path.basename(os.getcwd()),
        "level": args.level,
        "planned_level": args.level,
        "started": now(),
        "finished": None,
        "found": [],
        "fix_rounds": 0,
        "windows": [],
    }
    open_window(run)
    save(run)
    print(run["id"] + ("" if run["windows"] else "  (no Claude session here, so tokens will not be counted)"))


def level(args):
    run = load(args.run)
    run["level"] = args.level
    save(run)
    print(f"{run['id']}: level {run['planned_level']} planned, now {run['level']}")


def found(args):
    run = load(args.run)
    run["found"].append({"step": args.step, "count": args.count, "note": args.note, "at": now()})
    save(run)
    print(f"{run['id']}: {args.step} found {args.count}")


def fix_round(args):
    run = load(args.run)
    run["fix_rounds"] += 1
    save(run)
    print(f"{run['id']}: fix round {run['fix_rounds']}")


def resume(args):
    run = load(args.run)
    open_window(run)
    save(run)
    print(f"{run['id']}: counting this session")


def finish(args):
    run = load(args.run)
    if not any(not window.get("end") for window in run["windows"]):
        open_window_since_last_finish(run)
    finished = now()
    for window in run["windows"]:
        window["end"] = window.get("end") or finished
    run["finished"] = finished
    run["agents"], run["unpriced_models"] = measure(run)
    save(run)

    problems = sum(item["count"] for item in run["found"])
    by_user = sum(item["count"] for item in run["found"] if item["step"] == "user")
    summary = f"Level {run['level']}, {problems} problems found ({by_user} by the user), {run['fix_rounds']} fix rounds"
    if run["agents"]:
        tokens = sum(new_tokens(usage) for usage in run["agents"].values())
        summary += f", {short(tokens)} new tokens, about ${total_cost(run):.2f} (${helper_cost(run):.2f} in helpers)"
    else:
        summary += ", tokens not counted"
    print(summary)
    if run["unpriced_models"]:
        print(f"Cost leaves out models with no price in metrics.py: {', '.join(run['unpriced_models'])}")
    if runs_since_review() >= args.review_every:
        print(f"Review due: {runs_since_review()} finished runs since the last one.")


def open_window_since_last_finish(run):
    session = current_session()
    ends = [window["end"] for window in run["windows"] if window["session"] == session]
    if session and ends:
        run["windows"].append({"session": session, "start": max(ends), "end": None})


def runs_since_review():
    try:
        with open(REVIEW_FILE, encoding="utf-8") as file:
            last = json.load(file)["at"]
    except (OSError, ValueError, KeyError):
        last = ""
    return sum(1 for run in all_runs() if run["finished"] and run["started"] > last)


def reviewed(args):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(REVIEW_FILE, "w", encoding="utf-8") as file:
        json.dump({"at": now()}, file)
    print("Review recorded")


def report(args):
    runs = [run for run in all_runs() if run["finished"]]
    if not runs:
        sys.exit("No finished runs yet")
    print("| Run | Task | Level | New tokens | Reread | Cost | Helpers | Found | By user | Fixes |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for run in runs:
        usages = run.get("agents", {}).values()
        changed = "" if run["level"] == run["planned_level"] else f" (planned {run['planned_level']})"
        by_user = sum(item["count"] for item in run["found"] if item["step"] == "user")
        print(
            f"| {run['id'][4:12]} | {run['task']} | {run['level']}{changed} | {short(sum(map(new_tokens, usages)))} "
            f"| {short(sum(usage['cache_read'] for usage in usages))} | ${total_cost(run):.2f} | ${helper_cost(run):.2f} "
            f"| {sum(item['count'] for item in run['found'])} | {by_user} | {run['fix_rounds']} |"
        )

    print("\n| Level | Runs | Median cost | Median helpers |\n|---|---|---|---|")
    for number in sorted({run["level"] for run in runs}):
        group = [run for run in runs if run["level"] == number and run.get("agents")]
        if group:
            print(f"| {number} | {len(group)} | ${statistics.median(map(total_cost, group)):.2f} | ${statistics.median(map(helper_cost, group)):.2f} |")

    print("\n| Step | Runs that used it | Runs where it found something | Problems |\n|---|---|---|---|")
    for step in STEPS:
        counts = [
            sum(item["count"] for item in run["found"] if item["step"] == step)
            for run in runs
            if any(item["step"] == step for item in run["found"])
        ]
        if counts:
            print(f"| {step} | {len(counts)} | {sum(count > 0 for count in counts)} | {sum(counts)} |")

    print("\n| Agent | Runs | Median new tokens | Total cost |\n|---|---|---|---|")
    by_agent = defaultdict(list)
    for run in runs:
        for name, usage in run.get("agents", {}).items():
            by_agent[name].append(usage)
    for name, usages in sorted(by_agent.items(), key=lambda pair: -sum(usage["cost"] for usage in pair[1])):
        print(f"| {name} | {len(usages)} | {short(statistics.median(map(new_tokens, usages)))} | ${sum(usage['cost'] for usage in usages):.2f} |")
    print("\nCosts are estimates at API list prices. The main session includes anything else done in it during the run.")


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    levels = {"type": int, "choices": range(4), "required": True}

    command = commands.add_parser("start")
    command.add_argument("--task", required=True)
    command.add_argument("--level", **levels)
    command.set_defaults(action=start)

    command = commands.add_parser("level")
    command.add_argument("--run", required=True)
    command.add_argument("--level", **levels)
    command.set_defaults(action=level)

    command = commands.add_parser("found")
    command.add_argument("--run", required=True)
    command.add_argument("--step", choices=STEPS, required=True)
    command.add_argument("--count", type=int, required=True)
    command.add_argument("--note", default="")
    command.set_defaults(action=found)

    for name, action in (("fix-round", fix_round), ("resume", resume), ("finish", finish)):
        command = commands.add_parser(name)
        command.add_argument("--run", required=True)
        if name == "finish":
            command.add_argument("--review-every", type=int, default=REVIEW_EVERY)
        command.set_defaults(action=action)

    commands.add_parser("report").set_defaults(action=report)
    commands.add_parser("reviewed").set_defaults(action=reviewed)
    return parser


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    arguments = build_parser().parse_args()
    arguments.action(arguments)
