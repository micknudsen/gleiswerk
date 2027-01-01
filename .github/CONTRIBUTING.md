# Contributing to gleiswerk

Start a branch from current `master` and open a pull request targeting
`master`. Describe the change and how you tested it. Link the relevant
issue, if any. This applies to every contribution, including documentation,
automated dependency updates and release preparation.

## Merging a pull request

1. Bring the branch up to date with `master`. If either branch changes,
   check again before merging.
2. Wait for all required CI checks to pass for the current revision.
   Missing, pending, cancelled or failed checks block the merge. A
   maintainer may merge their own pull request without a second reviewer.
3. Use **Squash and merge**. Each pull request contributes one commit
   to the linear history of `master`.
4. Let GitHub delete the merged source branch automatically. Keep
   unrelated work on separate branches. Leave local branches alone.

## GitHub settings for maintainers

Enable squash merging as the only repository merge method and turn on
[Automatically delete head branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-the-automatic-deletion-of-branches).
This setting applies to eligible branches in this repository. Forks
have their own settings and permissions. If a branch remains after a
merge, check the reason and respect any protection rules.

Apply an active **Protect master** branch ruleset to `refs/heads/master`.
Leave the bypass list empty so the rules also apply to administrators.

- Require a pull request with zero required approving reviews.
- Allow only squash merges and require linear history.
- Block deletion and force pushes.
- Require checks from GitHub Actions with the strict up-to-date setting.

### First pull request

Enable the pull request, merge and history rules before the first change.
Include a real CI workflow in the first pull request. For documentation,
check the complete diff for whitespace errors and verify local links.
After a successful run, use the [observed check names and source](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks)
to configure the required checks **before merging that pull request**.
Verify the effective rules on `master` and the required checks on the PR.

Add software tests and Conda installation checks as the corresponding
[work packages](../docs/design.md#work-packages) arrive. Run every
required check on every pull request. When changing a check name, keep
the old check running until its replacement has passed and is required.
