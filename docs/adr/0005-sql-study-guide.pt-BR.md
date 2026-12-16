# ADR 0005: Registro do SQL Study Guide e sincronização com vários guias

[English](0005-sql-study-guide.md) · [Português](0005-sql-study-guide.pt-BR.md) · [Español](0005-sql-study-guide.es.md)

**Status: Aceito para a LH-04A; publicação sujeita à aprovação do mantenedor.**

Decisão: registrar o SQL Study Guide como terceiro guia publicado, acrescentado depois de Python e Git. A release é a v1.0.0 (522f7b6); o lock de consumo mantém os campos do próprio revision lock do guia (lockVersion, guideId, revision, tree, versions e blobs) nesse commit, e a tree e o blob do manifest do catálogo devem ser iguais aos valores travados. O adaptador `sql` revisado exige o tipo query-exercise e o inventário de operações (100 operações, 12 categorias, iguais às entradas de referência); os campos de comandos continuam exclusivos do Git e os de operações, do SQL. O schema do catálogo passa a 1.1.0, uma mudança aditiva. As contagens do SQL não são somadas às avaliações dos outros guias como proficiência.

Os badges de estudo do SQL são cópias byte a byte dos assets da v1.0.0 do SQL. O símbolo de cilindro usa `ellipse`, então a allowlist de SVG estático passa a aceitar `ellipse` e `ry`; conteúdo ativo e referências externas continuam rejeitados. Os cards mantêm a geometria V1 aprovada; só a linha de temas do rodapé muda para "Python / Git / SQL" (Inter Medium em contornos, mesma cor e centro), e a guarda de baseline dos cards passa para esses blobs V1.1 com aprovação do mantenedor.

O sincronizador deixa de supor dois adaptadores e usa a lista revisada python, git, sql, com o guia SQL como novo destino. Os blocos listam todos os guias na ordem de publicação; o rótulo de temas relacionados cita primeiro o guia atual e depois os demais. As entradas reconhecidas são a projeção atual, as projeções de dois guias integradas antes do SQL (com e sem o badge institucional) e, só para o SQL, o bloco escrito no README da v1.0.0. Badges de estudo ausentes de guias recém-publicados são criados; arte existente divergente continua falhando de forma fechada. O adaptador do perfil continua projetando só o badge institucional e verifica uma tabela autoral com uma célula de 50% por guia; o mantenedor acrescenta a célula do SQL como segunda linha da grade de duas colunas antes da sincronização.

Consequências: o lock de sincronização é atualizado nesta mudança e fixado no commit de conteúdo anterior, e depois refixado no commit da main mergeado por um PR revisado separado. A evidência da AC-27 continua válida só para os seus snapshots fixos de dois guias e não é reexecutada aqui; atualizar os pins dela depois dos PRs dos consumidores é trabalho separado. Os repositórios consumidores só mudam pelos seus próprios PRs aprovados. Sem release, tag, deploy ou infraestrutura paga. Rollback por PR de revert revisado.

[ADR 0003](0003-consumer-synchronization.pt-BR.md) · [Catálogo](../catalog.pt-BR.md) · [Sincronização](../synchronization.pt-BR.md)
