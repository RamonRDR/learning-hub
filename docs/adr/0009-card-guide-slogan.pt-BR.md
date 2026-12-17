# ADR 0009: Slogan dos cards alinhado aos guias

[English](0009-card-guide-slogan.md) · [Português](0009-card-guide-slogan.pt-BR.md) · [Español](0009-card-guide-slogan.es.md)

**Status: Aceito; o mantenedor aprovou a arte.**

Decisão: os cards localizados do hub trazem o slogan dos guias definido no [ADR 0006](0006-guide-slogan.pt-BR.md): "Study. Understand. Practice." (inglês), "Estude. Entenda. Pratique." (português) e "Estudia. Comprende. Practica." (espanhol). Ele substitui "Explore. Learn. Build.", "Explore. Aprenda. Construa." e "Explora. Aprende. Construye." nos cards, que o ADR 0006 tinha mantido. Só a linha do slogan muda: Inter Medium em contornos, com a mesma cor, escala e origem. Os contornos anteriores foram primeiro reproduzidos byte a byte a partir da mesma fonte. Uma comparação renderizada com os cards V1.2 só difere dentro da linha do slogan.

A baseline dos cards passa a ser a V1.3: a V1.2 com apenas a linha do slogan alterada. A guarda do gerador fixa os três blobs V1.3; slots numéricos, escala, âncoras, limite de largura, rodapé e contornos dos dígitos não mudam. O catálogo, o lock de sincronização e o inventário de assets dele não mudam, então nenhum re-pin é necessário.

Consequências: os repositórios consumidores não incorporam o card e não mudam. Sem release, tag, deploy ou infraestrutura paga. Rollback por PR de revert revisado.

[ADR 0006](0006-guide-slogan.pt-BR.md) · [Geração de cards](../card-generation.pt-BR.md) · [Branding](../branding.pt-BR.md)
