# JDD: Judgment-Driven Development

**Risk-driven development for coding agents.** Risk decides how much gets checked. You decide what ships: you approve the plan for anything that is not small or a fix, you approve the result, and you merge.

A skill for coding agents that takes a feature or a bug from request to PR, with only as much checking as the change deserves. A new label gets a quick look. A change to payments or permissions gets every test, two reviews and a manual test by the AI that tries to break it.

![Workflow](assets/flow.svg)

## What it does

- **Starts by itself** when you ask for a feature or a change, or report a bug.
- **Sets a level from 0 to 3** by risk, not by number of lines.
- **Tests the app by hand.** The AI writes test cases for that feature or bug, then follows them in the running app as a person would. The level decides how many.
- **Reviews every change.** Small ones by the same agent, larger ones by a separate agent, and money or security by two.
- **Plans first**, with criteria that can be checked. If you ask for a fix, it goes straight to it.
- **Offers a design for big changes**, after the plan and before any code: decisions, data, contracts and mockups.
- **Asks how to deliver large changes**: separate PRs or one big PR.
- **Asks for missing context** instead of guessing. For production data, it writes read-only queries in one `.sql` file.
- **Shows you the result** before it opens the PR: an image for a cosmetic change, or the app running with test cases for the rest. It never merges.
- **Records tokens, cost and problems found** in each run, to decide which steps are worth keeping.

## Install

**For all your AI tools.** Run this in a terminal:

```bash
npx skills add Ezefalcon/jdd -g -y -a universal claude-code antigravity
```

It keeps one global copy in `~/.agents/skills/jdd`, which many tools read directly, such as Codex, Cursor and OpenCode. Claude Code and Antigravity get a link to that same copy.

**For Claude Code, with the helper agents.** The command above installs only the skill, so the main session does the reviews and tests itself. To have separate agents do them, type this in Claude Code:

```
/plugin install jdd --marketplace Ezefalcon/jdd
```

If you use both commands, leave `claude-code` out of the first one, so Claude does not load the skill twice.

Then ask for a feature or report a bug as usual. The first time, JDD creates your settings file. If it is not installed globally yet, it asks whether you want it in all your AI tools.

It needs Python 3.8 or later for the metrics, and works best with [CodeGraph](https://www.npmjs.com/package/@colbymchenry/codegraph) for finding what a change affects.

Token counts only work in Claude Code.

## Make it yours

Your settings are in `~/.agents/jdd.md`. Edit the file, or tell your agent what to change, such as "JDD: always ask me before fixing a bug". You can change when it asks, what it checks, which models the helpers use, your commit rules and the metrics, or add rules of your own.

For rules that only apply to one project, create `.agents/jdd.md` in that project. It wins over your own settings, but it can only add checks or make them stricter.

Do not edit the skill itself: an update would replace your changes. To change how it works for everyone, fork this repo.

## Set up a project

Add a `docs/CHANGE-RISK-MAP.md` that lists the parts of the project that handle money or security, and which flows to test when each one changes. The skill works without it, but sizes changes better with it.

## Metrics

```
python scripts/metrics.py report
```

Runs are saved in `~/.agents/metrics/jdd`, outside this repo, because they include task names. Costs are estimates at API list prices, which are at the top of `scripts/metrics.py` and need updating when prices change.

## Update

Run the same `npx skills add` command you installed it with. It replaces the skill with the latest version.

For the Claude Code plugin: `claude plugin update jdd@jdd`. Your settings stay as they are.

## Uninstall

```bash
npx skills remove jdd -g -y
```

For the Claude Code plugin: `/plugin uninstall jdd@jdd`.

Both leave your settings and metrics in place. To remove those too, delete `~/.agents/jdd.md` and `~/.agents/metrics/jdd`.
