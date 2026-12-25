# Metalook

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Version](https://img.shields.io/badge/version-3.0.1-orange)

**Metalook** consulta **únicamente metadatos públicos** de direcciones IP públicas y números de teléfono internacionales.

> No identifica a ninguna persona.  
> No devuelve nombre, dirección exacta, cuentas ni datos privados.  
> La geolocalización de IP es aproximada (ciudad/región).

## Funciones

- **Consulta de IP pública** (`--ip`): ciudad, región, país, código postal, latitud/longitud, ISP, ASN y hostname. Usa ipinfo.io y, si falla, cae automáticamente al fallback ip-api.com.
- **Mi IP pública** (`--my-ip`): obtiene tu IP pública con ipify; con `--lookup` también consulta sus metadatos.
- **Consulta de teléfono** (`--phone`): país, región, operador, tipo de línea, formatos E.164 / internacional / nacional y zona horaria, con la librería `phonenumbers`. Solo metadatos, nunca identifica a la persona.
- **Modo lote** (`--ips-file`): consulta muchas IPs de una vez desde un archivo de texto, una IP por línea.
- **Exportación de resultados** (`--format` / `-f`): guarda en JSON, CSV y Markdown, combinables con comas, por ejemplo `--format json,csv,md`. Con `--output` / `-o` eliges el nombre base del archivo.
- **Menú interactivo o CLI directo:** sin argumentos abre el menú; con banderas corre directo, ideal para scripts.
- **Salida limpia:** `--no-color` desactiva los colores y `--quiet` / `-q` reduce la salida.
- **Seguro por diseño:** solo acepta IPs públicas, el token de ipinfo va únicamente por variable de entorno (`IPINFO_TOKEN`) y nunca se guardan datos privados.
- **Paquete modular:** código dividido en módulos (`cli`, `ip_lookup`, `phone_lookup`, `export`, `colors`), instalable con `pip install -e .` y comando `metalook`, con tests básicos incluidos.

## Requisitos

- Python 3.9+
- `requests`, `phonenumbers`, `colorama`

## Instalación

```bash
git clone https://github.com/oqidi3/metalook.git
cd metalook
pip install -r requirements.txt
# o:
pip install -e .
```

## Token ipinfo (opcional)

```bash
export IPINFO_TOKEN="tu_token"
metalook --ip 8.8.8.8
```

Sin token usa el límite gratuito y, si falla, el fallback ip-api.com.

## Uso

```bash
metalook                          # menú
metalook --ip 8.8.8.8
metalook --ip 1.1.1.1 --format json,md -o resultado
metalook --ips-file lista.txt --format csv
metalook --phone +34600123456
metalook --my-ip --lookup
metalook --version
```

## Estructura del proyecto

```text
metalook/
├── metalook/
│   ├── cli.py           # Menú interactivo y CLI
│   ├── ip_lookup.py     # Consulta de IP (ipinfo + fallback ip-api)
│   ├── phone_lookup.py  # Metadatos de teléfono (phonenumbers)
│   ├── export.py        # Export JSON / CSV / Markdown
│   └── colors.py        # Colores de terminal
├── tests/               # Tests básicos
├── pyproject.toml
└── requirements.txt
```

## Uso responsable

Consulta solo tu propia IP / número, o datos de terceros **con autorización expresa**. Usar esta herramienta para acosar o exponer a alguien es ilegal en muchos países.

## Licencia

MIT. Véase [LICENSE](LICENSE).

## Créditos

- Versión original: alca bussy  
- 2.0.0 / 3.0.1: oqidi3  
