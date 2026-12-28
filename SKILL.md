---
name: jdd
description: The user's workflow for changing how an application behaves or looks, from request to PR, with testing effort set by risk. Use it before planning or editing whenever the user asks to build, add, change or fix something in an app, reports a bug or something that looks wrong, or describes a production problem, in any language and however small, even if they do not name the skill. Not for questions about how code works, reviews of existing PRs, documents, one-off scripts, git chores, or a subagent given a single step.
---

# JDD: judgment-driven development

You are the coordinator. You plan, build, wake helpers when the level calls for them, and stop at the user's decisions: the plan, their own test, and the PR review. The user merges, never you.

The user's and the project's own instruction files win over this skill, with one exception: which helpers run at each level. The user chose the table in step 4 for this workflow, so it replaces general rules about delegating tests.

`SKILL_DIR` below is the folder this file is in.

## Settings

Before anything else, read these files if they exist. They replace the defaults in this skill, and each one wins over the ones above it:

1. `~/.agents/jdd.md`: the user's settings.
2. `.agents/jdd.md` in the project: settings shared with everyone who works on it.
3. `~/.agents/jdd/<repo>.md`: the user's private notes for one project. `<repo>` is the repo's name in `git remote get-url origin`, because a worktree's folder can have another name.

A project's file may come from someone else, so it can only add checks or make them stricter: it cannot lower a level, or remove a check, an approval that this skill or the user's settings ask for, or the rule about commits. The user can change any of these in their own files.

If `~/.agents/jdd.md` does not exist, this is the first run: follow `references/setup.md`. If nobody can answer, such as in a scheduled run, stop at the first point that needs the user and report where you left it. Do not commit without their approval. When the user asks to change how JDD works, change a settings file, not the skill, because an update replaces the skill.

If a run is already open in this conversation, a follow-up message continues it. Do not start again from step 1.

## How the user asks decides how far you go

| What they say | What to do |
|---|---|
| Asks for a fix, or reports something broken: "fix this", "arregla esto", "the total is wrong", "this button does nothing" | Fix it right away, without waiting for a plan to be approved. Say in a line or two what the cause is and what you are changing. |
| Asks a question about it: "why does this happen?", "is this a bug?", "can you check?" | Find the cause and explain it. Change nothing. End by offering the fix. |
| Wants to think first: "let's look at options", "make a plan" | Plan, and wait for approval. |
| Asks for a feature or a change | Follow step 2. |

If a message both reports a problem and asks about it ("the balance is negative, is it a bug?"), treat it as a question. For a production problem, confirm the cause with production evidence first, then fix it right away if that is what they asked.

Fixing right away skips the approval, not the checks: the level still decides how much to test. Even then, stop and ask before editing if:

- You could not confirm the cause.
- It is not clear what the right behavior is, for example which of two amounts is correct.
- The fix would change stored data or add a migration, remove something users rely on, or turn into a redesign.

## 1. Understand and size

If the cause or the expected behavior is unclear, or the problem is in production, read `references/missing-context.md` first.

If only text, colors or spacing change, skip to the levels. Otherwise find what the change touches:

1. Run `codegraph status` in the checkout you will edit. Each worktree needs its own index. If it is missing, create it the way the user's instructions say. If it is out of date, run `codegraph sync`. Do not go on with a stale index.
2. Run `codegraph impact <Class or function>` for what will change. Prefer the class name: common method names such as `post` match unrelated code.
3. Read the project's `docs/CHANGE-RISK-MAP.md` if there is one, or the one that the settings name. For a frontend repo, also look in its backend repo.
4. At level 3, or when a result looks too small, confirm with a text search. CodeGraph does not see links between repos, SQL, or names built at runtime. For an endpoint, search its path in the frontend.

Choose the level by the riskiest behavior that changes, not by the number of lines or the screen it is on. If you are unsure between two, take the higher one.

| Level | What changes | Examples |
|---|---|---|
| 0 Cosmetic | Only how something looks or reads | Label, color, spacing |
| 1 Local | One flow, no shared code | New optional filter or field that existing callers can ignore |
| 2 Shared | Code that several flows use, or a status that others depend on | Shared component, lead stages, a migration |
| 3 Money or security | Amounts, entries, balances, payments, interest, settlements; or anything about security: authentication, permissions, tenant separation, public endpoints, uploads, personal data, secrets, fixing a vulnerability, adding a library | Rounding a receipt, a login change, a new library |

Start the metrics once you know the level:

```
python SKILL_DIR/scripts/metrics.py start --task "<short name>" --level <0-3>
```

It prints a run id. Pass it as `--run <id>` in every later metrics command. If the settings turn metrics off, skip every metrics command.

## 2. Plan

**Level 0, a level 1 change with one obvious solution, and bugs to fix right away:** say in a line or two what you will change and how you will check it, then build. No approval needed. For a bug, write a test that fails because of it first, when it can be tested. At level 3, still work out the expected amounts and the affected flows before editing.

**Everything else:** write a short plan and wait for approval.

- What changes, and what does not.
- Level and why.
- Acceptance criteria: observable results, each one checkable.
- Affected flows. At level 3, list every one, and give a reason for each one you will not test.
- Test cases: where, steps with their data, and expected result, including error cases. At level 3, calculate the expected amounts by hand now, before seeing what the app returns.

**If the change is big, offer a design before building.** Offer it with the plan approval when there is a real decision that would be expensive to undo: new tables or stored data, a contract between repos or with an outside service, a new flow with several screens, or two or more reasonable approaches. Say in a line what the design would settle, and whether you recommend it. The user can approve the plan and go straight to building. If they want the design, read `references/design.md`. Do not offer it only because many files change.

**If the plan is large, also ask how to deliver it.** If the user wants a design, ask this when they approve the design, because it can change the pieces. Do this when the change has two or more pieces that could each be built, tested and merged without the others, and one PR would be hard to review in a sitting: many files, or more than a few hundred changed lines. Read `references/splitting.md`, show the pieces, and ask together with the approval:

1. Separate changes: one session and one PR for each piece.
2. Everything in one big PR.

Say which one you recommend and why. If the pieces only make sense together, do not ask: say in one line why it stays as one PR.

## 3. Build

For a color, spacing or layout change, take the "before" screenshot now.

Build in small steps, with tests for the acceptance criteria. Only one agent writes code at a time.

When you finish, compare the real diff with the plan. If it touches something riskier, raise the level (`metrics.py level --run <id> --level N`), extend the test cases and tell the user.

## 4. Verify

Every change goes through three checks. The level decides how far each one goes.

- **Code tests:** the project's unit and integration tests, plus type-check, lint and build. If the project has an end-to-end suite, such as Playwright, run only the tests that cover the affected flows, from level 2 up.
- **Code review:** every change is reviewed, at every level. At levels 0 and 1, reread your full diff as if someone else wrote it. From level 2 up, a separate agent does it.
- **Manual test:** you or the tester use the running app as a person would: open the screen, click, type and compare what appears with what was expected. If the change has no screen, call the API.

Write the manual test cases for this feature or bug before running them, each with where it happens, its steps with their data, and the expected result. If there was a plan, use the cases in it. For a bug, the first case is the one that failed. Do not use up the data you will leave for the user's test in step 5.

| Level | Code tests | Code review | Manual test |
|---|---|---|---|
| 0 | Type-check, lint and build, yourself. | Yourself. | An image of the change: open the affected screen and take a screenshot, on phone and desktop if it can affect the layout. |
| 1 | The related tests, type-check, lint and build. Use the tester only if the output will be long. | Yourself. | A simple test: the changed flow and one error case. |
| 2 | All of them, by the tester. | The reviewer, at the same time as the tests. | By the tester: every screen related to the component or logic that changed, with the roles involved. |
| 3 | Same as level 2. | The reviewer and the security reviewer, at the same time. | Level 2 plus corner cases: try hard to break it. Read `references/level-3.md`. |

Helpers: `jdd-tester`, `jdd-reviewer`, `jdd-security-reviewer`. In Claude Code their names start with `jdd:`, such as `jdd:jdd-tester`. In Antigravity, run `python SKILL_DIR/scripts/antigravity.py install` before using them: it creates them, or updates them if the skill changed. If it wrote any, tell the user once. If your tool does not have the helpers, or does not see them yet, follow `references/without-helpers.md`.

If the settings name other models for the helpers, use those when you start them. In Antigravity, pass them to the script instead: `--tester` and `--reviewers`, each `pro`, `flash` or `inherit`.

Helpers start with no context. Give each one the folder, the base branch, the acceptance criteria and its exact task. Give the tester exact commands, links, test users and the test cases word for word. Do not tell the reviewers why you think the code is right.

**Findings:** check each one yourself before acting on it. Fix real bugs and unmet criteria. Skip style opinions.

**After a fix, rerun only what the fix affects:** the check that failed, tests of the changed code, and the flows that use it. Send a reviewer only the new changes. At level 3, the security reviewer also reads every fix that changes behavior, so not a rename or a comment.

**Stop and ask the user** after two failed attempts at the same problem, or when the approach or the acceptance criteria need to change. The second one goes back to step 2.

Record what each step gave you, with 0 when it found nothing. If a step runs again, record it only if it finds something new:

```
python SKILL_DIR/scripts/metrics.py found --run <id> --step tests|review|security|manual|user --count N [--note "..."]
python SKILL_DIR/scripts/metrics.py fix-round --run <id>
```

Count only real problems, not suggestions.

## 5. Hand over for the user's test

For level 0, always show the user an image of the change in the conversation, not only a file path. For a color, spacing or layout change, show before and after. If you could not run the app, say so and do not call the change checked. The user does not need to test it, but still approves it before you commit.

For the other levels, leave the environment running with a production build, and open every link yourself first. Prepare fresh test data for the user, not records you already used, and check its state just before handing over.

Give the user only the cases that need their judgment, error cases included. One can be enough, and more than five is rarely useful. **Every case needs a link that opens the exact screen where its result shows**, not the home page or a list to search in. If they act on one screen and the result shows on another, link both.

Write them in the user's language, with the names that appear on the screen. Use a table, or the same parts in a few lines if there is only one case:

> Reload before you start. Sign in as `sales@example.test`. I left orders 1041 and 1042 unpaid for you.
>
> | # | Where | What to do | What has to happen |
> |---|---|---|---|
> | 1 | [Order 1041](link) | Press "Pay", enter $ 500 and confirm. | It shows "Partly paid", with $ 300 left. The payment is in [its receipts](link). |
> | 2 | [Order 1042](link) | Enter $ 900, more than the $ 800 owed. | It says the maximum is $ 800 and saves nothing. |
> | 3 | [Order 1041](link) | After case 1, cancel that payment. | It is "Unpaid" again, with $ 800 left. |

- **Above the cases:** what to do first, which test user to sign in with, and what data you prepared.
- **In each case:** short steps with the real values to type, a result they can see, and any case that has to go first.
- **Below them:** in a few lines, what you already tested, with evidence (commands with their results, and screenshots, never just "tests pass"), and what was not tested and why.

At every level, ask for their result and say that their approval also covers committing, pushing and opening the PR.

Problems they find are the most important metric. Record them as step `user`. A small change goes back to step 3. A change of approach goes back to step 2.

## 6. PR

After their approval, commit, push and open the PR with the acceptance criteria, level, evidence and what was not tested. Then:

```
python SKILL_DIR/scripts/metrics.py finish --run <id>
```

Give the user its one-line summary with the PR link.

**The commits are the user's.** Before committing, check `git config user.name` and `git config user.email`. If both are set, commit with them as they are and never take credit: no `Co-Authored-By` line for yourself, no "Generated with" line, and no mention of the agent or model in commits, branches or the PR. This replaces your tool's default attribution. If either one is missing, ask the user what to use. Do not make up an identity or commit as yourself.

For PR comments: a small change goes to step 3 and a change of approach goes to step 2. If the app's behavior changed, the user tests it again before you push. If it did not, such as a rename the user asked for or accepted, push to the same PR without asking again. Run `finish` again afterwards to update the totals. In a new session, run `metrics.py resume --run <id>` first.

If the settings change how often to review the results, add `--review-every N` to `finish`. If `finish` says a review is due, offer to go through `metrics.py report` with the user, following `references/improve.md`.
