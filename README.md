# Fotos de las recetas de Compás

Página pública que lee la app. Para poner o cambiar una foto, sube **solo la grande** a la raíz: `<id>.webp`, cuadrada, 1024 × 1024.

Lo demás es automático (`.github/workflows/fotos.yml`, 1–3 minutos): se rehace su miniatura (`t/<id>.webp`, 320 px) y `manifest.json`, con una huella por foto. La app compara esas huellas al abrirse con wifi y baja solo lo que ha cambiado.

- No se sube nada a `t/` ni se toca `manifest.json` a mano: se rehacen solos.
- `v` e `ids` del manifiesto son para versiones antiguas de la app. No hay que subir ningún número.
- Comprobar que todo cuadra: `python3 scripts/fotos.py --revisar`.
