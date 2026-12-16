# ADR 0005: SQL Study Guide registration and multi-guide synchronization

[English](0005-sql-study-guide.md) · [Português](0005-sql-study-guide.pt-BR.md) · [Español](0005-sql-study-guide.es.md)

**Status: Accepted for LH-04A; publication subject to maintainer approval.**

Decision: register the SQL Study Guide as the third published guide, appended after Python and Git. Its release is v1.0.0 (522f7b6); its consumer lock keeps the guide's own revision-lock fields (lockVersion, guideId, revision, tree, versions and blobs) at that commit, and catalog content tree and manifest blob must equal the locked values. The reviewed `sql` adapter requires the query-exercise kind and the operation inventory (100 operations, 12 categories, equal to the reference entries); command fields stay Git-only and operation fields SQL-only. The catalog schema becomes 1.1.0, an additive change. SQL counts are not summed with other guides' assessments as proficiency.

The SQL study badges are byte-identical copies of the SQL v1.0.0 assets. Their cylinder symbol uses `ellipse`, so the static SVG allowlist adds `ellipse` and `ry`; active content and external references remain rejected. Cards keep the approved V1 geometry; only the footer topic line changes to "Python / Git / SQL" (outlined Inter Medium, same color and centre), and the card baseline guard moves to these V1.1 blobs with the maintainer's approval.

The synchronizer generalizes from two adapters to the reviewed list python, git, sql and adds the SQL guide as a target. Blocks list every guide in publication order; the related-topics label names the current guide first, then the others. Recognized inputs are the current projection, the two-guide projections integrated before SQL (with and without the institutional badge) and, for SQL only, the block authored in its v1.0.0 README. Missing study badges of newly published guides are created; existing divergent artwork still fails closed. The profile adapter still projects only the institutional badge and verifies an authored table with one 50% cell per guide; the maintainer adds the SQL cell as a second row of the two-column grid before synchronization.

Consequences: the synchronization lock is refreshed in this change and pinned to its parent content commit, then re-pinned to the merged main commit by a separate reviewed PR. The AC-27 evidence remains valid only for its fixed two-guide snapshots and is not re-run here; refreshing its pins after the consumer PRs is separate work. Consumer repositories change only through their own approved PRs. No release, tag, deployment or paid infrastructure. Rollback by reviewed revert PR.

[ADR 0003](0003-consumer-synchronization.md) · [Catalog](../catalog.md) · [Synchronization](../synchronization.md)
