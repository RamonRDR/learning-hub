# ADR 0010: Card footer lists HTTP & API

[English](0010-card-footer-http-api.md) · [Português](0010-card-footer-http-api.pt-BR.md) · [Español](0010-card-footer-http-api.es.md)

**Status: Accepted; the maintainer approved the artwork.**

Decision: the footer topic line of the localized hub cards becomes "Python / Git / SQL / Terminal / HTTP & API", so it names the five published guides that the card counts. The "| EN / PT-BR / ES" part, the colour, scale, baseline, separator spacing and outlined Inter Medium stay as in V1.3, and the line is re-centred at x=320. The existing glyph outlines are reused byte for byte; only H, &, A and I are new outlines from Inter Medium. The V1.3 footer geometry was first reproduced from the same advances, start x=115.419. A rendered comparison with the V1.3 cards differs only inside the footer line.

The card baseline becomes V1.4: V1.3 with only the footer topic line changed. The generator guard pins the three V1.4 blobs; the numeric slots, scale, anchors, width ceiling, slogan and digit outlines are unchanged. The catalog, the synchronization lock and its asset inventory do not change, so no re-pin is needed.

Consequences: consumer repositories do not embed the card and do not change. No release, tag, deployment or paid infrastructure. Rollback by reviewed revert PR.

[ADR 0009](0009-card-guide-slogan.md) · [Card generation](../card-generation.md) · [Branding](../branding.md)
