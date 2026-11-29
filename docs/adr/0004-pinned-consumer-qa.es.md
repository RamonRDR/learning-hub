# ADR 0004: QA aislado de consumidores fijados

[English](0004-pinned-consumer-qa.md) · [Português](0004-pinned-consumer-qa.pt-BR.md) · [Español](0004-pinned-consumer-qa.es.md)

Decisión: añadir matriz GitHub Actions separada, de lectura y con disparadores limitados para AC-27. Obtener solo snapshots revisados fijados y sus padres anteriores a la integración, usar copia desechable para write, comparar inventario integral y mantener motor offline y CI obligatorio intactos. Capa controlada de adquisición de evidencias, no sincronización automática ni gate de main flotante. Alternativas rechazadas: escribir consumidores remotamente, confiar solo en fixtures, cambiar versiones/pins o hacer depender el CI offline obligatorio de red. Consecuencias: fallo de red bloquea evidencia AC-27, no checks offline; cambios de pins requieren revisión independiente. Sin credenciales persistentes, ejecución de código de consumidores ni despliegue. Rollback mediante PR de revert revisado.

[ADR 0003](0003-consumer-synchronization.es.md) · [Especificación](../integration-qa-ac27.es.md)
