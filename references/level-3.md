# Level 3: money or security

Use the part that applies. If the change touches both, use both. The security reviewer runs in either case.

## Money

- Compare the amount in every place it appears: entry, balance, receipt, settlement, cash, reports, client portal.
- Compare it with the amount you calculated by hand in the plan. Two screens that agree can both be wrong.
- Go through the cases that can apply: partial payment, late payment, paying twice or double click, reversal, reversal of an old one, rounding, zero, another currency, dates at the end of a month, two people at the same time.
- After a reversal, every balance is back to its previous value.
- Reports already issued show the same numbers as before.
- Records created before the change still work.

## Security

- Call the API directly, not only the screen. A hidden button protects nothing.
- Test as the allowed user, a user without the permission, a signed-out user, and a user of another tenant.
- Try another person's id in every id the change accepts.
- Look at the full response and the logs for data that should not be there.
- Never use real credentials or production.

## In the handover

Add a table with each affected flow, the expected result, the actual result, and whether it was tested. An untested flow needs a reason.
