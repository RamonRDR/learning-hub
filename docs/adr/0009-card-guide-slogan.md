# ADR 0009: Card slogan aligned with the guides

[English](0009-card-guide-slogan.md) · [Português](0009-card-guide-slogan.pt-BR.md) · [Español](0009-card-guide-slogan.es.md)

**Status: Accepted; the maintainer approved the artwork.**

Decision: the localized hub cards carry the guides' slogan of [ADR 0006](0006-guide-slogan.md): "Study. Understand. Practice." (English), "Estude. Entenda. Pratique." (Portuguese) and "Estudia. Comprende. Practica." (Spanish). It replaces "Explore. Learn. Build.", "Explore. Aprenda. Construa." and "Explora. Aprende. Construye." on the cards, which ADR 0006 had left unchanged. Only the slogan line changes: outlined Inter Medium, with the same colour, scale and origin. The previous outlines were first reproduced byte-exact from the same font. A rendered comparison with the V1.2 cards differs only inside the slogan line.

The card baseline becomes V1.3: V1.2 with only the slogan line changed. The generator guard pins the three V1.3 blobs; the numeric slots, scale, anchors, width ceiling, footer and digit outlines are unchanged. The catalog, the synchronization lock and its asset inventory do not change, so no re-pin is needed.

Consequences: consumer repositories do not embed the card and do not change. No release, tag, deployment or paid infrastructure. Rollback by reviewed revert PR.

[ADR 0006](0006-guide-slogan.md) · [Card generation](../card-generation.md) · [Branding](../branding.md)
