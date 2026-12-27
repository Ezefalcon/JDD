"""Creates the JDD helper agents for Antigravity from the ones in agents/."""

import argparse
import os
import re
import sys

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = os.path.expanduser("~")
AGENTS_DIR = os.environ.get("ANTIGRAVITY_AGENTS_DIR") or os.path.join(HOME, ".gemini", "config", "agents")
MODELS = ("pro", "flash", "inherit")
READ_ONLY_TOOLS = ["read_file", "run_command", "send_message"]
NAMES = ("jdd-tester", "jdd-reviewer", "jdd-security-reviewer")


def read(path):
    with open(path, encoding="utf-8") as file:
        return file.read()


def antigravity_agent(name, model):
    _, frontmatter, instructions = read(os.path.join(SKILL_DIR, "agents", f"{name}.md")).split("---\n", 2)
    description = re.search(r"^description: (.+)$", frontmatter, re.MULTILINE).group(1)
    lines = ["---", f"name: {name}", f"description: {description}"]
    if name != "jdd-tester":
        lines += ["tools:"] + [f"  - {tool}" for tool in READ_ONLY_TOOLS]
    lines += [f"model: {model}", "mainAgent: false", "subagent: true", "---"]
    return "\n".join(lines) + "\n" + instructions


def install(args):
    os.makedirs(AGENTS_DIR, exist_ok=True)
    changed = []
    for name in NAMES:
        path = os.path.join(AGENTS_DIR, f"{name}.md")
        content = antigravity_agent(name, args.tester if name == "jdd-tester" else args.reviewers)
        if not os.path.exists(path) or read(path) != content:
            with open(path, "w", encoding="utf-8", newline="\n") as file:
                file.write(content)
            changed.append(name)
    print(f"Written: {', '.join(changed)}" if changed else "Already up to date")


def remove(args):
    for name in NAMES:
        path = os.path.join(AGENTS_DIR, f"{name}.md")
        if os.path.exists(path):
            os.remove(path)
            print(f"Removed: {name}")


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)
    command = commands.add_parser("install")
    command.add_argument("--tester", choices=MODELS, default="flash")
    command.add_argument("--reviewers", choices=MODELS, default="pro")
    command.set_defaults(action=install)
    commands.add_parser("remove").set_defaults(action=remove)
    return parser


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    arguments = build_parser().parse_args()
    arguments.action(arguments)
