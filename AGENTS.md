# Working on gleiswerk

Read the [design](docs/design.md), [glossary](GLOSSARY.md) and relevant
[architecture decisions](docs/adr/) before changing behaviour. Keep open
questions separate from accepted decisions. Use the same railway terms in
code, tests and documentation.

## Development

- Use a GitHub issue to describe an observable result, its limits and how
  to verify it. Keep each change small enough to test on its own.
- Start every change on a focused branch from current `master`. Follow
  the [contribution guide](.github/CONTRIBUTING.md) for all changes,
  including documentation, automation and releases. Preserve unrelated
  work. For a behaviour change, write a failing test first, then implement
  the change and update the documentation.
- Use a dedicated Conda environment. Follow the Python, strict mypy, Ruff,
  pytest and coverage requirements in the design. Exercise installed
  commands outside the checkout as they become available.
- Keep CS3+ access read-only during Milestone 1. Distinguish simulated
  results from observations on a physical layout. Record which checks ran
  and which are still pending.
- Link the pull request to its issue when applicable and include test
  results. Before an authorized merge, inspect the effective GitHub rules.
  Verify that the branch includes current `master` and all required checks
  passed for the current PR revision. Missing or pending results block the
  merge. Squash-merge using the verified head SHA and check the resulting
  commit and issue state. Never bypass or relax protection. Let GitHub
  automatically delete the merged remote branch. Leave local branches
  and contributors' forks alone.

## Issue delivery

For requests such as “Fix issues”, “Fix the next three issues” or resuming
an earlier run, use [fix-issues](.agents/skills/fix-issues/SKILL.md).
Deliver one `ready-for-agent` issue at a time in dependency order. A
discussion of the workflow or a request to edit this skill does not start
issue delivery.

Track [physical acceptance checks](docs/design.md#physical-acceptance-issues)
in separate `ready-for-human` issues. Exclude these from automated delivery
even if both labels are present. Link them from the software PR without
closing them. Only the operator can confirm that a physical check passed.

## Releases

Use [gleiswerk-release](.agents/skills/gleiswerk-release/SKILL.md) for a
requested release. See the [release guide](docs/releasing.md) for approval,
publication to the `micknudsen` Conda channel and verification. Completing a
work package does not trigger publication.
