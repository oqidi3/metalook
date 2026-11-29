# Metalook

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Termux](https://img.shields.io/badge/Termux-compatible-brightgreen)
![Kali](https://img.shields.io/badge/Kali-compatible-blue)

Metalook es una herramienta educativa y de auditoría de seguridad que consulta **únicamente metadatos públicos** de direcciones IP públicas y números de teléfono internacionales. Su propósito es ayudar a entender la huella digital que un dispositivo o un número pueden exponer en la red.

> **No identifica a ninguna persona.** No devuelve nombre, dirección exacta, cuentas ni datos privados. La geolocalización de IP es aproximada (ciudad/región) y los datos del teléfono son país, región, operador, tipo de línea y zona horaria.

## Metas

- Que cualquiera pueda entender qué metadatos públicos expone
  una IP o un número de teléfono, sin saber de redes.
- Respuestas claras y rápidas, desde el menú o por comandos.
- Ser seguro por defecto: sin tokens en el código y sin guardar
  datos personales.

## No es para esto

- No identifica personas ni devuelve datos privados.
- No es una herramienta para acosar, espiar o exponer a alguien.
- No sustituye a una auditoría profesional de seguridad.

## Funcionalidades

- **Información de una IP pública:** ciudad/región aproximada, país, código postal, latitud/longitud, ISP, ASN, hostname y operador móvil, usando ipinfo.io.
- **Ver mi IP pública:** muestra tu IP pública actual usando ipify.org.
- **Metadatos de un número de teléfono:** valida el número y muestra país, región, operador, tipo de línea (móvil, fijo, VoIP…), formatos E.164 / internacional / nacional y zona horaria.

## Mejoras de la versión 2.0.0

- **Sin token en el código:** el token de ipinfo, si lo usas, va solo en la variable de entorno `IPINFO_TOKEN`. El original llevaba uno escrito en el código; eso ya no existe.
- **Validación real:** la IP se valida con `ipaddress` (se rechazan IPs privadas, de bucle local o reservadas) y el teléfono con `phonenumbers` (número posible y válido, con `+` y código de país obligatorios).
- **Errores corregidos:** ya no se rompe si ipinfo no devuelve `loc` o `company`, ni si el teléfono no lleva `+`. Las peticiones tienen tiempo límite (10 s) y distinguen 401/403, 429 y otros errores.
- **Modo directo por comandos:** además del menú, se puede usar sin interactuar, ideal para scripts.
- **Banner nuevo y colores seguros:** banner de Metalook, `colorama` con `autoreset`, y `--no-color` para terminales sin color.
- **Salida limpia y `Ctrl+C` controlado:** salir con `0` o con `Ctrl+C` ya no deja rastros de error.

## Requisitos

- Python 3.9 o superior
- Paquetes: `requests`, `phonenumbers`, `colorama`

## Instalación

### Termux (Android)

```bash
pkg update && pkg install python -y
git clone https://github.com/oqidi3/metalook.git
cd metalook
pip install -r requirements.txt
python3 metalook.py
```

### Kali Linux / Debian / Ubuntu

```bash
sudo apt update && sudo apt install python3 python3-pip -y
git clone https://github.com/oqidi3/metalook.git
cd metalook
pip install -r requirements.txt --break-system-packages
python3 metalook.py
```

### Cualquier Linux / macOS / Windows

```bash
git clone https://github.com/oqidi3/metalook.git
cd metalook
pip install -r requirements.txt
python3 metalook.py
```

## Token de ipinfo (opcional)

Sin token funciona con el límite gratuito sin autenticar. Con token tienes más peticiones:

```bash
export IPINFO_TOKEN="tu_token_aqui"
python3 metalook.py --ip 8.8.8.8
```

Nunca escribas el token en el código ni lo subas a GitHub. El archivo `.env` está ignorado por `.gitignore` por si lo guardas ahí.

## Uso

### Menú interactivo

```bash
python3 metalook.py
```

```
Opciones:
  1 — Buscar información de una IP pública
  2 — Ver mi IP pública
  3 — Metadatos de un número de teléfono
  0 — Salir
```

### Uso directo

```bash
python3 metalook.py --ip 8.8.8.8
python3 metalook.py --phone +34600123456
python3 metalook.py --my-ip
python3 metalook.py --no-color --ip 8.8.8.8
python3 metalook.py --help
python3 metalook.py --version
```

## Ejemplos de salida

Consulta de un teléfono:

```
$ python3 metalook.py --phone +525512345678

Información del número:
  Formato E.164:        +525512345678
  Formato internacional: +52 55 1234 5678
  Formato nacional:      55 1234 5678
  País:                  México (MX)
  Región / ciudad:       Ciudad de México, CDMX
  Operador:              No disponible
  Tipo de línea:         Fijo o móvil
  Código de país:        +52
  Número nacional:       5512345678
  Zona horaria:          America/Mexico_City
```

Consulta de una IP:

```
$ python3 metalook.py --ip 8.8.8.8

Geolocalización aproximada de la IP:
  Ciudad:        Mountain View
  Región:        California
  País:          US
  Código postal: 94043
  Latitud:       37.4056
  Longitud:      -122.0775

Red / ASN:
  ISP u operador: AS15169 Google LLC
  ASN:            No disponible
  Hostname:       dns.google
```

Los valores dependen de la IP o del número consultado; estos son
ejemplos con datos públicos.

## Uso responsable

Consulta únicamente tu propia IP / tu propio número, o datos de terceros con su autorización expresa. Usar esta herramienta para acosar, intimidar o exponer a alguien es ilegal en muchos países.

## Créditos

- Versión original: alca bussy
- Versión mejorada 2.0.0: oqidi3

## Contribuir

¿Quieres ayudar? Lee [CONTRIBUTING.md](CONTRIBUTING.md) y el
[código de conducta](CODE_OF_CONDUCT.md).

## Licencia

MIT. Véase `LICENSE`.
