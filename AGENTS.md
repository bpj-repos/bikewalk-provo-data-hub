# Data Hub agent instructions

Read the [data ownership contract](docs/ownership.md) before changing a transformation, derived measure, query shortcut or release. Follow the applicable dataset contract and preserve published pins.

## Keep the system design current

Read [the system design](docs/system-design.md) before changing the hub. For every improvement, enhancement or refactor, review the system design and update it and the affected dataset contracts or operations guides in the same change to reflect the resulting design. Cover changes to data flow, ownership, public/private boundaries, interfaces, dependencies, release and withdrawal behavior, scheduling, consumer adoption, deployment or recovery. Keep implementation evidence and verification limits current. Describe proposed future work as proposals until implemented and verified. Keep raw private records and credentials out of documentation.

## Keep the tree understandable

Use the [folder guide](README.md) and [scripts index](scripts/README.md) before adding files. Put documentation in docs, commands in scripts, reusable processing code in pipelines, definitions in data-definitions, approved immutable packages in releases, and tests in tests. Keep private inputs and generated build output in their ignored directories. Use descriptive lowercase hyphenated documentation names, snake_case Python names and YYYY-MM-DD-description names for private runs. Update the applicable folder guide and command index when adding or moving an entry point. Preserve frozen evidence and published bytes. Run both test groups for changes affecting shared paths.

## Generate complete downloads during dataset updates

User direction (November 11, 2026): agents must generate dataset ZIPs through the maintained scripts and publication pipelines, not assemble archives manually. `scripts.build_catalog` automatically packages every manifest-listed resource and the manifest into one folder per available release. The Safe Routes publisher invokes that same builder; counts, crash and traffic-stress releases also assemble through it. New data or detail files belong in the approved versioned manifest, so the next catalog build includes them automatically. Run `scripts.verify_public_catalog` on the built output and deployment to verify ZIP bytes, hashes and download headers as part of normal publication. Use the [maintainer workflow](docs/operations/maintainer-guide.md).

## Owner approval on main

Anyone may submit a pull request. Other contributors need @brycepj's explicit approval before merging to main. The owner @brycepj has unrestricted merge and direct-push rights, and the owner's PRs require no approval. Do not approve another contributor's PR on the owner's behalf. For completed, verified owner-requested work using the owner's account, commit and push by default unless the task says to hold. Stage only the task's files and preserve other work.

When a consumer requests a crash summary by state crash ID or Provo Police case number, follow the [reviewed summary workflow](docs/operations/crash-updates-and-recovery.md#request-or-backfill-a-summary). Return the stored result and its release ID. A new-summary request includes generating, checking and applying the wording. For a backfill, give workers disjoint single-record inputs and let one maintainer apply the finished batch.

Routine crash updates include summary generation and review, not only ingestion. If `scripts.update_crashes` exits 2, finish the returned summary assignments with the documented single-record worker workflow and apply them before consumer adoption. Run `scripts.crash_summaries status` and require ready; report ambiguous identities separately.

## Working across Mac and GEEKOM

Both hosts remain active. Start by checking hostname, checkout, Git status,
branch and remote; fetch origin before choosing a branch and integrate upstream
without overwriting another chat's work. Coordinate overlapping files and use
separate branches/worktrees for independent changes. Share unfinished code only
on an explicit handoff, with the branch, commit, remaining changes, checks and
next step. Use repository-relative paths or configured roots. Transfer private
inputs separately from Git; a fresh clone does not contain ignored local data.

On GEEKOM, use `.venv/bin/python` and set `BWP_SOURCE_REPO` to the sibling
`bikewalk-provo` checkout. Local path overrides belong in ignored
`config/paths.local.json`; consult the retained snapshot date before acquisition.
