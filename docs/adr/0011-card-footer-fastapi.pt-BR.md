# ADR 0011: O rodapé dos cards cita FastAPI em duas linhas

[English](0011-card-footer-fastapi.md) · [Português](0011-card-footer-fastapi.pt-BR.md) · [Español](0011-card-footer-fastapi.es.md)

**Status: Aceito; o mantenedor aprovou a arte.**

Decisão: o rodapé dos cards localizados do hub cita os seis guias publicados que o card conta. A linha de temas "Python / Git / SQL / Terminal / HTTP & API / FastAPI" fica em y=360 e os idiomas "EN / PT-BR / ES" ficam em y=381, as duas centralizadas em x=320. Com seis nomes, uma linha com o separador da V1.4 passaria das margens dos blocos de números, por isso o separador "|" sai. A cor, a escala e a Inter Medium em contornos continuam como na V1.4. Os contornos de glifos existentes são reutilizados byte a byte; só F e s são contornos novos da Inter Medium. A linha de temas tem 417 px em um card de 640 px, então também há espaço para o próximo guia.

A baseline dos cards passa a ser a V1.5: a V1.4 com apenas o rodapé alterado. A guarda do gerador fixa os três blobs V1.5; os slots numéricos, a escala, as âncoras, o limite de largura, o slogan e os contornos dos dígitos não mudam.

Esta mudança também registra o FastAPI Study Guide v1.0.0 como o sexto guia, com o schema 1.4.0 do catálogo e um lock de sincronização que cita o commit de conteúdo desta mudança ([Catálogo](../catalog.pt-BR.md), [Sincronização](../synchronization.pt-BR.md)).

Consequências: os repositórios consumidores não incorporam o card. Os badges e links deles só mudam pelos próprios PRs revisados. Sem release, tag, deploy ou infraestrutura paga. Reversão por PR de revert revisado.

[ADR 0010](0010-card-footer-http-api.pt-BR.md) · [Geração de cards](../card-generation.pt-BR.md) · [Branding](../branding.pt-BR.md)
