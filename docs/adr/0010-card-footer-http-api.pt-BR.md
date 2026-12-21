# ADR 0010: Rodapé dos cards inclui HTTP & API

[English](0010-card-footer-http-api.md) · [Português](0010-card-footer-http-api.pt-BR.md) · [Español](0010-card-footer-http-api.es.md)

**Status: Aceito; o mantenedor aprovou a arte.**

Decisão: a linha de temas do rodapé dos cards localizados do hub passa a ser "Python / Git / SQL / Terminal / HTTP & API", para nomear os cinco guias publicados que o card contabiliza. A parte "| EN / PT-BR / ES", a cor, a escala, a linha de base, o espaçamento do separador e a Inter Medium em contornos continuam como na V1.3, e a linha é recentralizada em x=320. Os contornos de glifos existentes são reaproveitados byte a byte; só H, &, A e I são contornos novos da Inter Medium. A geometria do rodapé da V1.3 foi primeiro reproduzida a partir dos mesmos avanços, com início em x=115.419. Uma comparação renderizada com os cards V1.3 só difere dentro da linha do rodapé.

A baseline dos cards passa a ser a V1.4: a V1.3 com apenas a linha de temas do rodapé alterada. A guarda do gerador fixa os três blobs V1.4; slots numéricos, escala, âncoras, limite de largura, slogan e contornos dos dígitos não mudam. O catálogo, o lock de sincronização e o inventário de assets dele não mudam, então nenhum re-pin é necessário.

Consequências: os repositórios consumidores não incorporam o card e não mudam. Sem release, tag, deploy ou infraestrutura paga. Rollback por PR de revert revisado.

[ADR 0009](0009-card-guide-slogan.pt-BR.md) · [Geração de cards](../card-generation.pt-BR.md) · [Branding](../branding.pt-BR.md)
