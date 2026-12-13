# Operations guides

| Task | Guide |
|---|---|
| Assess public launch, contribution rights and GitHub safeguards | [Public readiness](public-readiness.md) |
| Set up access, build, stage, promote or withdraw a release | [Maintainer guide](maintainer-guide.md) |
| Capture city crash history, register an annual dataset and link its ZIP | [City crash workflow](city-crash-data.md) |
| Generate a city point layer and open it in mapping software | [City mapping](city-crash-mapping.md) |
| Receive crash data, compare consumers or restore retained pins | [Crash updates and recovery](crash-updates-and-recovery.md) |
| Refresh citywide bicycle traffic stress and its dependencies | [Traffic stress](traffic-stress.md) |
| Refresh activity measurements, replay receipts and review the monitoring index | [Activity workflow](activity.md) and [implementation plan](activity-implementation-plan.md) |
| Find active data, private reviews or backups | [Private workspace](private-workspace.md) |
| Understand the filesystem migration and rollback | [Layout migration](layout-migration.md) |

Use [module commands](../../scripts/README.md) from the repository root. Local path overrides belong in config/paths.local.json, using [the example](../../config/paths.example.json). Crash tools need the editable pipeline environment. The [hub test group](../../tests/README.md) uses the Python standard library.

- [Traffic warrant updates](traffic-warrants.md): all-mode inputs, validation, immutable publication and automatic consumer handoff.

[Neighborhood study operations](neighborhood-traffic-studies.md)
