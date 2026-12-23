# ADR 0011: El pie de las tarjetas nombra FastAPI en dos líneas

[English](0011-card-footer-fastapi.md) · [Português](0011-card-footer-fastapi.pt-BR.md) · [Español](0011-card-footer-fastapi.es.md)

**Status: Aceptado; el mantenedor aprobó el arte.**

Decisión: el pie de las tarjetas localizadas del hub nombra las seis guías publicadas que la tarjeta cuenta. La línea de temas "Python / Git / SQL / Terminal / HTTP & API / FastAPI" está en y=360 y los idiomas "EN / PT-BR / ES" están en y=381, ambas centradas en x=320. Con seis nombres, una línea con el separador de V1.4 pasaría los márgenes de los bloques de números, por eso el separador "|" se elimina. El color, la escala e Inter Medium en contornos siguen como en V1.4. Los contornos de glifos existentes se reutilizan byte a byte; solo F y s son contornos nuevos de Inter Medium. La línea de temas mide 417 px en una tarjeta de 640 px, así que también queda espacio para la próxima guía.

La baseline de las tarjetas pasa a ser V1.5: V1.4 con solo el pie cambiado. La guarda del generador fija los tres blobs V1.5; los espacios numéricos, la escala, las anclas, el límite de ancho, el eslogan y los contornos de los dígitos no cambian.

Este cambio también registra FastAPI Study Guide v1.0.0 como la sexta guía, con el esquema 1.4.0 del catálogo y un lock de sincronización que nombra el commit de contenido de este cambio ([Catálogo](../catalog.es.md), [Sincronización](../synchronization.es.md)).

Consecuencias: los repositorios consumidores no incorporan la tarjeta. Sus insignias y enlaces solo cambian mediante sus propios PR revisados. Sin versión, etiqueta, despliegue ni infraestructura de pago. Reversión mediante un PR de revert revisado.

[ADR 0010](0010-card-footer-http-api.es.md) · [Generación de tarjetas](../card-generation.es.md) · [Branding](../branding.es.md)
