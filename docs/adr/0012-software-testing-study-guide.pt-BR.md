# ADR 0012: Software Testing Study Guide é o sétimo guia

[English](0012-software-testing-study-guide.md) · [Português](0012-software-testing-study-guide.pt-BR.md) · [Español](0012-software-testing-study-guide.es.md)

**Status: Aceito; o mantenedor aprovou a arte.**

Decisão: o hub registra o Software Testing Study Guide v1.0.0 como o sétimo guia publicado, depois do FastAPI. O catálogo usa o schema 1.5.0 com um adaptador `software-testing` revisado, e o lock de sincronização cita o commit de conteúdo desta mudança ([Catálogo](../catalog.pt-BR.md), [Sincronização](../synchronization.pt-BR.md)).

O rodapé dos cards localizados do hub cita os sete guias que o card conta. A linha de temas em y=360 agora é "Python / Git / SQL / Terminal / HTTP & API / FastAPI / Software Testing", centralizada em x=320; os idiomas continuam em y=381. A cor, a escala e a Inter Medium em contornos continuam como na V1.5. Os contornos de glifos existentes são reutilizados byte a byte; só f e w são contornos novos da Inter Medium. A linha de temas tem 572 px em um card de 640 px, dentro dos 584 px dos blocos de números. Não há espaço para outro nome, então o próximo guia precisa de um novo formato de rodapé e de uma decisão própria.

A baseline dos cards passa a ser a V1.6: a V1.5 com apenas a linha de temas alterada. A guarda do gerador fixa os três blobs V1.6; os slots numéricos, a escala, as âncoras, o limite de largura, o slogan e os contornos dos dígitos não mudam.

Consequências: os repositórios consumidores não incorporam o card. Os badges e links deles só mudam pelos próprios PRs revisados. Sem release, tag, deploy ou infraestrutura paga. Reversão por PR de revert revisado.

[ADR 0011](0011-card-footer-fastapi.pt-BR.md) · [Geração de cards](../card-generation.pt-BR.md) · [Branding](../branding.pt-BR.md)
