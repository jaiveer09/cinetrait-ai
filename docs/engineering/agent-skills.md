# Agent Skills

CineTrait AI uses twelve project skills so an agent can work as one professional role at a time. The skills live in `.cursor/skills/<skill-name>/SKILL.md`. The folder name and the `name` field match.

The always-applied rules in `.cursor/rules/` stay in force. A skill does not replace a rule, an ADR, or the scoring specification. Permanent standards belong in the skill or the decision log. The current authorized task belongs in `docs/product/status.md` and Linear. Skills do not store issue numbers or milestones.

## How a skill is selected

Cursor discovers these skills from `.cursor/skills/` when the Agents Window starts. The agent reads each description and applies the skill that matches the task. A skill can also be attached for one message by typing `/` and choosing its name. Alt+Enter keeps a skill active as a Custom Mode for the session.

Use one primary skill for a task. A second skill may continue in the same approved task when the next deliverable belongs to it. Record the handoff in the reply and, when the work is tracked, on the Linear issue. A routine handoff does not need a new product-owner approval.

These handoffs still need the product owner: a scope change, a later version, a paid service, a public product launch, an architectural change, destructive Git, and a change to an accepted decision.

## Separate passes

Implementation, review, and acceptance are separate passes. The pass that writes a change does not also declare it accepted. A later agent pass is a separate pass. It is not an independent human review. The reply and the issue comment name which pass is being performed.

QA owns test planning, exploratory testing, defect reporting, retesting, and acceptance. Automation owns automated test implementation, execution, maintenance, regression coverage, and reproducible evidence. They collaborate on test strategy. Neither role's agent pass becomes human acceptance by being separate from implementation.

## Roles

| Skill | Leads |
| --- | --- |
| `product-manager` | Priority, version placement, and whether technical work without a CM identifier may start |
| `business-analyst` | Requirements, business rules, acceptance criteria, and traceability |
| `ui-ux-designer` | Journeys, interaction, wireframes, mockups, prototypes, usability, and accessibility |
| `frontend-developer` | React, TypeScript, and Tailwind when a task needs a browser UI |
| `backend-developer` | Python application behavior around the scoring module, including services and APIs when needed |
| `database-developer` | PostgreSQL when a task needs persistence, and pgvector only for authorized semantic search |
| `ai-engineer` | The deterministic matching algorithm, and model or retrieval work only when that task requires it |
| `qa-engineer` | Test plans, exploratory testing, defects, retests, and acceptance |
| `automation-test-engineer` | Automated tests, regression runs, and recorded results |
| `devops-engineer` | Git delivery, and CI/CD, environments, releases, and monitoring when a task needs them |
| `security-engineer` | Trust-boundary review, with a claim only for a check that was run |
| `data-analyst` | Metric definitions, measurement plans, and interpretation of recorded results |

## Ownership boundaries

- The product manager may authorize infrastructure, documentation, security, and technical-debt work that has no CM identifier. That work still needs an objective, a scope, and a Linear issue.
- The backend developer owns application flow, validation, processing, and services. The AI engineer owns the compatibility formula and any model, prompt, embedding, or evaluation work.
- The UI/UX designer specifies the interface and may produce a visual or interactive artifact. The frontend developer implements it.
- The data analyst keeps a planned metric separate from a measured result.

## Learning notes

On a significant task, the active skill asks for a short explanation of the role, the problem, the technique, the trade-off, the validation, and the interview concept that matters. A small edit does not need that full explanation. The explanation is for the product owner, in the reply, and it is not copied into Git attribution.

## Maintenance

Change a skill when the role's permanent practice changes. Change `docs/product/status.md` when the authorized task changes. Do not copy the current issue number into a skill. Add a decision record when a practice changes an accepted decision.
