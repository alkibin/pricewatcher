import random
from datetime import timedelta

from celery import shared_task
from celery.exceptions import MaxRetriesExceededError
from django.utils import timezone
from django.db.models import Q

from pricewatcher.adapters.factory import get_adapter
from pricewatcher.models import ProductLink, PriceHistory
from pricewatcher.ports.exceptions import RateLimitError, ProductNotFoundError, MarketplaceUnavailableError
from pricewatcher.infra.rate_limiter import check_rate_limit


@shared_task(bind=True, max_retries=5)
def fetch_product_info_task(self, link_id):
    link = ProductLink.objects.select_related("marketplace").get(id=link_id)
    if not check_rate_limit(link.marketplace.slug, limit=link.marketplace.rate_limit_per_minute):
        raise RateLimitError("Local rate limit exceeded")
    adapter = get_adapter(link.marketplace.slug, link.url)

    try:
        product_info = adapter.get_product_info()
    except ProductNotFoundError as error:
        ProductLink.objects.filter(id=link.id).update(status="failed")
        raise error
    except (RateLimitError, MarketplaceUnavailableError) as error:
        backoff = 2 ** self.request.retries
        jitter = random.uniform(0, backoff * 0.5)
        try:
            raise self.retry(exc=error, countdown=backoff + jitter)
        except MaxRetriesExceededError:
            ProductLink.objects.filter(id=link.id).update(status="rate_limited")
            raise error

    ProductLink.objects.filter(id=link.id).update(
        status="active",
        product_name=product_info.product_name,
        comment=product_info.comment,
        product_description=product_info.product_description,
        seller_name=product_info.seller_name,
    )
    PriceHistory.objects.create(
        link=link,
        price=product_info.price,
        currency=product_info.currency,
    )


@shared_task(
    bind=True,
    autoretry_for=(RateLimitError, MarketplaceUnavailableError),
    retry_kwargs={'max_retries': 5},
    retry_backoff=True,
    retry_jitter=True,
)
def fetch_price_task(self, link_id):
    link = ProductLink.objects.select_related("marketplace").get(id=link_id)
    if not check_rate_limit(link.marketplace.slug, limit=link.marketplace.rate_limit_per_minute):
        raise RateLimitError("Local rate limit exceeded")
    adapter = get_adapter(link.marketplace.slug, link.url)

    try:
        price = adapter.get_price()
    except ProductNotFoundError as error:
        ProductLink.objects.filter(id=link.id).update(
            last_parsed_at=timezone.now(), status="failed"
        )
        raise error

    ProductLink.objects.filter(id=link.id).update(
        last_parsed_at=timezone.now()
    )

    PriceHistory.objects.create(
        link=link,
        price=price.price,
        currency=price.currency,
    )


@shared_task
def update_price_task():
    batch_size = ProductLink.objects.filter(status="active").count() // 12

    links = (
        ProductLink.objects.filter(status="active")
        .filter(Q(last_parsed_at__isnull=True) | Q(last_parsed_at__lte=timezone.now() - timedelta(hours=1)))
        .order_by("last_parsed_at")[:batch_size]
    )
    for link in links.values_list("id", flat=True):
        fetch_price_task.delay(link_id=link)