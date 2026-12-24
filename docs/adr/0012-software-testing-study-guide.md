# ADR 0012: Software Testing Study Guide is the seventh guide

[English](0012-software-testing-study-guide.md) · [Português](0012-software-testing-study-guide.pt-BR.md) · [Español](0012-software-testing-study-guide.es.md)

**Status: Accepted; the maintainer approved the artwork.**

Decision: the hub registers the Software Testing Study Guide v1.0.0 as the seventh published guide, after FastAPI. The catalog uses schema 1.5.0 with a reviewed `software-testing` adapter, and the synchronization lock names the content commit of this change ([Catalog](../catalog.md), [Synchronization](../synchronization.md)).

The footer of the localized hub cards names the seven guides that the card counts. The topic line at y=360 is now "Python / Git / SQL / Terminal / HTTP & API / FastAPI / Software Testing", centered at x=320; the languages stay at y=381. The color, the scale and outlined Inter Medium stay as in V1.5. The existing glyph outlines are reused byte for byte; only f and w are new Inter Medium outlines. The topic line is 572 px wide in a 640 px card, inside the 584 px of the metric tiles. It has no room for another name, so the next guide needs a new footer layout and its own decision.

The card baseline becomes V1.6: V1.5 with only the topic line changed. The generator guard pins the three V1.6 blobs; the numeric slots, the scale, the anchors, the width ceiling, the slogan and the digit outlines do not change.

Consequences: consumer repositories do not embed the card. Their badges and links change only through their own reviewed PRs. No release, tag, deployment or paid infrastructure. Rollback by reviewed revert PR.

[ADR 0011](0011-card-footer-fastapi.md) · [Card generation](../card-generation.md) · [Branding](../branding.md)
