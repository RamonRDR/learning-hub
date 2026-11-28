# ADR 0003: Sincronización determinista de consumidores

[English](0003-consumer-synchronization.md) · [Português](0003-consumer-synchronization.pt-BR.md) · [Español](0003-consumer-synchronization.es.md)

Decisión: mantener el registro como fuente única de metadatos y SVG aprobados. Fijar snapshot mediante commit completo e IDs Git blob del catálogo y nueve recursos; verificar bytes offline antes de planificar. IDs blob prueban consistencia con árbol revisado por separado, no autenticidad por sí solos. Actualizar el lock con revisión explícita cuando cambie la fuente; sin descargas de main flotante. Cada consumidor usa su checkout y adaptador explícito. Enlaces institucionales apuntan a main localizada del registro solo para navegación, mientras contenido y versiones permanecen fijados. Conservar seis insignias de estudio por consumidor, añadir tres institucionales y cambiar solo bloques delimitados reconocidos. El perfil inserta un enlace conservando la tabla editorial; cambios de inventario o enlaces de versión requieren revisión editorial. Alternativas rechazadas: imágenes remotas dinámicas, CI dependiente de red, commits automáticos entre repositorios y sustitución integral de README. Sin nuevos adaptadores, despliegues ni infraestructura de pago. Reversión mediante PR revisado.

[Specification](../synchronization.es.md) · [Lock](../../catalog/synchronization-lock.json)
