"""Família de endereços (IPv4/IPv6) das conexões à CAPES.

O servidor da CAPES entrega 12 a 15 MB/s por IPv4 e só 1 a 2 MB/s por IPv6, e o
httpx prefere IPv6 quando o nome resolve para os dois. Por isso o padrão é
IPv4; ``CAPES_ADDRESS_FAMILY`` (``ipv4``, ``ipv6`` ou ``auto``) o muda.
"""

from __future__ import annotations

import os

import httpx2
from quantilica.core.http import HttpClient

ENV_VAR = "CAPES_ADDRESS_FAMILY"
DEFAULT_FAMILY = "ipv4"
_LOCAL_ADDRESS = {"ipv4": "0.0.0.0", "ipv6": "::"}  # noqa: S104
VALID_FAMILIES = (*_LOCAL_ADDRESS, "auto")


def resolve_address_family(value: str | None = None) -> str:
    """Parâmetro, senão ``CAPES_ADDRESS_FAMILY``, senão ``ipv4``.

    Raises:
        ValueError: se o modo não for ``ipv4``, ``ipv6`` nem ``auto``.
    """
    raw = value if value is not None else os.environ.get(ENV_VAR)
    family = (raw or DEFAULT_FAMILY).strip().lower() or DEFAULT_FAMILY
    if family not in VALID_FAMILIES:
        raise ValueError(
            f"família de endereços inválida: {raw!r} (use {', '.join(VALID_FAMILIES)})"
        )
    return family


def apply_address_family(
    client: HttpClient, address_family: str | None = None
) -> HttpClient:
    """Fixa a família de endereços do cliente (muda e devolve o mesmo objeto).

    O httpx ignora ``verify``, ``limits`` e ``http2`` quando há transport
    explícito; por isso os três são repassados ao transport. Um transport já
    presente (ex.: ``MockTransport`` de testes) é respeitado.
    """
    family = resolve_address_family(address_family)
    if family == "auto" or client.transport is not None:
        return client
    client.transport = httpx2.HTTPTransport(
        local_address=_LOCAL_ADDRESS[family],
        verify=client.verify,
        limits=client.limits,
        http2=client.http2,
    )
    return client
