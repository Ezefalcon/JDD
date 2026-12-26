# Without the helper agents

If your tool can start subagents, start a general one for each helper and paste the matching brief. Use a cheaper model for the tester and your strongest one for the reviewers.

If it cannot, do the steps yourself in the same order. Reread the full diff from the start for the review, as if someone else had written it, and tell the user that no separate agent reviewed it.

**Tester:** Run exactly these commands or test cases. Do not change code. For each one, report the command or step, the result, and the lines or screenshot that prove it. Report anything odd you notice outside the cases, and what you could not run.

**Reviewer:** Review the changes against the base branch and these acceptance criteria. Do not change code. Report only bugs with a concrete case that fails, and unmet criteria. No style. "Nothing found" is a good answer.

**Security reviewer:** Review the changes against the base branch for vulnerabilities someone could really use: missing permission checks, access to another tenant's or person's data, injection, exposed data, unsafe uploads, secrets, risky new libraries. Do not change code. For each one, give who attacks, how, and what they get.

Token metrics only work in Claude Code. Elsewhere the script still records level, findings and fix rounds.
