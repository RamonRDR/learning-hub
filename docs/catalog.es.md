# Contrato del catálogo de tecnologías

[English](catalog.md) · [Português](catalog.pt-BR.md) · [Español](catalog.es.md)

El catálogo JSON es el metadato canónico del registro, no un banco de lecciones ni un lock activo de despliegue. Solo enumera guías publicadas. Son obligatorios los IDs estables y las tres descripciones. Añadir una guía requiere adaptador revisado, evidencia de fuentes y ampliación del esquema/validador cuando sea necesario.

Main protegida sirve para navegación localizada actual; la etiqueta de versión y su commit resuelto identifican la presentación; consumer_lock.revision identifica el contenido inmutable. Resuelve las rutas de documentación y validador de referencia en el commit de la versión. Confía en las herramientas de forma independiente y aplica el validador de origen de cada guía antes de activar un lock de consumo.

Los inventarios se verificaron en los manifests fijados, índices/registros de evaluaciones y categorías de comandos Git. Las entradas incluyen lesson, project, reference y assessment cuando corresponda. Los desafíos Git no son ejercicios Python. Conserva los nombres y versiones exactos de los locks de origen; no sumes evaluaciones heterogéneas como competencia. Sin duplicación, runtime, importación ni despliegue.

Ejecuta `python scripts/catalog.py` y `python -m unittest discover -s tests -v`. La validación offline comprueba JSON estricto, palabras clave estructurales restringidas del esquema en uso, semántica de metadatos y proyección exacta de los README. No demuestra publicación remota, existencia de fuentes, validez integral del contenido, seguridad completa ni calidad de traducción.

[JSON](../catalog/technologies.json) · [Schema](../schemas/technology-catalog.schema.json)

El orden de presentación sigue el array del catálogo, según la publicación inicial, no el orden alfabético de los IDs. Python precede a Git, después va SQL y luego Terminal. Añade cada nueva guía publicada al final; las nuevas versiones de guías existentes mantienen sus posiciones. Las listas e insignias de los README deben seguir ese orden.

Regenera las proyecciones de README con `python scripts/generate_readmes.py --write`; comprueba con `python scripts/generate_readmes.py`. El orden del catálogo determina insignias y lista; el texto alternativo deriva de los totales. El SVG se genera mediante LH-03D1B. Solo se modifican bloques delimitados. Rutas confinadas; sin red ni escritura en otros repositorios.

Las proyecciones numéricas localizadas de las tarjetas se generan offline desde el catálogo. Usa el generador y comprueba drift; la baseline V1.3 aprobada permanece idéntica byte a byte. [LH-03D1B](card-generation.es.md).

LH-04A registra SQL Study Guide con el adaptador `sql` revisado y el esquema de catálogo 1.1.0; véase el [ADR 0005](adr/0005-sql-study-guide.es.md).

LH-06A registra Terminal & CLI Study Guide con el adaptador `terminal` revisado y el esquema de catálogo 1.2.0; véase el [ADR 0008](adr/0008-terminal-cli-study-guide.es.md).

La sincronización de consumidores utiliza el lock revisado; consulta [LH-03D2](synchronization.es.md).

El esquema 1.3.0 añade HTTP & API Study Guide después de Terminal. La release v1.0.0 y el lock del consumidor identifican el mismo commit, con cinco blobs y los campos de lock originales de la guía. El consumidor de la guía validó esa revisión offline. Como en las cuatro guías anteriores, la navegación sigue la main protegida; los enlaces de la release siguen en v1.0.0. Los elementos de referencia son registros del catálogo y no se suman a las entradas del currículo.

El esquema 1.4.0 añade FastAPI Study Guide después de HTTP & API. La release v1.0.0 y el lock del consumidor identifican el mismo commit, con ocho blobs y los campos de lock originales de la guía. El adaptador `fastapi` aplica las reglas del adaptador de HTTP & API: ejercicios de tipo challenge, un inventario de referencia (100 elementos en 12 categorías, iguales a las páginas de referencia) y ningún campo de comandos u operaciones. El consumidor de la guía validó esa revisión offline. La navegación sigue la main protegida; los enlaces de la release siguen en v1.0.0.

El 21/12/2026, el mantenedor reescribió el historial de las primeras cinco guías para eliminar metadatos personales de los commits. Los archivos no cambiaron, pero los ID de los commits sí. Los commits de release y las revisiones de los locks de estas guías ahora nombran los commits reescritos, y cada commit de release es el de su etiqueta publicada; todos los ID de árboles y blobs bloqueados siguen iguales. Los ID en registros más antiguos, como ADR 0005 y ADR 0008, son los de antes de esa fecha.

El 23/12/2026 el catálogo pasó a la release v2.1.0 de Python y a las releases v1.1.0 de Terminal, HTTP & API y FastAPI. Estas releases añaden respuestas. Cada lock de consumidor mantiene su revisión, árbol y blobs anteriores, porque ningún consumidor activó el contenido nuevo. El validador ya no exige que la revisión del lock de las guías HTTP & API y FastAPI sea igual al commit de la release; el árbol de contenido y el blob del manifiesto aún deben coincidir con los del lock.

El esquema 1.5.0 añade Software Testing Study Guide después de FastAPI. La release v1.0.0 y el lock del consumidor identifican el mismo commit. El lock del hub es una forma compacta con siete blobs (contrato, manifiesto, esquema del manifiesto y los cuatro archivos de evaluaciones); el lock completo de la guía, que genera su `scripts/consumer.py`, cubre todos los archivos congelados y queda con el consumidor. El validador de la guía comprobó esa revisión offline. El adaptador `software-testing` aplica las reglas de los otros adaptadores con referencia: ejercicios de tipo challenge, un inventario de referencia (100 elementos en 12 categorías, iguales a las páginas de referencia) y ningún campo de comandos u operaciones. El tipo `reference-category` del manifiesto de la guía es el tipo `reference` del catálogo.

El esquema 1.6.0 añade las guías Docker, Backend Capstone y Application Security después de Software Testing. En cada una, la release v1.0.0 y el lock del consumidor identifican el mismo commit, y el lock del hub es la forma compacta con siete blobs. El validador de cada guía comprobó esa revisión offline. Los tres adaptadores siguen las reglas de `software-testing`: ejercicios de tipo challenge, un inventario de referencia (100 elementos en 12 categorías) y ningún campo de comandos u operaciones. Cada lock también tiene la versión del proyecto de práctica de la guía: Stockyard 0.2.0, Stockhouse 1.0.0 y Stockgate 1.0.0. [ADR 0013](adr/0013-docker-capstone-security.es.md)
