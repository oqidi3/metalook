# Changelog

## 3.0.1 — 2026-12-24

- README actualizado con todas las funciones de la herramienta y la estructura del proyecto.
- Versión publicada en GitHub.

## 3.0.0 — 2026-12-24

Reescritura completa desde cero.

### Añadido
- Paquete modular (`metalook/`)
- Fallback ip-api.com si ipinfo falla
- Export JSON / CSV / Markdown
- Modo lote `--ips-file`
- `--my-ip --lookup` para metadatos de tu propia IP
- Tests básicos
- `pyproject.toml` y entry point `metalook`

### Mantenido
- Licencia MIT
- Solo IPs públicas
- Solo metadatos de teléfono (sin identificación de persona)
- Token ipinfo solo por variable de entorno
- Menú interactivo + CLI

## 2.0.0

Versión anterior del repositorio.
