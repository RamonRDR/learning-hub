# ADR 0004: QA isolado dos consumidores fixados

[English](0004-pinned-consumer-qa.md) · [Português](0004-pinned-consumer-qa.pt-BR.md) · [Español](0004-pinned-consumer-qa.es.md)

Decisão: adicionar matriz GitHub Actions separada, somente leitura e com gatilhos restritos para AC-27. Obter apenas snapshots revisados fixados e seus parents anteriores à integração, usar cópia descartável para write, comparar inventário integral e manter engine offline e CI obrigatório intactos. Camada controlada de aquisição de evidências, não sincronização automática ou gate sobre main flutuante. Alternativas rejeitadas: gravar consumidores remotamente, confiar apenas em fixtures, alterar releases/pins ou tornar CI offline obrigatório dependente da rede. Consequências: falha de rede bloqueia evidência AC-27, não checks offline; mudanças de pins exigem revisão independente. Sem credenciais persistidas, execução de código dos consumidores ou deploy. Rollback por PR de revert revisado.

[ADR 0003](0003-consumer-synchronization.pt-BR.md) · [Especificação](../integration-qa-ac27.pt-BR.md)
