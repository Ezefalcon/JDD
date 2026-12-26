# When you need more context

Do not plan a fix on a guess. Find the cause first.

1. Read the code involved and list the causes that could explain what the user described.
2. Decide what would tell those causes apart. Check what you can yourself: code, git history, local data, tests.
3. If only the user can get it, stop and ask for exactly that, all in one message. Choose the cheapest source that answers it: a screenshot, the steps, a log line with its time, or a database query.

## Production queries

Never connect to a production database yourself. Write one `.sql` file for the user to run in DataGrip.

- Path: `logs/prod-queries/<date>-<topic>.sql` in the project, if `logs/` is ignored by git. Otherwise ask where to put it. Give the user a link to it.
- Only `SELECT`. Never write a statement that changes data or locks rows.
- Check table and column names against the migrations. Production may be behind your branch, so use the version that is deployed.
- Values to change go at the top, once, as variables.
- Number the queries. Above each one, a short comment: what it tells us, and what result points to which cause.
- Limit the rows. Filter by tenant when the table has one.
- Leave out names, ID numbers, phones, emails and tokens unless the cause depends on them. Use ids instead.
- Put the query most likely to settle it first, and say if the rest can be skipped depending on its result.

```sql
-- Values to change
SET @tenant_id = 'tnt-...';
SET @lease_id = 'lse-...';

-- 1. Does the payment have an entry?
--    No rows: it was never posted. One row: go to query 2.
SELECT ...
LIMIT 50;
```

Ask the user to paste the results by query number.

When they come back, say which cause they confirm and which they rule out. If none is confirmed, ask for the next piece instead of picking the closest one. Then reproduce the problem locally with a failing test if you can, and go on to the plan.

If production data also needs correcting, that is a separate decision for the user. Never include it in the fix without their explicit approval.
