# ADR 0013: Docker, Backend Capstone and Application Security are the eighth, ninth and tenth guides

[English](0013-docker-capstone-security.md) · [Português](0013-docker-capstone-security.pt-BR.md) · [Español](0013-docker-capstone-security.es.md)

**Status: Accepted; the maintainer approved the footer layout.**

Decision: the hub registers the v1.0.0 releases of the Docker, Backend Capstone and Application Security study guides, in this order, after Software Testing. The catalog uses schema 1.6.0 with the reviewed adapters `docker`, `backend-capstone` and `application-security`, and the synchronization lock names the content commit of this change ([Catalog](../catalog.md), [Synchronization](../synchronization.md)).

The footer of the localized hub cards has a new layout, because one line has no room for an eighth name ([ADR 0012](0012-software-testing-study-guide.md)). The ten names are in two centered lines, at y=355 and y=381. Before each name, a dot of radius 5 has the approved color of the guide. The names are in outlined Inter Medium at 15 px, in Off White, so no name depends on the color of its dot. "Security" is the short name of Application Security, as in its study badge. The "EN / PT-BR / ES" line is gone: the languages tile already has the total. The wider line has 481 px, inside the 584 px of the metric tiles, and both lines are the same in the three languages.

The card baseline becomes V1.7: V1.6 with only the footer changed. The generator guard pins the three V1.7 blobs; the numeric slots, the scale, the anchors, the width ceiling, the slogan and the digit outlines do not change.

The synchronizer now reads the current layout of the profile: one paragraph with the badges, then a table with one row for each guide. The earlier grid of two columns is refused.

Consequences: consumer repositories do not embed the card. Their badges and links change only through their own reviewed PRs. No release, tag, deployment or paid infrastructure. Rollback by reviewed revert PR.

[Card generation](../card-generation.md) · [Branding](../branding.md)
