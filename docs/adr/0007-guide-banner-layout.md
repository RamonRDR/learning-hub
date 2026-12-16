# ADR 0007: Learning Hub banners in the guide layout

[English](0007-guide-banner-layout.md) · [Português](0007-guide-banner-layout.pt-BR.md) · [Español](0007-guide-banner-layout.es.md)

**Status: Accepted for LH-05B; publication subject to maintainer approval.**

Decision: the localized banners and the repository preview use the layout of the Python, Git and SQL guide banners. Each one keeps the hub symbol on the left, followed by a white divider in the banners only. Then come the kicker "RAMON RODRIGUEZ" in cyan, "Learning" in white and "Hub" in the hub accent `#59E1FF`, all in outlined Inter Bold, and the localized slogan in outlined Inter Regular. The repository preview adds "EN / PT-BR / ES". The positions and scales are the guides' own, and the text drawing method was first checked byte-exact against the SQL and Git artwork. Three corner accent stripes with the guides' geometry use `#3E9DB2`, `#00D0C9` and `#59E1FF`. The outer frame and the preview's descriptive line are removed, as the guides do not have them. The maintainer approved the artwork.

The symbol, the institutional badge, the cards, the catalog, the twelve locked assets and the synchronization lock are unchanged. The English banner's accessible title now describes the artwork like the localized ones.

Consequences: no consumer repository changes, because consumers do not copy these assets. The maintainer uploads the social preview image in the repository settings. No release, tag, deployment or paid infrastructure. Rollback by reviewed revert PR.

[ADR 0006](0006-guide-slogan.md) · [Branding](../branding.md)
