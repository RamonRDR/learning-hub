# ADR 0007: Banners del Learning Hub con el diseño de las guías

[English](0007-guide-banner-layout.md) · [Português](0007-guide-banner-layout.pt-BR.md) · [Español](0007-guide-banner-layout.es.md)

**Estado: Aceptado para LH-05B; publicación sujeta a la aprobación del mantenedor.**

Decisión: los banners localizados y la vista previa del repositorio usan el diseño de los banners de las guías de Python, Git y SQL. Cada uno mantiene el símbolo del hub a la izquierda, seguido de un divisor blanco, solo en los banners. Después vienen el kicker "RAMON RODRIGUEZ" en cian, "Learning" en blanco y "Hub" en el acento del hub `#59E1FF`, todo en Inter Bold en contornos, y el eslogan localizado en Inter Regular en contornos. La vista previa del repositorio añade "EN / PT-BR / ES". Las posiciones y escalas son las de las guías, y el método de dibujo del texto se comprobó primero byte a byte con el arte de SQL y Git. Tres franjas de acento en la esquina, con la geometría de las guías, usan `#3E9DB2`, `#00D0C9` y `#59E1FF`. Se eliminan el marco exterior y la línea descriptiva de la vista previa, porque las guías no los tienen. El mantenedor aprobó el arte.

El símbolo, la insignia institucional, las tarjetas, el catálogo, los doce assets bloqueados y el lock de sincronización no cambian. El título accesible del banner en inglés ahora describe el arte como los localizados.

Consecuencias: ningún repositorio consumidor cambia, porque los consumidores no copian estos assets. La imagen de vista previa social en la configuración del repositorio la sube el mantenedor. Sin versión, etiqueta, despliegue ni infraestructura de pago. Reversión mediante un PR de revert revisado.

[ADR 0006](0006-guide-slogan.es.md) · [Branding](../branding.es.md)
