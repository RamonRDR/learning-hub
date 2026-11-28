# ADR 0002: Deterministic card generation

[English](0002-deterministic-cards.md) · [Português](0002-deterministic-cards.pt-BR.md) · [Español](0002-deterministic-cards.es.md)

Decision: generate only the four numeric outline groups and accessible title from validated catalog metrics. Preserve all permanent V1 geometry and labels. Extract decimal digit outlines and advances from local Inter Bold 4.001 (2048 units/em), embedded revision 9221beed3; the four digits used by V1 and their positions match all three approved SVGs exactly. The font source SHA-256 is 9fc6261e817d0b1b2bf1953d8799bb1c837d11aeebbf83ae352e7b4d6de6425d. The subset is outline data, not a font binary, distributed under OFL 1.1 with the original notice. No runtime font or network dependency. Reconstruct the approved Git blobs as a geometry guard. Reject malformed templates and overflow before any write. OS-level write failures are not transactional. Alternatives rejected: system text and runtime font conversion. New card layout or typeface requires maintainer approval.

[Source revision](https://github.com/rsms/inter/commit/9221beed3e5b521ce94050ca542f568755c17c22) · [OFL 1.1](../assets/card-templates/OFL-1.1.txt) · [Specification](../card-generation.md)
