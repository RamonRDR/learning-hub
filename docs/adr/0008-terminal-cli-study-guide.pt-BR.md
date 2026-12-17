# ADR 0008: Registro do Terminal & CLI Study Guide

[English](0008-terminal-cli-study-guide.md) · [Português](0008-terminal-cli-study-guide.pt-BR.md) · [Español](0008-terminal-cli-study-guide.es.md)

**Status: Aceito para a LH-06A; publicação sujeita à aprovação do mantenedor.**

Decisão: registrar o Terminal & CLI Study Guide como o quarto guia publicado, acrescentado depois do SQL. Sua release é a v1.0.0 (ad01054); seu lock de consumidor mantém os campos do próprio lock de revisão do guia (lockVersion, guideId, revision, tree, versions e blobs) nesse commit, e a árvore de conteúdo e o blob do manifesto no catálogo devem ser iguais aos valores travados. O adaptador revisado `terminal` exige o tipo de exercício challenge e o inventário de comandos (120 comandos, 14 categorias, igual às entradas de referência); campos de operações continuam exclusivos do SQL. O schema do catálogo passa a 1.2.0, uma mudança aditiva. As contagens do Terminal não são somadas às avaliações de outros guias como proficiência.

Os badges de estudo do Terminal são cópias byte a byte dos assets da v1.0.0 do Terminal e passam pela allowlist estática de SVG existente sem alterações. Os cards mantêm a geometria V1 aprovada; apenas a linha de temas do rodapé muda para "Python / Git / SQL / Terminal" (Inter Medium em contornos, mesma cor e centro), e a guarda da baseline dos cards passa para esses blobs V1.2 com aprovação do mantenedor.

O sincronizador acrescenta terminal à lista revisada de adaptadores e o guia Terminal como alvo. Os blocos listam todos os guias em ordem de publicação; o rótulo de temas relacionados cita primeiro o guia atual e depois os demais. Entradas reconhecidas são a projeção atual, as projeções integradas quando havia menos guias publicados (a partir da publicação de cada consumidor, além das formas anteriores com dois guias) e, por guia, o bloco escrito no README da sua release: o bloco da v1.0.0 do SQL com três guias e o bloco da v1.0.0 do Terminal com quatro guias. Badges de estudo ausentes de guias recém-publicados são criados; arte existente divergente continua falhando de forma segura. O adaptador do perfil não muda: o mantenedor acrescenta a célula do Terminal como segunda célula da segunda linha da grade antes da sincronização.

Consequências: o lock de sincronização é atualizado nesta mudança e fixado no commit de conteúdo pai, depois refixado no commit da main após o merge por um PR revisado separado. A evidência AC-27 continua válida apenas para seus snapshots fixos de dois guias e não é reexecutada aqui. Repositórios consumidores mudam apenas por seus próprios PRs aprovados. Sem release, tag, deploy ou infraestrutura paga. Rollback por PR de revert revisado.

[ADR 0005](0005-sql-study-guide.pt-BR.md) · [Catálogo](../catalog.pt-BR.md) · [Sincronização](../synchronization.pt-BR.md)
