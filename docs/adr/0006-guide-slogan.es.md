# ADR 0006: Eslogan del Learning Hub alineado con las guías

[English](0006-guide-slogan.md) · [Português](0006-guide-slogan.pt-BR.md) · [Español](0006-guide-slogan.es.md)

**Estado: Aceptado para LH-05A; publicación sujeta a la aprobación del mantenedor.**

Decisión: el Learning Hub usa el eslogan que sus guías ya publican: "Study. Understand. Practice." (inglés), "Estude. Entenda. Pratique." (portugués) y "Estudia. Comprende. Practica." (español). Sustituye a "Explore. Learn. Build.", "Explore. Aprenda. Construa." y "Explora. Aprende. Construye.". Los banners localizados y la vista previa del repositorio cambian solo en la línea del eslogan: Inter Medium en contornos, con el mismo color, escala y origen. Los contornos anteriores se reprodujeron primero byte a byte a partir de la misma fuente. El mantenedor aprobó el arte.

La insignia institucional "Explora Learning Hub" es una invitación a visitar el hub, no el eslogan, así que no cambia. El catálogo, las tarjetas y los doce assets bloqueados no cambian, y tampoco el inventario de assets del lock de sincronización.

El sincronizador proyecta el nuevo eslogan. Un bloque o encabezado de perfil que todavía lleve el eslogan anterior se acepta solo como entrada para reescribir, junto con todas las entradas que ya reconocía. Cualquier otro eslogan sigue fallando de forma cerrada.

Consecuencias: el lock se vuelve a fijar en el commit fusionado de main mediante un PR revisado aparte. Los repositorios consumidores cambian solo mediante sus propios PR aprobados (Python, Git, perfil y SQL). La imagen de vista previa social en la configuración del repositorio la sube el mantenedor. Sin versión, etiqueta, despliegue ni infraestructura de pago. Reversión mediante un PR de revert revisado.

[ADR 0005](0005-sql-study-guide.es.md) · [Branding](../branding.es.md) · [Sincronización](../synchronization.es.md)
