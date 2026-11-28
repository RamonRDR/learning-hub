# ADR 0002: Geração determinística de cards

[English](0002-deterministic-cards.md) · [Português](0002-deterministic-cards.pt-BR.md) · [Español](0002-deterministic-cards.es.md)

Decisão: gerar apenas quatro grupos de contornos numéricos e o título acessível a partir do catálogo validado. Preservar geometria e rótulos permanentes V1. Extrair contornos e avanços decimais da Inter Bold 4.001 local (2048 unidades/em), revisão interna 9221beed3; os quatro algarismos usados na V1 e suas posições coincidem exatamente com os três SVGs aprovados. SHA-256 da fonte: 9fc6261e817d0b1b2bf1953d8799bb1c837d11aeebbf83ae352e7b4d6de6425d. O subconjunto contém dados vetoriais, não fonte binária, distribuídos sob OFL 1.1 com aviso original. Sem fonte ou rede em execução. Reconstruir blobs Git aprovados como guarda geométrica. Rejeitar templates inválidos e overflow antes da escrita. Falhas de I/O não são transacionais. Alternativas rejeitadas: texto do sistema e conversão de fonte em execução. Novo layout ou tipografia exige aceite.

[Source revision](https://github.com/rsms/inter/commit/9221beed3e5b521ce94050ca542f568755c17c22) · [OFL 1.1](../assets/card-templates/OFL-1.1.txt) · [Specification](../card-generation.pt-BR.md)
