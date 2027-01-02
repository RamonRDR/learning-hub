# ADR 0013: Docker, Backend Capstone e Application Security são o oitavo, o nono e o décimo guias

[English](0013-docker-capstone-security.md) · [Português](0013-docker-capstone-security.pt-BR.md) · [Español](0013-docker-capstone-security.es.md)

**Status: Aceito; o mantenedor aprovou o formato do rodapé.**

Decisão: o hub registra as releases v1.0.0 dos guias Docker, Backend Capstone e Application Security, nesta ordem, depois do Software Testing. O catálogo usa o schema 1.6.0 com os adaptadores revisados `docker`, `backend-capstone` e `application-security`, e o lock de sincronização cita o commit de conteúdo desta mudança ([Catálogo](../catalog.pt-BR.md), [Sincronização](../synchronization.pt-BR.md)).

O rodapé dos cards localizados do hub tem um formato novo, porque uma linha não tem espaço para um oitavo nome ([ADR 0012](0012-software-testing-study-guide.pt-BR.md)). Os dez nomes ficam em duas linhas centralizadas, em y=355 e y=381. Antes de cada nome, um ponto de raio 5 tem a cor aprovada do guia. Os nomes estão em Inter Medium em contornos, com 15 px, em Off White, então nenhum nome depende da cor do ponto. "Security" é o nome curto do Application Security, como no badge de estudo dele. A linha "EN / PT-BR / ES" saiu: o bloco de idiomas já mostra o total. A linha mais larga tem 481 px, dentro dos 584 px dos blocos de números, e as duas linhas são iguais nos três idiomas.

A baseline dos cards passa a ser a V1.7: a V1.6 com apenas o rodapé alterado. A guarda do gerador fixa os três blobs V1.7; os slots numéricos, a escala, as âncoras, o limite de largura, o slogan e os contornos dos dígitos não mudam.

O sincronizador agora lê o layout atual do perfil: um parágrafo com os badges e, depois, uma tabela com uma linha por guia. A grade anterior, de duas colunas, é recusada.

Consequências: os repositórios consumidores não incorporam o card. Os badges e links deles só mudam pelos próprios PRs revisados. Sem release, tag, deploy ou infraestrutura paga. Reversão por PR de revert revisado.

[Geração de cards](../card-generation.pt-BR.md) · [Branding](../branding.pt-BR.md)
