# LH-03D1B: Especificação e aceite da geração de cards

[English](card-generation.md) · [Português](card-generation.pt-BR.md) · [Español](card-generation.es.md)

Execute `python scripts/generate_cards.py` (check) e `python scripts/generate_cards.py --write` (regeneração explícita). `hub_metrics` fornece título, números visíveis e alt dos READMEs. Templates retêm arte aprovada 640 × 400. Quatro slots com escala e âncoras originais, avanços sem kerning e limite de 250 px. Sem redução, corte, novo badge ou release. Planejar os três idiomas antes de escrever; entrada inválida falha sem escrita, mas falha de disco não é atômica. Tarefas: baseline e procedência; extrair subconjunto; métricas e gerador; testar baseline, dígitos, limites, catálogo inválido, templates, caminhos, drift, idempotência e preflight; CI; revisão independente e autorização. Aceite: três saídas baseline idênticas byte a byte, valores alterados determinísticos, SVG estático seguro, demais assets/pins preservados, sem fontes ou rede, paridade pública, Actions/Codex/auditoria. Conferir renderização de inventário alterado em revisão antes de aprovar mudanças visuais futuras. Rollback via PR de revert revisado.

[ADR 0002](adr/0002-deterministic-cards.pt-BR.md) · [OFL 1.1](assets/card-templates/OFL-1.1.txt)
