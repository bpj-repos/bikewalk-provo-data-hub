# Provo neighborhood traffic studies

The [version 1 contract](../../data-definitions/neighborhood-traffic-studies/schema.json) covers completed district studies, including speed and calming work. This is a staging workflow. No release is implied. PSW owns preliminary reviews and resident requests. This dataset contains only public City evidence. Do not use it as independent evidence when replaying a preliminary study.

A stable study ID identifies an investigation. Keep one study across presentations and alternative actions. Link a separate restudy with relatedStudyIds. Increment revision for corrections. Cite each original or revised file by sourceVersionId and slide, table or page. Keep identical bytes under both document references. Preserve partial dates and nulls. Never substitute a meeting date for measurement dates. Keep scope at the study level unless the source assigns specific sites. Omit unresolved geometry and document that limitation. Keep observations with value, unit, time window, direction, sample size and shared sample ID when applicable. Preserve conflicting values and explain them.

Report the exact rule, edition, criterion, comparator, threshold and supporting observation IDs where available. Leave tests empty if none were reported. Separate options, recommendations, decisions and completed work with dated citations. Link aggregate crashes as measurements. Only exact, reviewed crash IDs with a matching map archive and supporting citation belong in crashRefs.

See [operations](../operations/neighborhood-traffic-studies.md) for discovery, approval and recovery.
