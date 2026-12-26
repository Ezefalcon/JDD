# JDD: Judgment-Driven Development

**Risk-driven development for coding agents.** Risk decides how much gets checked. You decide what ships: you approve the plan, test the result and merge.

A skill for coding agents that takes a feature or a bug from request to PR, with only as much checking as the change deserves. A new label gets a quick look. A change to payments or permissions gets tests, two reviews and a full browser test.

![Workflow](assets/flow.svg)

## What it does

- **Starts by itself** when you ask for a feature or a change, or report a bug.
- **Sets a level from 0 to 3** by risk, not by number of lines.
- **Plans first**, with criteria that can be checked. If you ask for a fix, it goes straight to it.
- **Offers a design for big changes**, after the plan and before any code: decisions, data, contracts and mockups.
- **Asks how to deliver large changes**: separate PRs or one big PR.
- **Asks for missing context** instead of guessing. For production data, it writes read-only queries in one `.sql` file.
- **Leaves the app running** with test cases for you before it opens the PR. It never merges.
- **Records tokens, cost and problems found** in each run, to decide which steps are worth keeping.

## Install

**Claude Code.** Type this in a session. It installs the skill and its three helper agents:

```
/plugin install jdd --marketplace Ezefalcon/jdd
```

**Antigravity.** Run this in a terminal. It works for the IDE, the app and the CLI:

```bash
npx skills add Ezefalcon/jdd -g -a antigravity
```

**Other coding agents.** This lets you choose which ones to install it for:

```bash
npx skills add Ezefalcon/jdd -g
```

The last two install the skill without the helper agents, so the main session does the reviews and tests itself.

Use only one of them for each tool, so the skill is not loaded twice. Then ask for a feature or report a bug as usual.

It needs Python 3.8 or later for the metrics, and works best with [CodeGraph](https://www.npmjs.com/package/@colbymchenry/codegraph) for finding what a change affects.

Token counts only work in Claude Code.

## Set up a project

Add a `docs/CHANGE-RISK-MAP.md` that lists the parts of the project that handle money or security, and which flows to test when each one changes. The skill works without it, but sizes changes better with it.

## Metrics

```
python scripts/metrics.py report
```

Runs are saved in `~/.agents/metrics/jdd`, outside this repo, because they include task names. Costs are estimates at API list prices, which are at the top of `scripts/metrics.py` and need updating when prices change.
