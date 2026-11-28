# ADR 0002: Generación determinista de tarjetas

[English](0002-deterministic-cards.md) · [Português](0002-deterministic-cards.pt-BR.md) · [Español](0002-deterministic-cards.es.md)

Decisión: generar únicamente cuatro grupos de contornos numéricos y el título accesible desde el catálogo validado. Conservar geometría y etiquetas permanentes V1. Extraer contornos y avances decimales de Inter Bold 4.001 local (2048 unidades/em), revisión interna 9221beed3; los cuatro dígitos V1 y sus posiciones coinciden exactamente con los tres SVG aprobados. SHA-256 de la fuente: 9fc6261e817d0b1b2bf1953d8799bb1c837d11aeebbf83ae352e7b4d6de6425d. El subconjunto contiene datos vectoriales, no fuente binaria, bajo OFL 1.1 con aviso original. Sin fuente o red en ejecución. Reconstruir blobs Git aprobados como garantía geométrica. Rechazar plantillas inválidas y desbordamiento antes de escribir. Fallos de E/S no transaccionales. Alternativas rechazadas: texto del sistema y conversión de fuentes en ejecución. Nuevo diseño o tipografía requiere aprobación.

[Source revision](https://github.com/rsms/inter/commit/9221beed3e5b521ce94050ca542f568755c17c22) · [OFL 1.1](../assets/card-templates/OFL-1.1.txt) · [Specification](../card-generation.es.md)
