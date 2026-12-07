# Private workspace

The ignored private directory is restricted to authorized maintainers.

| Location | Contents |
|---|---|
| active/crashes/collection | Active pointers, immutable collection releases, retained incident inputs and source snapshots |
| active/crashes/geography | Supporting geographic sources and normalized artifacts |
| active/crashes/review-evidence | Documents and evidence referenced by accepted reviews |
| intake | Deliveries as received |
| candidates | Proposed packages grouped by dataset |
| reviews | Comparisons, audits and review reports |
| exports | Consumer handoffs and adoption evidence |
| backups | Recovery archives, verifiers and inventories |
| archive | Superseded experiments and preserved historical layouts |
| migrations | Restricted relocation inventories and verification records |

New private run directories use YYYY-MM-DD-description. Keep immutable bundles internally intact. The collection engine retains its established datastores, incident-inputs, incident-updates and sources subdirectories. The local README explains those implementation directories.

Routine commands select active roots from the crash configuration. Historical manifest paths resolve through active/crashes/path-map.json with checksum verification. The original paths remain part of the audit record. No implicit search for the newest similarly named file selects a source.


## Mac and GEEKOM workspaces — December 7, 2026

The GEEKOM development clone is /home/codex-dev/dev/bwp-data-hub. Its .venv
uses Python 3.12 and the declared crash-producer dependencies. Set
BWP_SOURCE_REPO to /home/codex-dev/dev/bikewalk-provo; that clone contains the
full source history needed for catalog assembly.

The initial private copy verified 36,559 files and 18 relative links, about
36.0 GiB. Archives, backup generations, caches, browser environments and Mac
virtual environments are excluded. Configuration in config/paths.local.json
uses relative roots and private/migrations/2026-12-07-geekom/path-map.json.
The existing RestorePaths implementation verified the active collection and
47 source references before relocating only the mutable pointer. Its original
bytes and proof remain in that migration directory. Immutable source records
and manifests keep their original bytes.

Both machines have independent private workspaces, not synchronized writable
data. Coordinate active collection changes and hand off the intended snapshot
before continuing another machine's work. Existing Mac schedules stay on the
Mac. No source acquisition, publication or consumer adoption ran during setup.

Verification: 56 hub tests, 260 crash tests (one existing skip), a full catalog
rebuild, and reading the active 1,927-record collection with no missing reviewed
summaries. Copy manifests and setup logs are private under
~/.local/state/geekom-project-access on each machine.
