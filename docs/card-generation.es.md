# LH-03D1B: Especificación y aceptación de generación de tarjetas

[English](card-generation.md) · [Português](card-generation.pt-BR.md) · [Español](card-generation.es.md)

Ejecuta `python scripts/generate_cards.py` (check) y `python scripts/generate_cards.py --write` (regeneración explícita). `hub_metrics` suministra título, cifras visibles y alt de README. Plantillas conservan arte aprobado de 640 × 400. Cuatro espacios con escala y anclas originales, avances sin kerning y límite de 250 px. Sin reducción, recorte, nueva insignia ni versión. Planificar los tres idiomas antes de escribir; entrada inválida falla sin escritura, pero fallo de disco no es atómico. Tareas: baseline y procedencia; extraer subconjunto; métricas y generador; probar baseline, dígitos, límites, catálogo inválido, plantillas, rutas, drift, idempotencia y preflight; CI; revisión independiente y autorización. Aceptación: tres salidas baseline idénticas byte a byte, valores modificados deterministas, SVG estático seguro, demás recursos/pins conservados, sin fuentes ni red, paridad pública, Actions/Codex/auditoría. Verificar renderizado del inventario cambiado en revisión antes de aprobar cambios visuales futuros. Reversión mediante PR revisado.

[ADR 0002](adr/0002-deterministic-cards.es.md) · [OFL 1.1](assets/card-templates/OFL-1.1.txt)

LH-04A: la baseline aprobada de las tarjetas es V1.1, V1 con solo la línea de temas del pie cambiada a "Python / Git / SQL"; la guarda fija los tres blobs V1.1. Los espacios numéricos, la escala, las anclas y el límite de ancho no cambian. [ADR 0005](adr/0005-sql-study-guide.es.md)

LH-06A: la baseline aprobada de las tarjetas es V1.2, V1 con solo la línea de temas del pie cambiada a "Python / Git / SQL / Terminal"; la guarda fija los tres blobs V1.2. Los espacios numéricos, la escala, las anclas y el límite de ancho no cambian. [ADR 0008](adr/0008-terminal-cli-study-guide.es.md)

ADR 0009: la baseline aprobada de las tarjetas es V1.3, V1.2 con solo la línea del eslogan cambiada al eslogan de las guías "Estudia. Comprende. Practica." (localizado); la guarda fija los tres blobs V1.3. Los espacios numéricos, la escala, las anclas, el límite de ancho y el pie no cambian. [ADR 0009](adr/0009-card-guide-slogan.es.md)

ADR 0010: la baseline aprobada de las tarjetas es V1.4, V1.3 con solo la línea de temas del pie cambiada a "Python / Git / SQL / Terminal / HTTP & API"; la guarda fija los tres blobs V1.4. Los espacios numéricos, la escala, las anclas, el límite de ancho y el eslogan no cambian. [ADR 0010](adr/0010-card-footer-http-api.es.md)

ADR 0011: la baseline aprobada de las tarjetas es V1.5, V1.4 con solo el pie cambiado: "Python / Git / SQL / Terminal / HTTP & API / FastAPI" en una línea y "EN / PT-BR / ES" en la siguiente; la guarda fija los tres blobs V1.5. Los espacios numéricos, la escala, las anclas, el límite de ancho y el eslogan no cambian. [ADR 0011](adr/0011-card-footer-fastapi.es.md)

ADR 0012: la baseline aprobada de las tarjetas es V1.6, V1.5 con solo la línea de temas cambiada: "Python / Git / SQL / Terminal / HTTP & API / FastAPI / Software Testing". La guarda fija los tres blobs V1.6. Los espacios numéricos, la escala, las anclas, el límite de ancho, el eslogan y la línea de idiomas no cambian. La línea de temas no tiene espacio para un octavo nombre. [ADR 0012](adr/0012-software-testing-study-guide.es.md)

ADR 0013: la baseline aprobada de las tarjetas es V1.7, V1.6 con solo el pie cambiado: los nombres de las diez guías en dos líneas, cada uno después de un punto en el color de la guía, y sin la línea de idiomas. La guarda fija los tres blobs V1.7. Los espacios numéricos, la escala, las anclas, el límite de ancho y el eslogan no cambian. [ADR 0013](adr/0013-docker-capstone-security.es.md)
