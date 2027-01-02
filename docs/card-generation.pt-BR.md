# LH-03D1B: Especificação e aceite da geração de cards

[English](card-generation.md) · [Português](card-generation.pt-BR.md) · [Español](card-generation.es.md)

Execute `python scripts/generate_cards.py` (check) e `python scripts/generate_cards.py --write` (regeneração explícita). `hub_metrics` fornece título, números visíveis e alt dos READMEs. Templates retêm arte aprovada 640 × 400. Quatro slots com escala e âncoras originais, avanços sem kerning e limite de 250 px. Sem redução, corte, novo badge ou release. Planejar os três idiomas antes de escrever; entrada inválida falha sem escrita, mas falha de disco não é atômica. Tarefas: baseline e procedência; extrair subconjunto; métricas e gerador; testar baseline, dígitos, limites, catálogo inválido, templates, caminhos, drift, idempotência e preflight; CI; revisão independente e autorização. Aceite: três saídas baseline idênticas byte a byte, valores alterados determinísticos, SVG estático seguro, demais assets/pins preservados, sem fontes ou rede, paridade pública, Actions/Codex/auditoria. Conferir renderização de inventário alterado em revisão antes de aprovar mudanças visuais futuras. Rollback via PR de revert revisado.

[ADR 0002](adr/0002-deterministic-cards.pt-BR.md) · [OFL 1.1](assets/card-templates/OFL-1.1.txt)

LH-04A: a baseline aprovada dos cards é a V1.1, a V1 com apenas a linha de temas do rodapé alterada para "Python / Git / SQL"; a guarda fixa os três blobs V1.1. Slots numéricos, escala, âncoras e limite de largura não mudam. [ADR 0005](adr/0005-sql-study-guide.pt-BR.md)

LH-06A: a baseline aprovada dos cards é a V1.2, a V1 com apenas a linha de temas do rodapé alterada para "Python / Git / SQL / Terminal"; a guarda fixa os três blobs V1.2. Slots numéricos, escala, âncoras e limite de largura não mudam. [ADR 0008](adr/0008-terminal-cli-study-guide.pt-BR.md)

ADR 0009: a baseline aprovada dos cards é a V1.3, a V1.2 com apenas a linha do slogan alterada para o slogan dos guias "Estude. Entenda. Pratique." (localizado); a guarda fixa os três blobs V1.3. Slots numéricos, escala, âncoras, limite de largura e rodapé não mudam. [ADR 0009](adr/0009-card-guide-slogan.pt-BR.md)

ADR 0010: a baseline aprovada dos cards é a V1.4, a V1.3 com apenas a linha de temas do rodapé alterada para "Python / Git / SQL / Terminal / HTTP & API"; a guarda fixa os três blobs V1.4. Slots numéricos, escala, âncoras, limite de largura e slogan não mudam. [ADR 0010](adr/0010-card-footer-http-api.pt-BR.md)

ADR 0011: a baseline aprovada dos cards é a V1.5, a V1.4 com apenas o rodapé alterado: "Python / Git / SQL / Terminal / HTTP & API / FastAPI" em uma linha e "EN / PT-BR / ES" na seguinte; a guarda fixa os três blobs V1.5. Slots numéricos, escala, âncoras, limite de largura e slogan não mudam. [ADR 0011](adr/0011-card-footer-fastapi.pt-BR.md)

ADR 0012: a baseline aprovada dos cards é a V1.6, a V1.5 com apenas a linha de temas alterada: "Python / Git / SQL / Terminal / HTTP & API / FastAPI / Software Testing". A guarda fixa os três blobs V1.6. Slots numéricos, escala, âncoras, limite de largura, slogan e linha de idiomas não mudam. A linha de temas não tem espaço para um oitavo nome. [ADR 0012](adr/0012-software-testing-study-guide.pt-BR.md)

ADR 0013: a baseline aprovada dos cards é a V1.7, a V1.6 com apenas o rodapé alterado: os nomes dos dez guias em duas linhas, cada um depois de um ponto na cor do guia, e sem a linha de idiomas. A guarda fixa os três blobs V1.7. Slots numéricos, escala, âncoras, limite de largura e slogan não mudam. [ADR 0013](adr/0013-docker-capstone-security.pt-BR.md)
