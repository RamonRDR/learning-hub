# ADR 0012: Software Testing Study Guide es la séptima guía

[English](0012-software-testing-study-guide.md) · [Português](0012-software-testing-study-guide.pt-BR.md) · [Español](0012-software-testing-study-guide.es.md)

**Status: Aceptado; el mantenedor aprobó el arte.**

Decisión: el hub registra Software Testing Study Guide v1.0.0 como la séptima guía publicada, después de FastAPI. El catálogo usa el esquema 1.5.0 con un adaptador `software-testing` revisado, y el lock de sincronización nombra el commit de contenido de este cambio ([Catálogo](../catalog.es.md), [Sincronización](../synchronization.es.md)).

El pie de las tarjetas localizadas del hub nombra las siete guías que la tarjeta cuenta. La línea de temas en y=360 ahora es "Python / Git / SQL / Terminal / HTTP & API / FastAPI / Software Testing", centrada en x=320; los idiomas siguen en y=381. El color, la escala e Inter Medium en contornos siguen como en V1.5. Los contornos de glifos existentes se reutilizan byte a byte; solo f y w son contornos nuevos de Inter Medium. La línea de temas mide 572 px en una tarjeta de 640 px, dentro de los 584 px de los bloques de números. No queda espacio para otro nombre, así que la próxima guía necesita un nuevo formato de pie y su propia decisión.

La baseline de las tarjetas pasa a ser V1.6: V1.5 con solo la línea de temas cambiada. La guarda del generador fija los tres blobs V1.6; los espacios numéricos, la escala, las anclas, el límite de ancho, el eslogan y los contornos de los dígitos no cambian.

Consecuencias: los repositorios consumidores no incorporan la tarjeta. Sus insignias y enlaces solo cambian mediante sus propios PR revisados. Sin release, etiqueta, despliegue ni infraestructura de pago. Reversión mediante un PR de revert revisado.

[ADR 0011](0011-card-footer-fastapi.es.md) · [Generación de tarjetas](../card-generation.es.md) · [Branding](../branding.es.md)
