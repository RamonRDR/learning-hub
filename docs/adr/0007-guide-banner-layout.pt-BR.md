# ADR 0007: Banners do Learning Hub no layout dos guias

[English](0007-guide-banner-layout.md) · [Português](0007-guide-banner-layout.pt-BR.md) · [Español](0007-guide-banner-layout.es.md)

**Status: Aceito para a LH-05B; publicação sujeita à aprovação do mantenedor.**

Decisão: os banners localizados e a prévia do repositório usam o layout dos banners dos guias Python, Git e SQL. Cada um mantém o símbolo do hub à esquerda, seguido de um divisor branco, só nos banners. Depois vêm o kicker "RAMON RODRIGUEZ" em ciano, "Learning" em branco e "Hub" no destaque do hub `#59E1FF`, tudo em Inter Bold em contornos, e o slogan localizado em Inter Regular em contornos. A prévia do repositório acrescenta "EN / PT-BR / ES". As posições e escalas são as dos guias, e o método de desenho do texto foi primeiro conferido byte a byte com a arte do SQL e do Git. Três faixas de destaque no canto, com a geometria dos guias, usam `#3E9DB2`, `#00D0C9` e `#59E1FF`. A moldura externa e a linha descritiva da prévia saem, porque os guias não as têm. O mantenedor aprovou a arte.

O símbolo, o badge institucional, os cards, o catálogo, os doze assets travados e o lock de sincronização não mudam. O título acessível do banner em inglês agora descreve a arte como os localizados.

Consequências: nenhum repositório consumidor muda, porque os consumidores não copiam esses assets. A imagem de prévia social nas configurações do repositório é enviada pelo mantenedor. Sem release, tag, deploy ou infraestrutura paga. Rollback por PR de revert revisado.

[ADR 0006](0006-guide-slogan.pt-BR.md) · [Branding](../branding.pt-BR.md)
