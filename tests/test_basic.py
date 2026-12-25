"""Tests básicos de validación."""

from __future__ import annotations

import ipaddress

from metalook.ip_lookup import validate_public_ip


def test_public_ip_ok():
    assert validate_public_ip("8.8.8.8") == ipaddress.ip_address("8.8.8.8")


def test_private_ip_rejected(capsys):
    assert validate_public_ip("192.168.1.1") is None
    captured = capsys.readouterr()
    assert "no es una IP pública" in captured.out


def test_invalid_ip(capsys):
    assert validate_public_ip("no-es-ip") is None
