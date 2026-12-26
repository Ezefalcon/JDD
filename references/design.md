# Design

The plan says what will change and how you will know it works. The design settles how, only for the decisions that are expensive to undo. Leave out anything the plan already says and anything the code will show.

Include only the parts that apply:

- **Decisions.** For each one: the options, what each costs, and the one you recommend. Two or three options are enough. Check them against how the project already solves the same problem.
- **Data.** New or changed tables and fields, what happens to existing rows, and how to go back.
- **Contracts.** Requests, responses and errors, with one example of each. Say who else uses them.
- **Flow.** The steps from the user's action to the result, including what happens if a step fails or runs twice. Use a small diagram if there are more than about four steps.
- **Screens.** A mockup of each new screen, on phone and desktop, using the project's own components and real labels. Include the empty, loading and error states. Show it as an image or a page the user can open, not as a description.
- **Level 3.** Where each amount comes from and which entries it creates, with one worked example. For security, who can do what, and where that is enforced.

Keep it to about two pages. Show it in the conversation, or as a file if it has mockups or the user wants to keep it. Save it in the repo only if the user asks or the project already keeps designs there.

Stop and wait for approval. End with the decisions the user has to make, your recommendation first. If the design changes the scope, the level, the acceptance criteria or the test cases, update the plan and say what changed.

If the user chooses separate changes, put the parts of the design that each piece needs in its message. A new session cannot see this one.
