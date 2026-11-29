# LH-03D3-B: Validação AC-27 dos consumidores reais

[English](integration-qa-ac27.md) · [Português](integration-qa-ac27.pt-BR.md) · [Español](integration-qa-ac27.es.md)

## Especificação
Encerrar D3-F002 executando o sincronizador Python existente nos três consumidores integrados reais e respectivos parents imediatamente anteriores à integração. Usar somente os pares de SHAs completos fixados no workflow AC-27 separado. Não alterar consumidores, caminhos canônicos, releases, tags, pins, catálogo, engine ou CI offline obrigatório.

## Plano e tarefas
1. Conferir os seis commits completos com os encerramentos D2, relação de parent e escopo de seis caminhos.
2. Fazer checkout do registry e das duas revisões fixadas em diretórios separados, com permissão somente leitura e sem credenciais persistidas. Executar apenas código do registry.
3. Verificar HEADs exatos e limpos; inventariar arquivos regulares por SHA-256 e bit executável, sem metadados Git. O checkout integrado deve passar no check real; o legado deve reportar exatamente seis divergências sem alterações.
4. Copiar o legado para diretório temporário sem metadados Git. Executar CLI real com write explícito, exigir seis mudanças e igualdade integral ao inventário integrado. Repetir check e write sem divergências ou mutações. Revalidar originais e HEADs.
5. Exigir três jobs da matriz aprovados, Registry quality, Codex no HEAD exato, auditoria independente, squash autorizado e CI pós-merge. Registrar evidências; QA visual D3-C separado.

## Aceitação
AC27-01 pins exatos e limpos; AC27-02 check atual PASS; AC27-03 check legado somente leitura com seis caminhos; AC27-04 write apenas em cópia descartável; AC27-05 igualdade integral; AC27-06 check/write idempotente; AC27-07 originais intactos; AC27-08 três jobs e gates independentes aprovados. Falhar de forma segura em divergência. Aquisição pela rede isolada, fora do engine offline e Registry quality obrigatório; execução histórica comprova somente snapshots fixados. Atualizar pins em PR revisado, nunca main flutuante. Sem release/deploy. Rollback por PR de revert revisado.

[ADR 0004](adr/0004-pinned-consumer-qa.pt-BR.md) · [Sincronização](synchronization.pt-BR.md)
