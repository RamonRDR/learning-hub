# ADR 0010: El pie de las tarjetas incluye HTTP & API

[English](0010-card-footer-http-api.md) · [Português](0010-card-footer-http-api.pt-BR.md) · [Español](0010-card-footer-http-api.es.md)

**Status: Aceptado; el mantenedor aprobó el arte.**

Decisión: la línea de temas del pie de las tarjetas localizadas del hub pasa a ser "Python / Git / SQL / Terminal / HTTP & API", para nombrar las cinco guías publicadas que la tarjeta cuenta. La parte "| EN / PT-BR / ES", el color, la escala, la línea base, el espaciado del separador e Inter Medium en contornos siguen como en V1.3, y la línea se vuelve a centrar en x=320. Los contornos de glifos existentes se reutilizan byte a byte; solo H, &, A e I son contornos nuevos de Inter Medium. La geometría del pie de V1.3 se reprodujo primero a partir de los mismos avances, con inicio en x=115.419. Una comparación renderizada con las tarjetas V1.3 solo difiere dentro de la línea del pie.

La baseline de las tarjetas pasa a ser V1.4: V1.3 con solo la línea de temas del pie cambiada. La guarda del generador fija los tres blobs V1.4; los espacios numéricos, la escala, las anclas, el límite de ancho, el eslogan y los contornos de los dígitos no cambian. El catálogo, el lock de sincronización y su inventario de assets no cambian, así que no hace falta volver a fijarlo.

Consecuencias: los repositorios consumidores no incorporan la tarjeta y no cambian. Sin versión, etiqueta, despliegue ni infraestructura de pago. Reversión mediante un PR de revert revisado.

[ADR 0009](0009-card-guide-slogan.es.md) · [Generación de tarjetas](../card-generation.es.md) · [Branding](../branding.es.md)
