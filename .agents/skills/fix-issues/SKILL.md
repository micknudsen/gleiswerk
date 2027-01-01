---
name: fix-issues
description: Deliver gleiswerk GitHub issues one at a time through implementation, pull requests, CI repairs and protected squash merges. Use for “Fix issues”, “Fix the next N issues”, named issues or resuming delivery. Questions, planning, triage and skill edits do not start a run.
---

# Fix gleiswerk issues

Use [AGENTS.md](../../../AGENTS.md) and the [contribution guide](../../../.github/CONTRIBUTING.md).
Target only `micknudsen/gleiswerk`. A request to fix issues covers implementation,
pushes, linked PRs, CI repairs and protected merges for the selected issues.
Respect narrower instructions, including local work only or stopping at a PR.
Never start a release as part of this skill.

## Select the work

1. Inspect the working tree, remote `master`, open PRs and existing branches.
   Preserve unrelated edits. Use an isolated worktree if needed.
2. For a new run, list all open GitHub issues labelled `ready-for-agent`
   across all pages. Restrict explicit requests to the specified issues.
   Exclude issues marked `ready-for-human` even if both labels are present.
   Read the issues, comments and dependencies. Report missing readiness,
   conflicting instructions or unresolved prerequisites. Never relabel an
   issue to make it eligible or add work outside the requested scope.
3. Order prerequisites first, preserving requested order where possible,
   then maintainer priority and ascending issue number. Set aside cycles
   and issues blocked by work outside the selection. Apply any count limit
   after ordering actionable issues. Record the resulting list once.
   Leave newly ready issues for a later request.
4. Save the request, limits, ordered issue numbers, exclusions and progress
   in a new ignored directory under `build/validation/fix-issues/`.
   Announce the selected issues briefly and start. On resume, recover the
   original selection and limits. Check live issues, PRs, commits and CI
   against that record before continuing. Reuse verified work.

## Deliver one issue at a time

1. Recheck readiness, dependencies, comments and acceptance criteria.
   Confirm any existing PR belongs to this work before reusing it.
   Leave another contributor's active work intact. Otherwise branch
   from current remote `master`. Keep one issue per branch and PR.
2. Follow the design, tests and documentation guidance in AGENTS.md.
   Write a failing test before implementing a behaviour change.
   Check the complete diff and run applicable local checks.
   Reference related [physical checks](../../../docs/design.md#physical-acceptance-issues)
   without closing them. Pending hardware checks leave the work package
   open but allow independent software issues to be completed.
3. Push the focused change and open a PR against `master`. Describe the
   behaviour and validation. Use `Closes #NUMBER` only for full resolution.
   Record the branch, PR URL and head SHA. Respect any requested stopping
   point before pushing, opening a PR or merging.
4. Monitor CI for this PR revision. Read failing logs, fix the cause,
   rerun focused checks and push corrections to the same PR. Recheck
   after every push or base update. Keep tests and protection intact.
   A missing check or an unexplained skip requires investigation.
5. Verify the active rules on `master`, an up-to-date branch, successful
   required checks and any required reviews. Check that the PR still
   targets `master` and resolves the issue. Squash-merge the verified head
   with `gh pr merge NUMBER --repo micknudsen/gleiswerk --squash --match-head-commit SHA`,
   substituting the PR number and full head SHA. Recheck if the head changes.
   Never use an administrator bypass, force push or manual branch deletion.
6. Verify the PR merged into `master`, record its squash commit, confirm
   issue closure and check any applicable post-merge CI. If automatic
   closure failed, verify full resolution before closing the linked issue.
   Check whether GitHub removed the merged remote branch. Investigate
   and report retained branches. Leave local branches and forks alone. Fetch
   current `master` before starting the next issue.

## Blockers and completion

Update the progress record after each PR, CI result, merge or blocker.
For an issue-specific blocker, preserve the work and continue only with
independent selected issues. Pause for a shared blocker such as missing
repository protection or failing CI on `master`. Resume from the last
verified step. Report issue and PR links, checks, merge commits, pending
work, reasons for blockers and the progress record path.
