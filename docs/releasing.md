# Releasing gleiswerk

Publish the `gleiswerk` Conda package to the **`micknudsen`** channel
and release the same version on GitHub in `micknudsen/gleiswerk`.
An installable work package can be tested locally before a public release.

**Current status.** The [release skill](../.agents/skills/gleiswerk-release/SKILL.md)
describes the procedure. Pull requests build and test [development packages](../README.md#try-a-development-build).
Tag qualification and trusted publication workflows are still pending.
Verify them before preparing a release.

## Agree on a release

For example, `Make release v0.1.0` asks the skill to propose notes first.
The example leaves the first release number open. Use the tag with its
`v` prefix on GitHub and the version without that prefix in package metadata.
Only prepare a prerelease when explicitly requested.

1. Fetch the default branch and tags. Identify the candidate commit and
   the previous published release. Check for existing tags, builds, drafts
   and release pull requests. For the first release, verify that there are
   no earlier publications and describe what the merged code can do.
   For later stable releases,
   compare with the latest stable version and require a newer version.
2. Keep the proposed notes, approval status, commits, run links, artifact
   IDs and SHA-256 digests under `build/validation/releases/<tag>/`. This
   directory is ignored by Git. Keep credentials out of these records.
3. Show the version, candidate commit, notes and delivery steps to the
   maintainer. Describe what ships, how to install it, any changes to world
   file compatibility and known limitations. Identify planned checks as
   pending. List physical CS3+ observations separately by platform.
4. Wait for explicit approval before editing version files or opening the
   release pull request. Approval covers the described preparation, merge,
   tag, Conda and GitHub publication and final notes update. Respect any
   narrower request. Seek renewed agreement if the contents or substantive
   notes change.

## Prepare and test

1. Check for changes since approval. In a focused pull request, align the
   Python metadata and Conda recipe, update versioned installation examples
   and stage the agreed notes in `docs/releases/<tag>.md`. Reuse a matching
   pull request. Skip this step if the approved commit already contains
   all preparation changes.
2. Follow the [protected merge procedure](../.github/CONTRIBUTING.md#merging-a-pull-request)
   for both preparation and final notes. Record the resulting release
   commit on `master`. Recheck the version and create an annotated tag
   on that exact commit. Push only that tag using authenticated Git.
   Verify the remote tag resolves to the recorded commit.
3. Require a successful CI run for that tag and commit. Build each required
   package once and test those artifacts in fresh environments outside the
   checkout on the five [supported targets](design.md#processor-architectures).
   Exercise the commands available in this work package. For example, WP1
   can test the monitor against simulated input before the browser exists.
   Follow the [work package acceptance criteria](design.md#work-packages)
   when reporting physical results.
4. Record the successful run, immutable artifact IDs, package filenames,
   build strings and SHA-256 digests. Verify that each artifact comes from
   the tagged commit before allowing the publication workflow to use it.

## Publish and verify

1. Publish the exact tested packages to `micknudsen` through the trusted
   workflow. Compare the downloaded packages with the recorded digests.
   In a fresh environment on each supported target, install the exact
   published build. For example, replace `VERSION` and `BUILD` below with
   the recorded values for that target.

   ```sh
   conda create --name gleiswerk-check --override-channels --channel micknudsen --channel conda-forge "micknudsen::gleiswerk=VERSION=BUILD"
   ```

   Check the installed channel, version and build. Run the installed
   commands outside the checkout. The extra channel supplies dependencies.
2. Have the publication workflow create a GitHub draft for the existing
   tag or reuse the matching draft. Verify its tag and commit. Attach the
   tested packages and a `SHA256SUMS` file listing each package once.
   On retry, verify existing assets and upload only missing ones.
3. Download the draft assets to a fresh directory. Verify the complete
   set of filenames and compare both the checksum entries and the computed
   package digests with the CI record. Add verified results and run links
   to the approved notes. Publish the draft with the agreed release status.
   Verify the public URL, tag and notes and repeat the asset checks.
4. Copy the published notes verbatim into `docs/releases/<tag>.md`. If
   the text changed, use a focused pull request with the same merge checks.
   Verify the archived text matches GitHub after merging.

## Resume an interrupted release

Check remote state against the recorded approval, source and artifacts
before resuming. Reuse an existing tag only if it resolves to the approved
release commit. If Conda publication succeeded but the GitHub draft is still
pending, verify the existing packages and continue with the draft. Never
rebuild published packages, move a tag or overwrite conflicting assets.
Report missing evidence or conflicting results before proceeding. A change
to already tagged code needs a new version agreed with the maintainer.
