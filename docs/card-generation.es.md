# LH-03D1B: Especificación y aceptación de generación de tarjetas

[English](card-generation.md) · [Português](card-generation.pt-BR.md) · [Español](card-generation.es.md)

Ejecuta `python scripts/generate_cards.py` (check) y `python scripts/generate_cards.py --write` (regeneración explícita). `hub_metrics` suministra título, cifras visibles y alt de README. Plantillas conservan arte aprobado de 640 × 400. Cuatro espacios con escala y anclas originales, avances sin kerning y límite de 250 px. Sin reducción, recorte, nueva insignia ni versión. Planificar los tres idiomas antes de escribir; entrada inválida falla sin escritura, pero fallo de disco no es atómico. Tareas: baseline y procedencia; extraer subconjunto; métricas y generador; probar baseline, dígitos, límites, catálogo inválido, plantillas, rutas, drift, idempotencia y preflight; CI; revisión independiente y autorización. Aceptación: tres salidas baseline idénticas byte a byte, valores modificados deterministas, SVG estático seguro, demás recursos/pins conservados, sin fuentes ni red, paridad pública, Actions/Codex/auditoría. Verificar renderizado del inventario cambiado en revisión antes de aprobar cambios visuales futuros. Reversión mediante PR revisado.

[ADR 0002](adr/0002-deterministic-cards.es.md) · [OFL 1.1](assets/card-templates/OFL-1.1.txt)
