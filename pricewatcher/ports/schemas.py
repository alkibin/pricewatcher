from pydantic import BaseModel
from decimal import Decimal


class PriceInfo(BaseModel):

    price: Decimal
    currency: str = "RUB"
    is_available: bool


class ProductInfo(PriceInfo):

    product_name: str | None = None
    product_description : str | None = None
    seller_name: str | None = None


