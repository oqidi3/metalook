"""Consulta de metadatos públicos de IP.

Fuentes (en orden de preferencia):
  1. ipinfo.io  (token opcional vía IPINFO_TOKEN)
  2. ip-api.com (fallback gratuito, sin token)
"""

from __future__ import annotations

import ipaddress
import os
from typing import Any

import requests

from . import TOOL_NAME, __version__
from .colors import Colors

REQUEST_TIMEOUT = 10
USER_AGENT = f"{TOOL_NAME}/{__version__}"


def validate_public_ip(text: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address | None:
    text = (text or "").strip()
    try:
        ip = ipaddress.ip_address(text)
    except ValueError:
        print(Colors.red(f"'{text}' no es una dirección IP válida."))
        return None
    if (
        ip.is_private
        or ip.is_loopback
        or ip.is_reserved
        or ip.is_multicast
        or ip.is_unspecified
        or ip.is_link_local
    ):
        print(
            Colors.red(
                f"{ip} no es una IP pública. Solo se consultan IPs públicas."
            )
        )
        return None
    return ip


def _from_ipinfo(ip: str) -> dict[str, Any] | None:
    token = os.environ.get("IPINFO_TOKEN", "").strip()
    params = {"token": token} if token else {}
    try:
        r = requests.get(
            f"https://ipinfo.io/{ip}/json",
            params=params,
            timeout=REQUEST_TIMEOUT,
            headers={"User-Agent": USER_AGENT},
        )
    except requests.RequestException:
        return None
    if r.status_code in (401, 403, 429) or r.status_code != 200:
        return None
    try:
        data = r.json()
    except ValueError:
        return None
    if data.get("bogon"):
        return None

    lat = lon = None
    loc = data.get("loc") or ""
    if isinstance(loc, str) and "," in loc:
        parts = loc.split(",", 1)
        lat, lon = parts[0].strip(), parts[1].strip()

    org = data.get("org") or ""
    asn = ""
    isp = org
    if org.startswith("AS") and " " in org:
        asn, isp = org.split(" ", 1)

    return {
        "ip": str(ip),
        "source": "ipinfo.io",
        "city": data.get("city") or None,
        "region": data.get("region") or None,
        "country": data.get("country") or None,
        "postal": data.get("postal") or None,
        "lat": lat,
        "lon": lon,
        "isp": isp or None,
        "asn": asn or (data.get("asn") if isinstance(data.get("asn"), str) else None),
        "hostname": data.get("hostname") or None,
        "company": (
            data["company"].get("name")
            if isinstance(data.get("company"), dict)
            else data.get("company")
        ),
        "carrier": (
            data["carrier"].get("name")
            if isinstance(data.get("carrier"), dict)
            else data.get("carrier")
        ),
    }


def _from_ipapi(ip: str) -> dict[str, Any] | None:
    """Fallback gratuito: ip-api.com (límite ~45 req/min)."""
    try:
        r = requests.get(
            f"http://ip-api.com/json/{ip}",
            params={
                "fields": "status,message,country,countryCode,region,regionName,"
                "city,zip,lat,lon,isp,org,as,query,reverse"
            },
            timeout=REQUEST_TIMEOUT,
            headers={"User-Agent": USER_AGENT},
        )
    except requests.RequestException:
        return None
    if r.status_code != 200:
        return None
    try:
        data = r.json()
    except ValueError:
        return None
    if data.get("status") != "success":
        return None

    asn = data.get("as") or ""
    asn_code = asn.split()[0] if asn.startswith("AS") else None

    return {
        "ip": str(ip),
        "source": "ip-api.com",
        "city": data.get("city") or None,
        "region": data.get("regionName") or data.get("region") or None,
        "country": data.get("countryCode") or data.get("country") or None,
        "postal": data.get("zip") or None,
        "lat": str(data["lat"]) if data.get("lat") is not None else None,
        "lon": str(data["lon"]) if data.get("lon") is not None else None,
        "isp": data.get("isp") or data.get("org") or None,
        "asn": asn_code or asn or None,
        "hostname": data.get("reverse") or None,
        "company": data.get("org") or None,
        "carrier": None,
    }


def lookup_ip(ip_text: str) -> dict[str, Any] | None:
    """Devuelve un dict normalizado de metadatos públicos, o None."""
    ip = validate_public_ip(ip_text)
    if ip is None:
        return None

    result = _from_ipinfo(str(ip))
    if result is None:
        result = _from_ipapi(str(ip))
    if result is None:
        print(Colors.red(f"No se pudieron obtener datos públicos para {ip}."))
        return None
    return result


def get_my_public_ip() -> str | None:
    try:
        r = requests.get(
            "https://api64.ipify.org?format=json",
            timeout=REQUEST_TIMEOUT,
            headers={"User-Agent": USER_AGENT},
        )
        if r.status_code == 200:
            return r.json().get("ip")
    except (requests.RequestException, ValueError):
        pass
    return None


def print_ip_result(data: dict[str, Any]) -> None:
    def v(key: str) -> str:
        val = data.get(key)
        return str(val) if val not in (None, "") else "No disponible"

    print()
    print(Colors.blue("Geolocalización aproximada:"))
    print(f"  IP:            {v('ip')}")
    print(f"  Ciudad:        {v('city')}")
    print(f"  Región:        {v('region')}")
    print(f"  País:          {v('country')}")
    print(f"  Código postal: {v('postal')}")
    print(f"  Latitud:       {v('lat')}")
    print(f"  Longitud:      {v('lon')}")
    print()
    print(Colors.blue("Red / ASN:"))
    print(f"  ISP:           {v('isp')}")
    print(f"  ASN:           {v('asn')}")
    print(f"  Hostname:      {v('hostname')}")
    print(f"  Empresa:       {v('company')}")
    if data.get("carrier"):
        print(f"  Operador móvil:{v('carrier')}")
    print(f"  Fuente:        {v('source')}")
    print()
    print(Colors.yellow("Datos aproximados y públicos. No identifican a una persona."))
