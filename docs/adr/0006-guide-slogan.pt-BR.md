# ADR 0006: Slogan do Learning Hub alinhado aos guias

[English](0006-guide-slogan.md) · [Português](0006-guide-slogan.pt-BR.md) · [Español](0006-guide-slogan.es.md)

**Status: Aceito para a LH-05A; publicação sujeita à aprovação do mantenedor.**

Decisão: o Learning Hub usa o slogan que seus guias já publicam: "Study. Understand. Practice." (inglês), "Estude. Entenda. Pratique." (português) e "Estudia. Comprende. Practica." (espanhol). Ele substitui "Explore. Learn. Build.", "Explore. Aprenda. Construa." e "Explora. Aprende. Construye.". Os banners localizados e a prévia do repositório mudam apenas na linha do slogan: Inter Medium em contornos, com a mesma cor, escala e origem. Os contornos anteriores foram primeiro reproduzidos byte a byte a partir da mesma fonte. O mantenedor aprovou a arte.

O badge institucional "Explore o Learning Hub" é um convite para visitar o hub, não o slogan, então continua igual. O catálogo, os cards e os doze assets travados não mudam, e o inventário de assets do lock de sincronização também não.

O sincronizador projeta o slogan novo. Um bloco ou cabeçalho de perfil que ainda traga o slogan anterior é aceito apenas como entrada para reescrita, junto com todas as entradas que ele já reconhecia. Qualquer outro slogan continua falhando de forma fechada.

Consequências: o lock é re-fixado no commit mesclado da main por um PR revisado separado. Os repositórios consumidores mudam apenas pelos próprios PRs aprovados (Python, Git, perfil e SQL). A imagem de prévia social nas configurações do repositório é enviada pelo mantenedor. Sem release, tag, deploy ou infraestrutura paga. Rollback por PR de revert revisado.

[ADR 0005](0005-sql-study-guide.pt-BR.md) · [Branding](../branding.pt-BR.md) · [Sincronização](../synchronization.pt-BR.md)
