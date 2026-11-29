#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright (c) 2026 oqidi3
# Licensed under the MIT License. See LICENSE.
"""
Metalook 2.0.0 — Consulta de metadatos públicos de IP y teléfono.

Qué hace:
    1. Información pública de una IP (ciudad/región aproximada, ISP,
       ASN, hostname) usando ipinfo.io.
    2. Tu propia IP pública usando api64.ipify.org.
    3. Metadatos públicos de un número de teléfono internacional
       (país, región, operador, tipo de línea, zona horaria) usando
       la librería phonenumbers. No identifica a la persona titular.

Uso interactivo (Termux / Kali / Linux):
    python3 metalook.py

Uso directo:
    python3 metalook.py --ip 8.8.8.8
    python3 metalook.py --phone +34600123456
    python3 metalook.py --my-ip
    python3 metalook.py --no-color --ip 8.8.8.8

Token de ipinfo (opcional, recomendado):
    export IPINFO_TOKEN="tu_token_aqui"
    Sin token funciona con el límite gratuito sin autenticar.
    Nunca escribas un token en el código ni lo subas a GitHub.

Nota ética y legal:
    Consulta únicamente tu propia IP / tu propio número, o datos
    de terceros con su autorización expresa. Los datos que devuelve
    esta herramienta son metadatos públicos y aproximados; no
    identifican a una persona ni revelan su dirección exacta.
    Usarla para acosar, intimidar o exponer a alguien es ilegal
    en muchos países.

Versión original: alca bussy.
Versión mejorada 2.0.0 por oqidi3.
Licencia: MIT. Véase LICENSE.
"""

from __future__ import annotations

import argparse
import ipaddress
import os
import sys

__version__ = "2.0.0"
TOOL_NAME = "METALOOK"

# Tiempo límite (segundos) de las peticiones HTTP a ipinfo.io e ipify.org.
REQUEST_TIMEOUT = 10

# ---------------------------------------------------------------------------
# Dependencias opcionales
# ---------------------------------------------------------------------------

try:
    import requests
except ImportError:  # pragma: no cover
    requests = None  # type: ignore[assignment]

try:
    import phonenumbers
    from phonenumbers import carrier, geocoder, timezone as phone_timezone
    from phonenumbers.phonenumberutil import NumberParseException
except ImportError:  # pragma: no cover
    phonenumbers = None  # type: ignore[assignment]

try:
    from colorama import Fore, Style, init as colorama_init
except ImportError:  # pragma: no cover
    Fore = Style = None  # type: ignore[assignment]
    colorama_init = None  # type: ignore[assignment]


class Colors:
    """Colores ANSI con apagado seguro si no hay colorama o --no-color."""

    enabled = True

    @classmethod
    def init(cls, enabled: bool) -> None:
        cls.enabled = bool(enabled) and Fore is not None
        if cls.enabled and colorama_init is not None:
            try:
                colorama_init(autoreset=True)
            except Exception:
                cls.enabled = False

    @classmethod
    def paint(cls, text: str, color: str) -> str:
        if not cls.enabled or Fore is None or Style is None:
            return text
        return f"{color}{text}{Style.RESET_ALL}"

    @classmethod
    def green(cls, text: str) -> str:
        return cls.paint(text, Fore.GREEN)

    @classmethod
    def blue(cls, text: str) -> str:
        return cls.paint(text, Fore.BLUE)

    @classmethod
    def yellow(cls, text: str) -> str:
        return cls.paint(text, Fore.YELLOW)

    @classmethod
    def red(cls, text: str) -> str:
        return cls.paint(text, Fore.RED)

    @classmethod
    def magenta(cls, text: str) -> str:
        return cls.paint(text, Fore.MAGENTA)

    @classmethod
    def cyan(cls, text: str) -> str:
        return cls.paint(text, Fore.CYAN)


def require_requests() -> bool:
    if requests is None:
        print(Colors.red("Falta la librería 'requests'. Instálala con:"))
        print("    pip install -r requirements.txt")
        return False
    return True


def require_phonenumbers() -> bool:
    if phonenumbers is None:
        print(Colors.red("Falta la librería 'phonenumbers'. Instálala con:"))
        print("    pip install -r requirements.txt")
        return False
    return True


def clear_screen() -> None:
    """Limpia la pantalla solo si hay terminal; nunca rompe el script."""
    if not sys.stdout.isatty():
        return
    try:
        os.system("cls" if os.name == "nt" else "clear")
    except Exception:
        pass


def show_banner() -> None:
    banner = r"""
    __  __ _____ _____  _    _      ___   ___  _  __
   |  \/  | ____|_   _|/ \  | |    / _ \ / _ \| |/ /
   | |\/| |  _|   | | / _ \ | |   | | | | | | | ' /
   | |  | | |___  | |/ ___ \| |___| |_| | |_| | . \
   |_|  |_|_____| |_/_/   \_\_____|\___/ \___/|_|\_\
    """
    print(Colors.green(banner))
    print(Colors.cyan(f"  {TOOL_NAME} v{__version__}  ·  IP pública y metadatos de teléfono"))
    print(Colors.yellow("  Solo metadatos públicos. Úsalo con tu propia IP/número o con permiso."))
    print()


def value(data: dict, key: str) -> str:
    """Devuelve un campo como texto, o 'No disponible' si falta."""
    raw = data.get(key)
    if raw is None or raw == "":
        return "No disponible"
    if isinstance(raw, dict):
        return str(raw.get("name") or raw.get("asn") or raw)
    return str(raw)


def section(title: str) -> None:
    print()
    print(Colors.blue(title))


# ---------------------------------------------------------------------------
# 1. Información de una IP pública
# ---------------------------------------------------------------------------

def validate_public_ip(text: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address | None:
    text = (text or "").strip()
    try:
        ip = ipaddress.ip_address(text)
    except ValueError:
        print(Colors.red(f"'{text}' no es una dirección IP válida."))
        return None
    if ip.is_private or ip.is_loopback or ip.is_reserved or ip.is_multicast or ip.is_unspecified:
        print(Colors.red(f"{ip} no es una IP pública. ipinfo solo responde IPs públicas."))
        return None
    return ip


def search_ip_information(ip_text: str | None = None) -> int:
    clear_screen()
    show_banner()
    print(Colors.blue("Opción 1 — Información de una IP pública"))
    if not require_requests():
        return 1

    if ip_text is None:
        ip_text = input("\nIP pública a consultar (ejemplo: 8.8.8.8): ").strip()
    ip = validate_public_ip(ip_text)
    if ip is None:
        return 1

    # El token NUNCA va en el código: solo desde la variable de entorno.
    token = os.environ.get("IPINFO_TOKEN", "").strip()
    params = {"token": token} if token else {}
    if not token:
        print(Colors.yellow("Sin IPINFO_TOKEN: se consulta sin autenticar (límite gratuito)."))

    try:
        response = requests.get(
            f"https://ipinfo.io/{ip}/json",
            params=params,
            timeout=REQUEST_TIMEOUT,
            headers={"User-Agent": f"{TOOL_NAME}/{__version__}"},
        )
    except requests.RequestException as exc:
        print(Colors.red(f"Error de red al consultar ipinfo.io: {exc}"))
        return 1

    if response.status_code == 401 or response.status_code == 403:
        print(Colors.red("ipinfo rechazó la petición (401/403). Revisa tu IPINFO_TOKEN."))
        return 1
    if response.status_code == 429:
        print(Colors.red("Límite de peticiones de ipinfo alcanzado (429). Espera un poco."))
        return 1
    if response.status_code != 200:
        print(Colors.red(f"ipinfo devolvió el código {response.status_code} para {ip}."))
        return 1

    try:
        data = response.json()
    except ValueError:
        print(Colors.red("ipinfo devolvió una respuesta que no es JSON."))
        return 1

    if data.get("bogon"):
        print(Colors.red(f"{ip} es una IP reservada (bogon). No hay datos públicos."))
        return 1

    lat = lon = "No disponible"
    loc = data.get("loc") or ""
    if isinstance(loc, str) and "," in loc:
        lat, lon = (part.strip() or "No disponible" for part in loc.split(",", 1))

    section("Geolocalización aproximada de la IP:")
    print(f"  Ciudad:        {value(data, 'city')}")
    print(f"  Región:        {value(data, 'region')}")
    print(f"  País:          {value(data, 'country')}")
    print(f"  Código postal: {value(data, 'postal')}")
    print(f"  Latitud:       {lat}")
    print(f"  Longitud:      {lon}")

    section("Red / ASN:")
    print(f"  ISP u operador: {value(data, 'org')}")
    print(f"  ASN:            {value(data, 'asn')}")
    print(f"  Hostname:       {value(data, 'hostname')}")

    section("Empresa:")
    print(f"  Nombre: {value(data, 'company')}")

    section("Operador móvil (si aplica):")
    print(f"  Operador: {value(data, 'carrier')}")
    print(f"  MNC:      {value(data, 'mnc')}")
    print(f"  MCC:      {value(data, 'mcc')}")
    return 0


# ---------------------------------------------------------------------------
# 2. Mi IP pública
# ---------------------------------------------------------------------------

def view_my_ip() -> int:
    clear_screen()
    show_banner()
    print(Colors.blue("Opción 2 — Ver mi IP pública"))
    if not require_requests():
        return 1

    try:
        response = requests.get(
            "https://api64.ipify.org?format=json",
            timeout=REQUEST_TIMEOUT,
            headers={"User-Agent": f"{TOOL_NAME}/{__version__}"},
        )
    except requests.RequestException as exc:
        print(Colors.red(f"Error de red al consultar ipify.org: {exc}"))
        return 1

    if response.status_code != 200:
        print(Colors.red(f"ipify devolvió el código {response.status_code}."))
        return 1

    try:
        public_ip = response.json().get("ip")
    except ValueError:
        print(Colors.red("ipify devolvió una respuesta que no es JSON."))
        return 1

    if not public_ip:
        print(Colors.red("ipify no devolvió ninguna IP."))
        return 1
    print(f"\nTu dirección IP pública es: {Colors.green(str(public_ip))}")
    return 0


# ---------------------------------------------------------------------------
# 3. Metadatos de un número de teléfono
# ---------------------------------------------------------------------------

PHONE_TYPES = {
    # Valores de phonenumbers.PhoneNumberType (phonenumbers 9.x).
    # El mapeo anterior estaba desplazado y mostraba el tipo mal
    # (p. ej. un móvil aparecía como "Fijo").
    0: "Fijo",
    1: "Móvil",
    2: "Fijo o móvil",
    3: "Número gratuito",
    4: "Tarifa premium",
    5: "Costo compartido",
    6: "VoIP",
    7: "Personal",
    8: "Buscapersonas",
    9: "UAN",
    10: "Buzón de voz",
    99: "Desconocido",
}


def phone_info(phone_text: str | None = None) -> int:
    clear_screen()
    show_banner()
    print(Colors.blue("Opción 3 — Metadatos de un número de teléfono"))
    if not require_phonenumbers():
        return 1

    if phone_text is None:
        phone_text = input(
            Colors.magenta("\nNúmero con código de país (ejemplo: +34600123456): ")
            if Colors.enabled
            else "\nNúmero con código de país (ejemplo: +34600123456): "
        ).strip()

    if not phone_text.startswith("+"):
        print(Colors.red("El número debe empezar con '+', con su código de país."))
        print(Colors.yellow("Ejemplo: +52 55 1234 5678  →  +525512345678"))
        return 1

    try:
        number = phonenumbers.parse(phone_text, None)
    except NumberParseException as exc:
        print(Colors.red(f"No se pudo interpretar el número: {exc}"))
        return 1

    if not phonenumbers.is_possible_number(number):
        print(Colors.red(f"{phone_text} no es un número posible para su país."))
        return 1
    if not phonenumbers.is_valid_number(number):
        print(Colors.red(f"{phone_text} no es un número válido. Revisa el código de país y los dígitos."))
        return 1

    region = phonenumbers.region_code_for_number(number) or "No disponible"
    country = geocoder.country_name_for_number(number, "es") or "No disponible"
    place = geocoder.description_for_number(number, "es") or "No disponible"
    provider = carrier.name_for_number(number, "es") or "No disponible"
    zones = phone_timezone.time_zones_for_number(number)
    number_type = PHONE_TYPES.get(
        int(phonenumbers.number_type(number)), "Desconocido"
    )

    section("Información del número:")
    print(f"  Formato E.164:        {phonenumbers.format_number(number, phonenumbers.PhoneNumberFormat.E164)}")
    print(f"  Formato internacional: {phonenumbers.format_number(number, phonenumbers.PhoneNumberFormat.INTERNATIONAL)}")
    print(f"  Formato nacional:      {phonenumbers.format_number(number, phonenumbers.PhoneNumberFormat.NATIONAL)}")
    print(f"  País:                  {country} ({region})")
    print(f"  Región / ciudad:       {place}")
    print(f"  Operador:              {provider}")
    print(f"  Tipo de línea:         {number_type}")
    print(f"  Código de país:        +{number.country_code}")
    print(f"  Número nacional:       {phonenumbers.national_significant_number(number)}")
    print(f"  Zona horaria:          {', '.join(zones) if zones else 'No disponible'}")
    print()
    print(Colors.yellow("Esto son metadatos públicos del número. No identifica a su titular."))
    return 0


# ---------------------------------------------------------------------------
# Menú interactivo y CLI
# ---------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="metalook.py",
        description="Metalook — metadatos públicos de IP y teléfono. "
        "Sin argumentos abre el menú interactivo.",
    )
    parser.add_argument("--ip", metavar="IP", help="Consultar una IP pública y salir")
    parser.add_argument("--phone", metavar="NÚMERO", help="Consultar un teléfono (+código país) y salir")
    parser.add_argument("--my-ip", action="store_true", help="Mostrar tu IP pública y salir")
    parser.add_argument("--no-color", action="store_true", help="Sin colores ANSI")
    parser.add_argument("--version", action="version", version=f"{TOOL_NAME} {__version__}")
    args = parser.parse_args(argv)

    Colors.init(not args.no_color)

    # Modo directo (útil en scripts y en Termux/Kali sin menú).
    if args.ip is not None:
        return search_ip_information(args.ip)
    if args.phone is not None:
        return phone_info(args.phone)
    if args.my_ip:
        return view_my_ip()

    # Menú interactivo.
    while True:
        clear_screen()
        show_banner()
        print("Opciones:")
        print("  1 — Buscar información de una IP pública")
        print("  2 — Ver mi IP pública")
        print("  3 — Metadatos de un número de teléfono")
        print("  0 — Salir")
        print()

        try:
            option = input("Seleccione una opción (0-3): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSaliendo. ¡Adiós!")
            return 0

        code = 0
        try:
            if option == "1":
                code = search_ip_information()
            elif option == "2":
                code = view_my_ip()
            elif option == "3":
                code = phone_info()
            elif option == "0":
                print("Saliendo del script. ¡Adiós!")
                return 0
            else:
                print(Colors.red("Opción no válida. Elige 0, 1, 2 o 3."))
                code = 1
        except KeyboardInterrupt:
            print("\nOperación cancelada. Volviendo al menú.")
            code = 130

        if code not in (0, 1, 130):
            code = 1
        try:
            input("\nPresione Enter para continuar...")
        except (EOFError, KeyboardInterrupt):
            print("\nSaliendo. ¡Adiós!")
            return 0


if __name__ == "__main__":
    raise SystemExit(main())
