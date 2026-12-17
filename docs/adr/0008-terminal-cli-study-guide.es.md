# ADR 0008: Registro de Terminal & CLI Study Guide

[English](0008-terminal-cli-study-guide.md) · [Português](0008-terminal-cli-study-guide.pt-BR.md) · [Español](0008-terminal-cli-study-guide.es.md)

**Estado: Aceptado para LH-06A; publicación sujeta a la aprobación del mantenedor.**

Decisión: registrar Terminal & CLI Study Guide como la cuarta guía publicada, añadida después de SQL. Su versión es v1.0.0 (ad01054); su lock de consumidor conserva los campos del propio lock de revisión de la guía (lockVersion, guideId, revision, tree, versions y blobs) en ese commit, y el árbol de contenido y el blob del manifiesto del catálogo deben ser iguales a los valores bloqueados. El adaptador revisado `terminal` exige el tipo de ejercicio challenge y el inventario de comandos (120 comandos, 14 categorías, igual a las entradas de referencia); los campos de operaciones siguen siendo exclusivos de SQL. El schema del catálogo pasa a 1.2.0, un cambio aditivo. Los recuentos de Terminal no se suman a las evaluaciones de otras guías como competencia.

Las insignias de estudio de Terminal son copias byte a byte de los assets de Terminal v1.0.0 y pasan la allowlist estática de SVG existente sin cambios. Las tarjetas mantienen la geometría V1 aprobada; solo la línea de temas del pie cambia a "Python / Git / SQL / Terminal" (Inter Medium en contornos, mismo color y centro), y la guarda de la baseline de las tarjetas pasa a estos blobs V1.2 con la aprobación del mantenedor.

El sincronizador añade terminal a la lista revisada de adaptadores y la guía Terminal como destino. Los bloques listan todas las guías en orden de publicación; la etiqueta de temas relacionados nombra primero la guía actual y luego las demás. Las entradas reconocidas son la proyección actual, las proyecciones integradas cuando había menos guías publicadas (desde la publicación de cada consumidor, además de las formas anteriores con dos guías) y, por guía, el bloque escrito en el README de su versión: el bloque de SQL v1.0.0 con tres guías y el bloque de Terminal v1.0.0 con cuatro guías. Las insignias de estudio ausentes de guías recién publicadas se crean; el arte existente divergente sigue fallando de forma segura. El adaptador del perfil no cambia: el mantenedor añade la celda de Terminal como segunda celda de la segunda fila de la cuadrícula antes de la sincronización.

Consecuencias: el lock de sincronización se actualiza en este cambio y se fija en su commit de contenido padre, y luego se vuelve a fijar en el commit de main tras el merge mediante un PR revisado separado. La evidencia AC-27 sigue siendo válida solo para sus snapshots fijos de dos guías y no se vuelve a ejecutar aquí. Los repositorios consumidores cambian solo mediante sus propios PR aprobados. Sin versión, tag, despliegue ni infraestructura de pago. Reversión mediante PR de revert revisado.

[ADR 0005](0005-sql-study-guide.es.md) · [Catálogo](../catalog.es.md) · [Sincronización](../synchronization.es.md)
