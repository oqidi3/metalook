# Historial de cambios (Changelog)

## 2.0.0 — 2026-11-28

- Sin token en el código: el token de ipinfo va solo en la variable
  de entorno `IPINFO_TOKEN`.
- Validación real de IP (con `ipaddress`) y de teléfono (con
  `phonenumbers`, número posible y válido, con `+` obligatorio).
- Errores corregidos: ya no se rompe si ipinfo no devuelve `loc` o
  `company`, ni si el teléfono no lleva `+`. Peticiones con tiempo
  límite (10 s) y errores 401/403, 429 y otros distinguidos.
- Modo directo por comandos: `--ip`, `--phone`, `--my-ip`,
  `--no-color` y `--version`, además del menú interactivo.
- Banner nuevo y colores seguros con `colorama` y `--no-color`.
- Salida limpia y `Ctrl+C` controlado.

## 1.0.0 — versión original (por alca bussy)

- Primera versión (doxmenu): consulta de IP con ipinfo y de
  teléfono con phonenumbers desde un menú interactivo.
