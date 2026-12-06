"""Família de endereços: IPv4 por padrão, sem rede."""

from __future__ import annotations

import httpx2
import pytest
from quantilica.core.http import HttpClient

from capes_fetcher.client import CapesClient
from capes_fetcher.network import apply_address_family, resolve_address_family


@pytest.fixture(autouse=True)
def _sem_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("CAPES_ADDRESS_FAMILY", raising=False)


def _local_address(client: HttpClient) -> str | None:
    pool = client.transport._pool  # type: ignore[union-attr]
    return pool._local_address


def test_padrao_ipv4() -> None:
    assert resolve_address_family() == "ipv4"
    client = apply_address_family(HttpClient())
    assert _local_address(client) == "0.0.0.0"


def test_ipv6() -> None:
    client = apply_address_family(HttpClient(), "ipv6")
    assert _local_address(client) == "::"


def test_auto_nao_muda() -> None:
    client = apply_address_family(HttpClient(), "auto")
    assert client.transport is None


def test_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CAPES_ADDRESS_FAMILY", "IPv6")
    assert _local_address(apply_address_family(HttpClient())) == "::"
    monkeypatch.setenv("CAPES_ADDRESS_FAMILY", "auto")
    assert apply_address_family(HttpClient()).transport is None


def test_parametro_vence_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CAPES_ADDRESS_FAMILY", "ipv6")
    assert _local_address(apply_address_family(HttpClient(), "ipv4")) == "0.0.0.0"


def test_modo_invalido() -> None:
    with pytest.raises(ValueError, match="inválida"):
        apply_address_family(HttpClient(), "ipv5")


def test_transport_existente_respeitado() -> None:
    mock = httpx2.MockTransport(lambda request: httpx2.Response(200))
    client = apply_address_family(HttpClient(transport=mock), "ipv4")
    assert client.transport is mock


def test_limits_preservados() -> None:
    limits = httpx2.Limits(max_connections=3, max_keepalive_connections=1)
    client = apply_address_family(HttpClient(limits=limits), "ipv4")
    assert client.transport._pool._max_connections == 3  # type: ignore[union-attr]


def test_capes_client_padrao_ipv4() -> None:
    assert _local_address(CapesClient().client) == "0.0.0.0"


def test_capes_client_parametro() -> None:
    assert CapesClient(address_family="auto").client.transport is None
    assert _local_address(CapesClient(address_family="ipv6").client) == "::"
