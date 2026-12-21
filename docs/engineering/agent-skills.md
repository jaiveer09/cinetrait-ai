# Agent Skills

CineTrait AI uses three project skills so an agent can work as one role at a time. The skills live in `.cursor/skills/<skill-name>/SKILL.md`. The folder name and the `name` field match.

The always-applied rules in `.cursor/rules/` stay in force. A skill does not replace a rule, an ADR, or the scoring specification. Permanent standards belong in the skill or the decision log. The current authorized task belongs in `docs/product/status.md` and Linear. Skills do not store issue numbers or milestones.

## How a skill is selected

Cursor discovers these skills from `.cursor/skills/` when the Agents Window starts. The agent reads each description and applies the skill that matches the task. A skill can also be attached for one message by typing `/` and choosing its name. Alt+Enter keeps a skill active as a Custom Mode for the session.

Use one primary skill for a task. A second skill may continue in the same approved task when the next deliverable belongs to it. Record the handoff in the reply and, when the work is tracked, on the Linear issue. A routine handoff does not need a new product-owner approval.

These handoffs still need the human product owner: a scope change, a later version, a paid service, a public product launch, an architectural change, destructive Git, and a change to an accepted decision.

## Separate passes

Implementation, review, and acceptance are separate passes. The pass that writes a change does not also declare it accepted. A later agent pass is a separate pass. It is not an independent human review. The reply and the issue comment name which pass is being performed.

Lead Software Engineer implements the feature and, in a later pass, checks that the implemented feature works. QA checks the quality of the code in a separate pass. Product Owner checks that the requirements are met and names what to work on next. The human product owner's own review is the real acceptance. None of the three agent roles becomes that review by being separate from implementation.

## Roles

| Skill | Leads |
| --- | --- |
| `lead-software-engineer` | Implementation of an authorized feature, and a later check that the feature works |
| `qa` | Code quality: tests, security, accessibility, data rules, defects, and coding standards |
| `product-owner` | Requirements, whether those requirements are met, and what to work on next |

## Ownership boundaries

- Product Owner may authorize infrastructure, documentation, security, and technical-debt work that has no CM identifier. That work still needs an objective, a scope, and a Linear issue.
- Lead Software Engineer owns the scoring formula, application flow, viewer interface, persistence when a task needs it, tests that prove the change, and Git delivery of that work.
- QA owns the code-quality judgment, defect records, and retests. A green suite is evidence, not acceptance.
- Product Owner keeps a planned requirement or metric separate from a recorded result, and does not replace the human product owner's review.

## Carried standards

Removing the earlier twelve role skills does not drop their checks. Those checks now live in the three remaining skills:

- Scoring, catalog, mixer, interface, services, persistence, delivery, and feature-works checks: Lead Software Engineer
- Test evidence, security review, accessibility checks, data-quality rules, and defect retests: QA
- Scope, acceptance criteria, requirements review, and next-task choice: Product Owner

## Learning notes

On a significant task, the active skill asks for a short explanation of the role, the problem, the technique, the trade-off, the validation, and the interview concept that matters. A small edit does not need that full explanation. The explanation is for the human product owner, in the reply, and it is not copied into Git attribution.

## Maintenance

Change a skill when the role's permanent practice changes. Change `docs/product/status.md` when the authorized task changes. Do not copy the current issue number into a skill. Add a decision record when a practice changes an accepted decision.
