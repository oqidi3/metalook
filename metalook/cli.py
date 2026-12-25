#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright (c) 2026 oqidi3
# Licensed under the MIT License. See LICENSE.
"""
Metalook 3.0.1 — Metadatos públicos de IP y teléfono.

Solo datos públicos y aproximados. No identifica personas.
Consulta tu propia IP/número o datos de terceros con autorización.
"""

from __future__ import annotations

import argparse
import os
import sys

from . import TOOL_NAME, __version__
from .colors import Colors
from .export import export_results
from .ip_lookup import get_my_public_ip, lookup_ip, print_ip_result
from .phone_lookup import lookup_phone, print_phone_result


def clear_screen() -> None:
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
    print(
        Colors.cyan(
            f"  {TOOL_NAME} v{__version__}  ·  metadatos públicos de IP y teléfono"
        )
    )
    print(
        Colors.yellow(
            "  Solo datos públicos. Úsalo con tu propia IP/número o con permiso."
        )
    )
    print()


def cmd_ip(args: argparse.Namespace) -> int:
    ips = []
    if args.ip:
        ips.append(args.ip)
    if args.ips_file:
        try:
            text = Path_read(args.ips_file)
            for line in text.splitlines():
                line = line.strip()
                if line and not line.startswith("#"):
                    ips.append(line)
        except OSError as exc:
            print(Colors.red(f"No se pudo leer {args.ips_file}: {exc}"))
            return 1

    if not ips:
        ips_text = input("IP pública a consultar: ").strip()
        if ips_text:
            ips.append(ips_text)

    if not ips:
        print(Colors.red("No se indicó ninguna IP."))
        return 1

    records = []
    for ip in ips:
        data = lookup_ip(ip)
        if data:
            records.append(data)
            if not args.quiet:
                print_ip_result(data)

    if args.format and records:
        created = export_results(
            records, "ip", args.format.split(","), args.output
        )
        for p in created:
            print(Colors.green(f"Guardado: {p}"))
    return 0 if records else 1


def Path_read(path: str) -> str:
    from pathlib import Path

    return Path(path).read_text(encoding="utf-8")


def cmd_phone(args: argparse.Namespace) -> int:
    phone = args.phone
    if not phone:
        phone = input("Número con código de país (ej. +34600123456): ").strip()
    data = lookup_phone(phone)
    if not data:
        return 1
    if not args.quiet:
        print_phone_result(data)
    if args.format:
        created = export_results(
            [data], "phone", args.format.split(","), args.output
        )
        for p in created:
            print(Colors.green(f"Guardado: {p}"))
    return 0


def cmd_my_ip(args: argparse.Namespace) -> int:
    ip = get_my_public_ip()
    if not ip:
        print(Colors.red("No se pudo obtener tu IP pública."))
        return 1
    print(f"\nTu dirección IP pública es: {Colors.green(ip)}")
    if args.lookup:
        data = lookup_ip(ip)
        if data and not args.quiet:
            print_ip_result(data)
        if args.format and data:
            created = export_results(
                [data], "ip", args.format.split(","), args.output
            )
            for p in created:
                print(Colors.green(f"Guardado: {p}"))
    return 0


def interactive_menu(args: argparse.Namespace) -> int:
    while True:
        clear_screen()
        show_banner()
        print("Opciones:")
        print("  1 — Información de una IP pública")
        print("  2 — Ver mi IP pública")
        print("  3 — Metadatos de un número de teléfono")
        print("  0 — Salir")
        print()
        try:
            option = input("Selecciona (0-3): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSaliendo.")
            return 0

        try:
            if option == "1":
                cmd_ip(args)
            elif option == "2":
                cmd_my_ip(args)
            elif option == "3":
                cmd_phone(args)
            elif option == "0":
                print("Saliendo.")
                return 0
            else:
                print(Colors.red("Opción no válida."))
        except KeyboardInterrupt:
            print("\nCancelado.")

        try:
            input("\nPulsa Enter para continuar...")
        except (EOFError, KeyboardInterrupt):
            print("\nSaliendo.")
            return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="metalook",
        description="Metalook — metadatos públicos de IP y teléfono.",
    )
    p.add_argument("--ip", metavar="IP", help="Consultar una IP pública")
    p.add_argument(
        "--ips-file",
        metavar="FILE",
        help="Archivo con una IP pública por línea (modo lote)",
    )
    p.add_argument(
        "--phone",
        metavar="NÚMERO",
        help="Consultar teléfono (+código país)",
    )
    p.add_argument("--my-ip", action="store_true", help="Mostrar tu IP pública")
    p.add_argument(
        "--lookup",
        action="store_true",
        help="Con --my-ip, también consultar metadatos de esa IP",
    )
    p.add_argument(
        "--format",
        "-f",
        help="Exportar: json, csv, md (combinar con comas)",
    )
    p.add_argument(
        "--output",
        "-o",
        help="Nombre base del archivo de exportación",
    )
    p.add_argument("--no-color", action="store_true", help="Sin colores")
    p.add_argument("--quiet", "-q", action="store_true", help="Menos salida")
    p.add_argument(
        "--version",
        action="version",
        version=f"{TOOL_NAME} {__version__}",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    Colors.init(not args.no_color)

    if not args.quiet and (
        args.ip or args.phone or args.my_ip or args.ips_file
    ):
        show_banner()

    try:
        if args.ip or args.ips_file:
            return cmd_ip(args)
        if args.phone:
            return cmd_phone(args)
        if args.my_ip:
            return cmd_my_ip(args)
        return interactive_menu(args)
    except KeyboardInterrupt:
        print("\nInterrumpido.")
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
