# ADR 0001: Central registry boundaries

[English](0001-central-registry.md) · [Português](0001-central-registry.pt-BR.md) · [Español](0001-central-registry.es.md)

**Status: Accepted for LH-03A implementation; publication subject to maintainer approval.**

Independent guides have different curriculum and assessment contracts. A shared entry point must discover and connect them without copying their content or changing their releases.

Maintain a README-first registry of metadata, catalog, documentation and deterministic validation. Introduce the machine-readable catalog in LH-03B. Guide repositories remain authoritative; future consumers use approved per-guide immutable revisions and contracts. Current guide navigation points to protected main, while pedagogical references point to published releases. No shared schema is imposed on guide content in this foundation.

The registry is a small, separately governed repository. Catalog evolution, brand assets, generators, career pathways and website delivery require subsequent reviewed changes. A registry update cannot authorize a guide release or modify its canonical pin.

[Constitution](../constitution.md)
