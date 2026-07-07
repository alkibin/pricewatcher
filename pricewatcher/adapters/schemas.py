from decimal import Decimal

from pydantic import BaseModel


class OzonResponseSchema(BaseModel):

    name: str | None = None
    description: str | None = None
    seller_name: str | None = None
    price: Decimal | None = None
    currency: str | None = None
    is_available: bool | None = None