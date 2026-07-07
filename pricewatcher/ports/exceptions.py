class MarketplaceError(Exception):
    """Базовое исключение для всех ошибок адаптеров маркетплейсов."""


class ProductNotFoundError(MarketplaceError):
    """Товар/ссылка больше не существует на площадке."""


class RateLimitError(MarketplaceError):
    """Превышен лимит запросов к API/сайту площадки."""


class MarketplaceUnavailableError(MarketplaceError):
    """Площадка временно недоступна (5xx, таймаут)."""


class MarketplaceNotSupportedError(MarketplaceError):
    """Площадка не найдена."""