# ADR 0003: Sincronização determinística dos consumidores

[English](0003-consumer-synchronization.md) · [Português](0003-consumer-synchronization.pt-BR.md) · [Español](0003-consumer-synchronization.es.md)

Decisão: manter o registry como fonte única dos metadados e SVGs aprovados. Fixar snapshot pelo commit integral e IDs Git blob do catálogo e nove assets; verificar bytes offline antes de planejar. IDs blob comprovam consistência com árvore revisada separadamente, não autenticidade isolada. Atualizar o lock mediante revisão explícita quando a fonte mudar; sem downloads da main flutuante. Cada consumidor usa checkout próprio e adaptador explícito. Links institucionais apontam à main localizada do registry apenas para navegação, enquanto conteúdo e releases permanecem fixados. Preservar seis badges de estudo por consumidor, adicionar três institucionais e alterar somente blocos delimitados reconhecidos. Adaptador do perfil insere link preservando tabela autoral; mudança de inventário ou links de release exige revisão editorial. Alternativas rejeitadas: imagens remotas dinâmicas, CI dependente de rede, commits automáticos entre repositórios e substituição integral de READMEs. Sem novos adaptadores, deploy ou infraestrutura paga. Rollback por PR revisado.

[Specification](../synchronization.pt-BR.md) · [Lock](../../catalog/synchronization-lock.json)
