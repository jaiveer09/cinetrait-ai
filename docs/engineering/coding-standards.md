# Coding standards

These apply when implementation starts. Formatters and linters are added with the first code package, after dependency approval.

## Structure

- One module owns the scoring formula. The API and the tests call that module.
- Domain types make illegal scores hard to represent: trait levels are integers 0 through 5, and weights are positive integers.
- Configuration and secrets come from the environment. Example files contain placeholders only.
- Comments explain a non-obvious constraint. They do not restate the next line.

## Change size

Implement one feature slice at a time. A slice includes the specification check, the code, and the tests that were actually run.

## Reviews

Implementation, QA code-quality review, and acceptance stay distinct. The person or pass that writes a change does not also declare it accepted. Lead Software Engineer checks that the feature works. QA checks the quality of the code. The human product owner's review is the real acceptance. Record defects in the defect log rather than only in chat.

## Dependencies

Add a dependency when a current task needs it. Prefer the approved stack. Do not add a paid service without approval.
