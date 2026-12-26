# Splitting a large change

## Finding the pieces

A piece is good when it can be merged alone, leaves the app working, and can be tested by the user on its own.

- Split by result for the user, not by layer. "Backend" and "tests" are not pieces. Tests travel with the code they check.
- If one result needs changes in two repos, such as an endpoint and its screen, that is one piece with a PR in each repo.
- Something that others need, such as a migration or a shared component, is a piece of its own that goes first, if it is safe to merge before anything uses it.
- Two pieces that edit the same files are not independent. Join them or put them in order.
- Prefer two to four pieces. More usually means they are too small.

## Asking

Show one row per piece:

| Piece | What the user gets | Level | Rough size | Needs |
|---|---|---|---|---|
| 1. ... | ... | 2 | about 8 files | - |
| 2. ... | ... | 1 | about 5 files | Piece 1 merged |

Then ask: separate changes, or one big PR? Mention what each costs here. Separate changes are easier to review and undo, and a problem in one does not hold back the rest, but the user tests and merges several times. One PR is tested and merged once, but it is harder to review and gets the highest level of all its parts.

## If the user chooses separate changes

- Each piece has its own level, branch, session, metrics run and PR. A cosmetic piece stays cheap even if another one touches money.
- Build the first piece in this session.
- Start the others in new sessions if your tool can, because the user chose that. Otherwise give the user one message per piece to paste into a new session.
- Start pieces at the same time only if they do not need each other or share files, each in its own worktree. Start a piece that needs another one after that one is merged.
- If two pieces add migrations, agree on their version numbers now.

A new session knows nothing about this one. Its message must stand alone: the goal, what is out of scope, the acceptance criteria, the affected flows and test cases, the level, the files or area, what the other pieces are doing, and that this plan is already approved.

## If the user chooses one big PR

Build it piece by piece in the same branch, with one commit or more for each piece, so it can be reviewed in order. Run the related tests after each piece, and the full checks for the level once at the end. List the pieces in the PR in the order to read them.
