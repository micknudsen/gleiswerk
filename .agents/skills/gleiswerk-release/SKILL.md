---
name: gleiswerk-release
description: Prepare, resume, publish and verify a requested gleiswerk release, including “Make release vX.Y.Z” and “Make vX.Y.Z release”. Propose notes for agreement first. Release questions, examples and workflow edits do not authorize a release.
---

# Release gleiswerk

Use the [release guide](../../../docs/releasing.md) and inspect the actual
packaging files, checks and release workflows at the candidate revision.
Target only `micknudsen/gleiswerk` and the `micknudsen` Conda channel.
Honour any narrower instructions such as a dry run or notes only.

## Establish scope

1. Confirm a concrete requested version. Ask if it is missing or a placeholder.
   Check the working tree, remote default branch, tags, published releases,
   drafts, Conda builds and existing release PRs. Preserve unrelated edits.
   Distinguish a verified first release from failed access to release history.
2. Report an already published version and verify its status. For partial
   delivery, reconcile remote evidence with the local record before resuming.
   Never overwrite a conflicting tag, build, release or asset.
3. Identify the previous release and the candidate commit on the default
   branch. Check the requested version against existing versions and repository
   rules. Confirm that packaging, required CI and trusted publication exist.
   If a prerequisite is missing, report the gap. Do not invent a successful
   check or substitute a manual upload.
4. Draft notes from merged changes. Describe availability of each command,
   installation, compatibility with existing worlds and known limitations.
   Report physical tests separately from simulated results. Keep evidence
   in the ignored release directory described in the guide.
5. Present the notes, version, candidate commit and delivery scope for explicit
   approval. Stop before changing metadata, opening a PR or publishing.
   Present edits for approval again. A draft or request for revisions is
   insufficient. If approval already covers this exact scope, resume below.

## Deliver the approved release

1. Recheck the approved source and notes before mutation. If substantive
   changes have landed, request agreement on the revised scope. Record the
   approval and source. Follow the guide for preparation, tagging, package
   qualification, publication and notes archiving.
2. Track each PR head, merge commit, tag target, workflow run, artifact ID
   and package digest. On interruptions, check existing remote results and
   resume from the first incomplete step. Reuse verified artifacts. Stop on
   conflicting evidence and identify the discrepancy.
3. Report the GitHub release URL, tag commit, Conda package version and build,
   fresh-install results, hardware evidence and archive PR. Name any remaining
   failure or unverified step explicitly.
