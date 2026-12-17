# ADR 0009: Eslogan de las tarjetas alineado con las guías

[English](0009-card-guide-slogan.md) · [Português](0009-card-guide-slogan.pt-BR.md) · [Español](0009-card-guide-slogan.es.md)

**Estado: Aceptado; el mantenedor aprobó el arte.**

Decisión: las tarjetas localizadas del hub llevan el eslogan de las guías del [ADR 0006](0006-guide-slogan.es.md): "Study. Understand. Practice." (inglés), "Estude. Entenda. Pratique." (portugués) y "Estudia. Comprende. Practica." (español). Sustituye a "Explore. Learn. Build.", "Explore. Aprenda. Construa." y "Explora. Aprende. Construye." en las tarjetas, que el ADR 0006 había dejado sin cambios. Solo cambia la línea del eslogan: Inter Medium en contornos, con el mismo color, escala y origen. Los contornos anteriores se reprodujeron primero byte a byte a partir de la misma fuente. Una comparación renderizada con las tarjetas V1.2 solo difiere dentro de la línea del eslogan.

La baseline de las tarjetas pasa a ser V1.3: V1.2 con solo la línea del eslogan cambiada. La guarda del generador fija los tres blobs V1.3; los espacios numéricos, la escala, las anclas, el límite de ancho, el pie y los contornos de los dígitos no cambian. El catálogo, el lock de sincronización y su inventario de assets no cambian, así que no hace falta volver a fijarlo.

Consecuencias: los repositorios consumidores no incorporan la tarjeta y no cambian. Sin versión, etiqueta, despliegue ni infraestructura de pago. Reversión mediante un PR de revert revisado.

[ADR 0006](0006-guide-slogan.es.md) · [Generación de tarjetas](../card-generation.es.md) · [Branding](../branding.es.md)
