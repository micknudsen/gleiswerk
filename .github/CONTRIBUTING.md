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

## Python development

Use a dedicated Conda environment. From the repository root, run

```sh
conda create -n gleiswerk-dev --override-channels -c conda-forge python=3.15 pip
conda activate gleiswerk-dev
python -m pip install -e '.[dev]'
ruff check .
ruff format --check .
python -m mypy .
python -m pytest
```

Only CPython 3.15.x is supported. CI runs these checks without rewriting
files. Run Ruff and strict mypy on the entire checkout to include tests
and development scripts. Use English Google-style docstrings and start
function and method summaries with an imperative verb. Test functions
and fixtures can omit docstrings. Keep cyclomatic complexity at most 10.

pytest measures statements and branches across the installed package.
Both must reach 100%. Cover boundary cases even if they exercise the
same branches. See the [testing decisions](../docs/design.md#automated-testing).

## Installed browser tests

Run `python -m playwright install chromium` once in the development
environment. Run `python -m pytest -o addopts= e2e` to exercise the
installed command in a fresh working directory. This separate browser
suite leaves Python coverage measurement to the required pytest run.
The application package contains no test browser or Playwright dependency.

Each [browser matrix](../docs/design.md#browser-test-matrix) job installs
the tested Conda artifact for its platform into a clean environment and
checks the digest before installing test tools. Run the same suite from
outside the checkout with the chosen browser options. For example, with
Chrome Stable already installed, use

```sh
python -I -m pytest -o addopts= --browser chromium --browser-channel chrome /path/to/gleiswerk/e2e
```

For Edge Stable on Windows use channel `msedge`. For Playwright Firefox
or WebKit, install the engine with `python -m playwright install firefox`
or `python -m playwright install webkit` and use `--browser firefox` or
`--browser webkit` without a channel. These engines are Playwright builds.
Each platform and product is a separate required result.
