# ADR 0006: Learning Hub slogan aligned with the guides

[English](0006-guide-slogan.md) · [Português](0006-guide-slogan.pt-BR.md) · [Español](0006-guide-slogan.es.md)

**Status: Accepted for LH-05A; publication subject to maintainer approval.**

Decision: the Learning Hub uses the slogan its guides already publish: "Study. Understand. Practice." (English), "Estude. Entenda. Pratique." (Portuguese) and "Estudia. Comprende. Practica." (Spanish). It replaces "Explore. Learn. Build.", "Explore. Aprenda. Construa." and "Explora. Aprende. Construye.". The localized banners and the repository preview change only in the slogan line: outlined Inter Medium, with the same colour, scale and origin. The previous outlines were first reproduced byte-exact from the same font. The maintainer approved the artwork.

The institutional badge "Explore Learning Hub" is an invitation to visit the hub, not the slogan, so it stays unchanged. The catalog, the cards and the twelve locked assets do not change, and neither does the synchronization lock's asset inventory.

The synchronizer projects the new slogan. A block or profile heading that still carries the previous slogan is accepted only as an input to rewrite, together with every input it already recognized. Any other slogan still fails closed.

Consequences: the lock is re-pinned to the merged main commit by a separate reviewed PR. Consumer repositories change only through their own approved PRs (Python, Git, profile and SQL). The social preview image in the repository settings is uploaded by the maintainer. No release, tag, deployment or paid infrastructure. Rollback by reviewed revert PR.

[ADR 0005](0005-sql-study-guide.md) · [Branding](../branding.md) · [Synchronization](../synchronization.md)
