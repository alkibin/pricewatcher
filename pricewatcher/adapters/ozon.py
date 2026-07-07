from decimal import Decimal

from pricewatcher.ports.marketplace import MarketplacePort
from pricewatcher.ports.schemas import PriceInfo, ProductInfo
import random
from pricewatcher.ports.exceptions import ProductNotFoundError, RateLimitError, MarketplaceUnavailableError
from pricewatcher.adapters.schemas import OzonResponseSchema


class OzonAdapter(MarketplacePort):
    """Адаптер для маркетплейса озон."""

    FAILURE_RATE = 0.3

    def get_price(self) -> PriceInfo:
        product_info = self.get_response()
        return PriceInfo(
            price=product_info.price,
            currency=product_info.currency,
            is_available=product_info.is_available,
        )

    def get_product_info(self) -> ProductInfo:
        product_info = self.get_response()
        return ProductInfo(
            product_name=product_info.name,
            product_description=product_info.description,
            seller_name=product_info.seller_name,
            price=product_info.price,
            currency=product_info.currency,
            is_available=product_info.is_available,
        )

    def get_response(self) -> OzonResponseSchema:
        return self.parse_response()


    def parse_response(self) -> OzonResponseSchema:
        self._maybe_fail()
        return OzonResponseSchema(
            name="Г-образная отвертка 90 градусов изгиб шлицевая с магнитным наконечником ручной инструмент, Двойной крест 5 мм",
            description="Изготовленная из стали",
            seller_name="Huquyee",
            price=Decimal("141"),
            currency="RUB",
            is_available=True,
        )


    def _maybe_fail(self) -> None:
        if random.random() < self.FAILURE_RATE:
            exc = random.choice(
                [ProductNotFoundError, RateLimitError, MarketplaceUnavailableError]
            )
            raise exc()


