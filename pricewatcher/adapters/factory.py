from pricewatcher.adapters.ozon import OzonAdapter
from pricewatcher.adapters.wildberries import WildberriesAdapter
from pricewatcher.adapters.avito import AvitoAdapter
from pricewatcher.ports.marketplace import MarketplacePort
from pricewatcher.ports.exceptions import MarketplaceNotSupportedError


ADAPTER_REGISTRY = {
    "ozon": OzonAdapter,
    "wildberries": WildberriesAdapter,
    "avito": AvitoAdapter
}

def get_adapter(marketplace_slug: str, url: str) -> MarketplacePort:
    adapter_cls = ADAPTER_REGISTRY.get(marketplace_slug)
    if not adapter_cls:
        raise MarketplaceNotSupportedError(f"No adapter for marketplace: {marketplace_slug}")
    return adapter_cls(url=url)