from abc import ABC, abstractmethod
from pricewatcher.ports.schemas import ProductInfo, PriceInfo


class MarketplacePort(ABC):

    def __init__(self, url: str):
        self.url = url

    @abstractmethod
    def get_price(self) -> PriceInfo:
         """
         :returns PriceInfo
         :raises ProductNotFoundError, RateLimitError, MarketplaceUnavailableError
         """


    @abstractmethod
    def get_product_info(self) -> ProductInfo:
        """
        :returns ProductInfo
        :raises ProductNotFoundError, RateLimitError, MarketplaceUnavailableError
        """

