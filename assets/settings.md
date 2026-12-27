# My JDD settings

JDD reads this file before every feature or bug. Updates never change it. Write in your own words: delete what you do not need and add any rule you want.
For rules that only apply to one project, create `.agents/jdd.md` in that project, or `~/.agents/jdd/<repo>.md` to keep them private.

Every line below is the default, so this file changes nothing until you edit it.

## How I work

- Language for plans and summaries: the one I write in
- Fix right away: bugs I report or ask to fix
- Ask before building: everything else, except cosmetic and small obvious changes
- Offer a design: when a decision is expensive to undo
- Offer separate PRs: when one PR would be hard to review in a sitting

## Checks

- Level 0: always show me an image of the change
- Always level 3: money, authentication, permissions, vulnerabilities and new libraries
- Extra checks: none

## Helper agents

| | Claude Code | Antigravity |
|---|---|---|
| Tester | Sonnet | Gemini Flash |
| Reviewer | Opus, medium effort | Gemini Pro |
| Security reviewer | Opus, medium effort | Gemini Pro |

## Commits and PRs

- Branch names: follow the project
- Commit messages: follow the project
- Credit for the agent: never

## Metrics

- Record each run: yes
- Review the results every: 10 runs
