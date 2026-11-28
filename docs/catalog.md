# Technology catalog contract

[English](catalog.md) · [Português](catalog.pt-BR.md) · [Español](catalog.es.md)

The JSON catalog is the canonical registry metadata, not a lesson bank or active deployment lock. Only published guides are listed. Stable IDs and all three descriptions are required. Adding a guide requires a reviewed adapter, source evidence and schema/validator extension as needed.

Protected main is for current localized navigation; the release tag and resolved commit identify presentation; consumer_lock.revision identifies immutable learning content. Resolve documentation and reference validator paths at the release commit. Independently trust the tooling and apply each upstream validator before activating a consumer lock.

Inventory snapshots were verified against pinned manifests, assessment indexes/records and Git command categories. Entries include lesson, project, reference and assessment kinds as applicable. Git challenges are not Python coding exercises. Keep upstream lock field names and exact versions; do not sum heterogeneous assessments as proficiency. No content duplication, runtime, ingestion or deployment.

Run `python scripts/catalog.py` and `python -m unittest discover -s tests -v`. Offline validation checks strict JSON, the restricted structural schema keywords in use, metadata semantics and exact localized README projection. It does not prove remote publication, source existence, full content validity, comprehensive security or translation quality.

[JSON](../catalog/technologies.json) · [Schema](../schemas/technology-catalog.schema.json)

Presentation order follows the catalog array in initial publication order, not alphabetical ID order. Python precedes Git. Append each newly published guide at the end; new releases of existing guides retain their positions. README lists and badge rows must follow that order.
