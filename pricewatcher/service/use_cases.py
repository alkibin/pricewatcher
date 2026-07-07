import time

from pricewatcher.models import ProductLink, Marketplace
from pricewatcher.tasks import fetch_product_info_task
from urllib.parse import urlparse
from pricewatcher.ports.exceptions import MarketplaceNotSupportedError
from pricewatcher.infra.redis_client import redis_client


def detect_marketplace(url: str) -> Marketplace:
    hostname = urlparse(url).netloc
    if not hostname:
        raise MarketplaceNotSupportedError(f"No hostname for marketplace: {url}")
    domain = hostname.lower().removeprefix("www.")
    try:
        return Marketplace.objects.get(domain=domain)
    except Marketplace.DoesNotExist:
        raise MarketplaceNotSupportedError(f"No marketplace found for domain: {domain}")


def get_queue_name(marketplace_slug: str) -> str:
    return f"queue_{marketplace_slug}"


def check_rate_limit(marketplace_slug: str, limit: int, window_seconds: int = 60) -> bool:
    key = f"rate_limit:{marketplace_slug}:{int(time.time() // window_seconds)}"
    current = redis_client.incr(key)
    if current == 1:
        redis_client.expire(key, window_seconds)
    return current <= limit


def add_product_link(url: str, comment: str | None) -> ProductLink:
    marketplace = detect_marketplace(url)
    link, created = ProductLink.objects.get_or_create(
        url=url,
        defaults={"marketplace": marketplace, "status": "pending", "comment": comment},
    )
    if created:
        check_rate_limit(marketplace.slug, marketplace.rate_limit_per_minute)
        fetch_product_info_task.apply_async(
            kwargs={"link_id": link.id},
            queue=get_queue_name(marketplace.slug),
        )
    return link


if __name__ == "__main__":
    detect_marketplace("https://avito.ru/tyumen/zapchasti_i_aksessuary/dvoynye_stekla_toyota_rav4_xa50_8085079218?context=H4sIAAAAAAAA_wEmANn_YToxOntzOjE6IngiO3M6MTY6IjJNa3VRMkVKdU5SU0kyMlIiO325jOytJgAAAA")