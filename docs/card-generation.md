# LH-03D1B: Card generation specification and acceptance

[English](card-generation.md) · [Português](card-generation.pt-BR.md) · [Español](card-generation.es.md)

Run `python scripts/generate_cards.py` (check) and `python scripts/generate_cards.py --write` (explicit regeneration). Shared `hub_metrics` supplies card title, visible values and README alt text. Templates retain the exact approved 640 × 400 artwork. The four slots use the original scale, fixed anchors, digit advances without kerning, and a 250 px width ceiling. No shrink, clipping, new badge or release. Plan all three locales before writing; invalid input fails without writes, but filesystem failure is not atomic. Tasks: establish baseline and provenance; extract digit subset; implement shared metrics and generator; test baseline, digits, boundaries, invalid catalog, templates, path confinement, drift, idempotence and preflight; add CI; independent review and squash approval. Acceptance: three byte-identical baseline outputs, deterministic changed values, valid static SVGs, unchanged other assets/pins, no fonts or network, public locale parity, Actions/Codex/final audit. Verify changed inventory rendering in a review before approving future visual changes. Roll back by reviewed revert PR.

[ADR 0002](adr/0002-deterministic-cards.md) · [OFL 1.1](assets/card-templates/OFL-1.1.txt)

LH-04A: the approved card baseline is V1.1, V1 with only the footer topic line changed to "Python / Git / SQL"; the guard pins the three V1.1 blobs. The numeric slots, scale, anchors and width ceiling are unchanged. [ADR 0005](adr/0005-sql-study-guide.md)

LH-06A: the approved card baseline is V1.2, V1 with only the footer topic line changed to "Python / Git / SQL / Terminal"; the guard pins the three V1.2 blobs. The numeric slots, scale, anchors and width ceiling are unchanged. [ADR 0008](adr/0008-terminal-cli-study-guide.md)

ADR 0009: the approved card baseline is V1.3, V1.2 with only the slogan line changed to the guides' slogan "Study. Understand. Practice." (localized); the guard pins the three V1.3 blobs. The numeric slots, scale, anchors, width ceiling and footer are unchanged. [ADR 0009](adr/0009-card-guide-slogan.md)

ADR 0010: the approved card baseline is V1.4, V1.3 with only the footer topic line changed to "Python / Git / SQL / Terminal / HTTP & API"; the guard pins the three V1.4 blobs. The numeric slots, scale, anchors, width ceiling and slogan are unchanged. [ADR 0010](adr/0010-card-footer-http-api.md)

ADR 0011: the approved card baseline is V1.5, V1.4 with only the footer changed: "Python / Git / SQL / Terminal / HTTP & API / FastAPI" on one line and "EN / PT-BR / ES" on the next; the guard pins the three V1.5 blobs. The numeric slots, scale, anchors, width ceiling and slogan are unchanged. [ADR 0011](adr/0011-card-footer-fastapi.md)

ADR 0012: the approved card baseline is V1.6, V1.5 with only the topic line changed: "Python / Git / SQL / Terminal / HTTP & API / FastAPI / Software Testing". The guard pins the three V1.6 blobs. The numeric slots, scale, anchors, width ceiling, slogan and language line are unchanged. The topic line has no room for an eighth name. [ADR 0012](adr/0012-software-testing-study-guide.md)

ADR 0013: the approved card baseline is V1.7, V1.6 with only the footer changed: the ten guide names in two lines, each after a dot in the color of the guide, and no language line. The guard pins the three V1.7 blobs. The numeric slots, scale, anchors, width ceiling and slogan are unchanged. [ADR 0013](adr/0013-docker-capstone-security.md)
