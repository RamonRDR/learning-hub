# LH-03D3-B: Verificación AC-27 de consumidores reales

[English](integration-qa-ac27.md) · [Português](integration-qa-ac27.pt-BR.md) · [Español](integration-qa-ac27.es.md)

## Especificación
Cerrar D3-F002 ejecutando el sincronizador Python existente en los tres consumidores integrados reales y sus padres inmediatos anteriores a la integración. Usar solo pares de SHA completos fijados en el workflow AC-27 separado. No cambiar consumidores, rutas canónicas, versiones, etiquetas, pins, catálogo, motor ni CI offline obligatorio.

## Plan y tareas
1. Cotejar los seis commits completos con cierres D2, relación de padre y alcance de seis rutas.
2. Obtener el registro y dos revisiones fijadas en directorios separados, permiso de lectura y sin credenciales persistentes. Ejecutar solo código del registro.
3. Verificar HEAD exactos y limpios; inventariar archivos regulares por SHA-256 y bit ejecutable, sin metadatos Git. El check real integrado debe pasar; el legado debe informar exactamente seis diferencias sin cambios.
4. Copiar el legado a directorio temporal sin metadatos Git. Ejecutar CLI real con write explícito, exigir seis cambios e igualdad completa al inventario integrado. Repetir check y write sin diferencias ni mutaciones. Revalidar originales y HEADs.
5. Exigir tres jobs de matriz aprobados, Registry quality, Codex en HEAD exacto, auditoría independiente, squash autorizado y CI posterior. Registrar evidencias; QA visual D3-C separado.

## Aceptación
AC27-01 pins exactos y limpios; AC27-02 check actual PASS; AC27-03 check legado de lectura con seis rutas; AC27-04 write solo en copia desechable; AC27-05 igualdad integral; AC27-06 check/write idempotente; AC27-07 originales intactos; AC27-08 tres jobs y gates independientes aprobados. Fallar de forma segura ante diferencias. Adquisición por red aislada, fuera del motor offline y Registry quality obligatorio; ejecución histórica prueba solo snapshots fijados. Actualizar pins en PR revisado, nunca main flotante. Sin versión/despliegue. Rollback mediante PR de revert revisado.

[ADR 0004](adr/0004-pinned-consumer-qa.es.md) · [Sincronización](synchronization.es.md)
