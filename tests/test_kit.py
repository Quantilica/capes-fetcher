"""Testes-padrão do molde de fetcher (identidade, CLI autônoma, convert, docs)."""

from quantilica.core.testing import FetcherKitTests


class TestKit(FetcherKitTests):
    package = "capes_fetcher"
    source_id = "capes"
