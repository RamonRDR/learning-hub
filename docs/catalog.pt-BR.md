# Contrato do catálogo de tecnologias

[English](catalog.md) · [Português](catalog.pt-BR.md) · [Español](catalog.es.md)

O catálogo JSON é o metadado canônico do registro, não um banco de aulas ou lock ativo de deploy. Lista somente guias publicados. IDs estáveis e as três descrições são obrigatórios. Adicionar um guia exige adaptador revisado, evidências das fontes e ampliação do schema/validador quando necessário.

A main protegida serve à navegação localizada atual; a tag da release e seu commit resolvido identificam a apresentação; consumer_lock.revision identifica o conteúdo imutável. Resolva caminhos da documentação e do validador de referência no commit da release. Confie nas ferramentas de forma independente e aplique o validador de origem de cada guia antes de ativar um lock de consumo.

Os inventários foram verificados nos manifests fixados, índices/registros de avaliações e categorias de comandos Git. Entradas incluem lesson, project, reference e assessment quando aplicável. Desafios Git não são exercícios Python. Preserve os nomes e versões exatos dos locks de origem; não some avaliações heterogêneas como proficiência. Sem duplicação, runtime, importação ou deploy.

Execute `python scripts/catalog.py` e `python -m unittest discover -s tests -v`. A validação offline verifica JSON estrito, palavras-chave estruturais restritas do schema em uso, semântica dos metadados e projeção exata dos READMEs. Não comprova publicação remota, existência das fontes, validade integral do conteúdo, segurança abrangente ou qualidade de tradução.

[JSON](../catalog/technologies.json) · [Schema](../schemas/technology-catalog.schema.json)

A ordem de apresentação segue o array do catálogo, na sequência de publicação inicial, e não a ordem alfabética dos IDs. Python precede Git, depois vem SQL e então Terminal. Acrescente cada novo guia publicado ao final; novas releases de guias existentes mantêm suas posições. Listas e badges dos READMEs devem seguir essa ordem.

Regenere as projeções dos READMEs com `python scripts/generate_readmes.py --write`; confira com `python scripts/generate_readmes.py`. A ordem do catálogo determina badges e lista de guias; o alt text do card deriva dos totais. O SVG é gerado pela LH-03D1B. Somente blocos delimitados são alterados. Caminhos confinados; sem rede ou escrita em outros repositórios.

As projeções numéricas localizadas dos cards são geradas offline pelo catálogo. Use o gerador e confira drift; a baseline V1.3 aprovada permanece idêntica byte a byte. [LH-03D1B](card-generation.pt-BR.md).

A LH-04A registra o SQL Study Guide com o adaptador `sql` revisado e o schema de catálogo 1.1.0; veja o [ADR 0005](adr/0005-sql-study-guide.pt-BR.md).

A LH-06A registra o Terminal & CLI Study Guide com o adaptador `terminal` revisado e o schema de catálogo 1.2.0; veja o [ADR 0008](adr/0008-terminal-cli-study-guide.pt-BR.md).

A sincronização dos consumidores utiliza o lock revisado; consulte [LH-03D2](synchronization.pt-BR.md).

O esquema 1.3.0 acrescenta o HTTP & API Study Guide depois de Terminal. A release v1.0.0 e o lock do consumidor identificam o mesmo commit, com cinco blobs e os campos de lock originais do guia. O consumidor do guia validou essa revisão offline. Como nos quatro guias anteriores, a navegação segue a main protegida; os links da release continuam na v1.0.0. Os itens de referência são registros do catálogo e não são somados às entradas do currículo.

O schema 1.4.0 adiciona o FastAPI Study Guide depois do HTTP & API. A release v1.0.0 e o lock do consumidor identificam o mesmo commit, com oito blobs e os campos de lock originais do guia. O adaptador `fastapi` aplica as regras do adaptador do HTTP & API: exercícios do tipo challenge, um inventário de referência (100 itens em 12 categorias, iguais às páginas de referência) e nenhum campo de comandos ou operações. O consumidor do guia validou essa revisão offline. A navegação segue a main protegida; os links da release continuam na v1.0.0.

Em 21/12/2026, o mantenedor reescreveu o histórico dos cinco primeiros guias para remover metadados pessoais dos commits. Os arquivos não mudaram, mas os IDs dos commits mudaram. Os commits de release e as revisões dos locks desses guias agora citam os commits reescritos, e cada commit de release é o da tag publicada; todos os IDs de árvores e blobs travados continuaram iguais. Os IDs em registros mais antigos, como o ADR 0005 e o ADR 0008, são os de antes dessa data.

Em 23/12/2026 o catálogo passou para a release v2.1.0 do Python e para as releases v1.1.0 de Terminal, HTTP & API e FastAPI. Essas releases acrescentam respostas. Cada lock de consumidor mantém a revisão, a árvore e os blobs anteriores, porque nenhum consumidor ativou o conteúdo novo. O validador não exige mais que a revisão do lock dos guias HTTP & API e FastAPI seja igual ao commit da release; a árvore de conteúdo e o blob do manifesto ainda precisam ser iguais aos do lock.

O schema 1.5.0 adiciona o Software Testing Study Guide depois do FastAPI. A release v1.0.0 e o lock do consumidor identificam o mesmo commit. O lock do hub é uma forma compacta com sete blobs (contrato, manifesto, schema do manifesto e os quatro arquivos de avaliações); o lock completo do guia, que o `scripts/consumer.py` dele gera, cobre todos os arquivos congelados e fica com o consumidor. O validador do guia conferiu essa revisão offline. O adaptador `software-testing` aplica as regras dos outros adaptadores com referência: exercícios do tipo challenge, um inventário de referência (100 itens em 12 categorias, iguais às páginas de referência) e nenhum campo de comandos ou operações. O tipo `reference-category` do manifesto do guia é o tipo `reference` do catálogo.

O schema 1.6.0 adiciona os guias Docker, Backend Capstone e Application Security depois do Software Testing. Em cada um, a release v1.0.0 e o lock do consumidor identificam o mesmo commit, e o lock do hub é a forma compacta com sete blobs. O validador de cada guia conferiu essa revisão offline. Os três adaptadores seguem as regras do `software-testing`: exercícios do tipo challenge, um inventário de referência (100 itens em 12 categorias) e nenhum campo de comandos ou operações. Cada lock também tem a versão do projeto de prática do guia: Stockyard 0.2.0, Stockhouse 1.0.0 e Stockgate 1.0.0. [ADR 0013](adr/0013-docker-capstone-security.pt-BR.md)
