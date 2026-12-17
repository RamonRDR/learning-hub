# ADR 0008: Terminal & CLI Study Guide registration

[English](0008-terminal-cli-study-guide.md) · [Português](0008-terminal-cli-study-guide.pt-BR.md) · [Español](0008-terminal-cli-study-guide.es.md)

**Status: Accepted for LH-06A; publication subject to maintainer approval.**

Decision: register the Terminal & CLI Study Guide as the fourth published guide, appended after SQL. Its release is v1.0.0 (ad01054); its consumer lock keeps the guide's own revision-lock fields (lockVersion, guideId, revision, tree, versions and blobs) at that commit, and catalog content tree and manifest blob must equal the locked values. The reviewed `terminal` adapter requires the challenge exercise kind and the command inventory (120 commands, 14 categories, equal to the reference entries); operation fields stay SQL-only. The catalog schema becomes 1.2.0, an additive change. Terminal counts are not summed with other guides' assessments as proficiency.

The Terminal study badges are byte-identical copies of the Terminal v1.0.0 assets and pass the existing static SVG allowlist unchanged. Cards keep the approved V1 geometry; only the footer topic line changes to "Python / Git / SQL / Terminal" (outlined Inter Medium, same color and centre), and the card baseline guard moves to these V1.2 blobs with the maintainer's approval.

The synchronizer adds terminal to the reviewed adapter list and the Terminal guide as a target. Blocks list every guide in publication order; the related-topics label names the current guide first, then the others. Recognized inputs are the current projection, the projections integrated while fewer guides were published (from each consumer's own publication onwards, plus the earlier two-guide forms) and, per guide, the block authored in its release README: the SQL v1.0.0 block with three guides and the Terminal v1.0.0 block with four guides. Missing study badges of newly published guides are created; existing divergent artwork still fails closed. The profile adapter is unchanged: the maintainer adds the Terminal cell as the second cell of the second grid row before synchronization.

Consequences: the synchronization lock is refreshed in this change and pinned to its parent content commit, then re-pinned to the merged main commit by a separate reviewed PR. The AC-27 evidence remains valid only for its fixed two-guide snapshots and is not re-run here. Consumer repositories change only through their own approved PRs. No release, tag, deployment or paid infrastructure. Rollback by reviewed revert PR.

[ADR 0005](0005-sql-study-guide.md) · [Catalog](../catalog.md) · [Synchronization](../synchronization.md)
