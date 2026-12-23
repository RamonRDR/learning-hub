# ADR 0011: The card footer names FastAPI on two lines

[English](0011-card-footer-fastapi.md) · [Português](0011-card-footer-fastapi.pt-BR.md) · [Español](0011-card-footer-fastapi.es.md)

**Status: Accepted; the maintainer approved the artwork.**

Decision: the footer of the localized hub cards names the six published guides that the card counts. The topic line "Python / Git / SQL / Terminal / HTTP & API / FastAPI" is at y=360 and the languages "EN / PT-BR / ES" are at y=381, both centered at x=320. With six names, one line with the separator of V1.4 would pass the margins of the metric tiles, so the separator "|" is removed. The color, the scale and outlined Inter Medium stay as in V1.4. The existing glyph outlines are reused byte for byte; only F and s are new Inter Medium outlines. The topic line is 417 px wide in a 640 px card, so it also has room for the next guide.

The card baseline becomes V1.5: V1.4 with only the footer changed. The generator guard pins the three V1.5 blobs; the numeric slots, the scale, the anchors, the width ceiling, the slogan and the digit outlines do not change.

This change also registers the FastAPI Study Guide v1.0.0 as the sixth guide, with catalog schema 1.4.0 and a synchronization lock that names the content commit of this change ([Catalog](../catalog.md), [Synchronization](../synchronization.md)).

Consequences: consumer repositories do not embed the card. Their badges and links change only through their own reviewed PRs. No release, tag, deployment or paid infrastructure. Rollback by reviewed revert PR.

[ADR 0010](0010-card-footer-http-api.md) · [Card generation](../card-generation.md) · [Branding](../branding.md)
