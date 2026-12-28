# Level 3: money or security

Use the parts that apply. The security reviewer runs in every case.

The goal of the manual test is to break the change, not to confirm that it works. For each flow, choose the corner cases that could really happen: empty, zero, negative and very large values, the wrong order, twice in a row, two people at once, a lost connection halfway, old data, and a user who should not be there.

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

## New libraries

- Check that it is the real package, with the exact name, and that it is maintained.
- Look for known vulnerabilities with the project's audit command, such as `npm audit`.
- Check the license, and whether a library the project already has does the same.
- Test the flows that use it, and check that the build and the lock file include only what was expected.

## In the handover

Below the user's cases, add a table with what you tested: each affected flow, the expected result, the actual result, and whether it was tested. An untested flow needs a reason.
