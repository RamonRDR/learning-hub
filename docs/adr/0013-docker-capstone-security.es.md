# ADR 0013: Docker, Backend Capstone y Application Security son la octava, la novena y la décima guía

[English](0013-docker-capstone-security.md) · [Português](0013-docker-capstone-security.pt-BR.md) · [Español](0013-docker-capstone-security.es.md)

**Status: Aceptado; el mantenedor aprobó el formato del pie.**

Decisión: el hub registra las releases v1.0.0 de las guías Docker, Backend Capstone y Application Security, en este orden, después de Software Testing. El catálogo usa el esquema 1.6.0 con los adaptadores revisados `docker`, `backend-capstone` y `application-security`, y el lock de sincronización nombra el commit de contenido de este cambio ([Catálogo](../catalog.es.md), [Sincronización](../synchronization.es.md)).

El pie de las tarjetas localizadas del hub tiene un formato nuevo, porque una línea no tiene espacio para un octavo nombre ([ADR 0012](0012-software-testing-study-guide.es.md)). Los diez nombres están en dos líneas centradas, en y=355 e y=381. Antes de cada nombre, un punto de radio 5 tiene el color aprobado de la guía. Los nombres están en Inter Medium en contornos, con 15 px, en Off White, así que ningún nombre depende del color de su punto. "Security" es el nombre corto de Application Security, como en su insignia de estudio. La línea "EN / PT-BR / ES" ya no está: el bloque de idiomas ya muestra el total. La línea más ancha mide 481 px, dentro de los 584 px de los bloques de números, y las dos líneas son iguales en los tres idiomas.

La baseline de las tarjetas pasa a ser V1.7: V1.6 con solo el pie cambiado. La guarda del generador fija los tres blobs V1.7; los espacios numéricos, la escala, las anclas, el límite de ancho, el eslogan y los contornos de los dígitos no cambian.

El sincronizador ahora lee el diseño actual del perfil: un párrafo con las insignias y, después, una tabla con una fila por guía. La cuadrícula anterior, de dos columnas, se rechaza.

Consecuencias: los repositorios consumidores no incorporan la tarjeta. Sus insignias y enlaces solo cambian mediante sus propios PR revisados. Sin release, etiqueta, despliegue ni infraestructura de pago. Reversión mediante un PR de revert revisado.

[Generación de tarjetas](../card-generation.es.md) · [Branding](../branding.es.md)
