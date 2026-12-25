"""Pytest configuration and fixtures for capes-fetcher."""

from __future__ import annotations

import pytest

from capes_fetcher import catalog


@pytest.fixture(autouse=True)
def _catalogo_sem_memoria(monkeypatch: pytest.MonkeyPatch) -> None:
    """Cada teste começa sem o cache de listagem nem os pacotes do processo anterior."""
    monkeypatch.setattr(catalog, "_CACHE", {})
    monkeypatch.setattr(catalog, "_PACOTES", {})
