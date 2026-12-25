"""Metadatos públicos de números de teléfono internacionales."""

from __future__ import annotations

from typing import Any

from .colors import Colors

try:
    import phonenumbers
    from phonenumbers import carrier, geocoder, timezone as phone_timezone
    from phonenumbers.phonenumberutil import NumberParseException
except ImportError:
    phonenumbers = None  # type: ignore


PHONE_TYPES = {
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


def lookup_phone(phone_text: str) -> dict[str, Any] | None:
    if phonenumbers is None:
        print(Colors.red("Falta 'phonenumbers'. Instálala con: pip install phonenumbers"))
        return None

    phone_text = (phone_text or "").strip()
    if not phone_text.startswith("+"):
        print(Colors.red("El número debe empezar con '+' y su código de país."))
        print(Colors.yellow("Ejemplo: +34600123456"))
        return None

    try:
        number = phonenumbers.parse(phone_text, None)
    except NumberParseException as exc:
        print(Colors.red(f"No se pudo interpretar el número: {exc}"))
        return None

    if not phonenumbers.is_possible_number(number):
        print(Colors.red(f"{phone_text} no es un número posible para su país."))
        return None
    if not phonenumbers.is_valid_number(number):
        print(Colors.red(f"{phone_text} no es un número válido."))
        return None

    region = phonenumbers.region_code_for_number(number) or None
    country = geocoder.country_name_for_number(number, "es") or None
    place = geocoder.description_for_number(number, "es") or None
    provider = carrier.name_for_number(number, "es") or None
    zones = list(phone_timezone.time_zones_for_number(number) or [])
    ntype = PHONE_TYPES.get(int(phonenumbers.number_type(number)), "Desconocido")

    return {
        "e164": phonenumbers.format_number(
            number, phonenumbers.PhoneNumberFormat.E164
        ),
        "international": phonenumbers.format_number(
            number, phonenumbers.PhoneNumberFormat.INTERNATIONAL
        ),
        "national": phonenumbers.format_number(
            number, phonenumbers.PhoneNumberFormat.NATIONAL
        ),
        "country": country,
        "region_code": region,
        "place": place,
        "carrier": provider,
        "line_type": ntype,
        "country_code": f"+{number.country_code}",
        "national_number": phonenumbers.national_significant_number(number),
        "timezones": zones,
    }


def print_phone_result(data: dict[str, Any]) -> None:
    def v(key: str) -> str:
        val = data.get(key)
        if isinstance(val, list):
            return ", ".join(val) if val else "No disponible"
        return str(val) if val not in (None, "") else "No disponible"

    print()
    print(Colors.blue("Información del número:"))
    print(f"  Formato E.164:        {v('e164')}")
    print(f"  Formato internacional: {v('international')}")
    print(f"  Formato nacional:      {v('national')}")
    print(f"  País:                  {v('country')} ({v('region_code')})")
    print(f"  Región / ciudad:       {v('place')}")
    print(f"  Operador:              {v('carrier')}")
    print(f"  Tipo de línea:         {v('line_type')}")
    print(f"  Código de país:        {v('country_code')}")
    print(f"  Número nacional:       {v('national_number')}")
    print(f"  Zona horaria:          {v('timezones')}")
    print()
    print(
        Colors.yellow(
            "Metadatos públicos del número. No identifica a su titular."
        )
    )
