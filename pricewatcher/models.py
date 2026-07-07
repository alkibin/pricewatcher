from django.db import models


class Base(models.Model):
    id = models.AutoField(primary_key=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Marketplace(Base):
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True)
    is_active = models.BooleanField(default=True)
    domain = models.CharField(max_length=255, unique=True)
    rate_limit_per_minute = models.PositiveIntegerField(default=10)


class ProductLink(Base):
    product_name = models.CharField(max_length=100, null=True, blank=True)
    comment = models.TextField(null=True, blank=True)
    product_description = models.TextField(null=True, blank=True)
    marketplace = models.ForeignKey(Marketplace, on_delete=models.CASCADE)
    url = models.URLField(unique=True)
    seller_name = models.CharField(max_length=255, blank=True)
    last_parsed_at = models.DateTimeField(null=True)
    status = models.CharField(
        max_length=20,
        choices=[
            ("pending", "Pending"),
            ("active", "Active"),
            ("failed", "Failed"),
            ("cancelled", "Cancelled"),
        ],
        default="pending",
    )


class PriceHistory(Base):
    link = models.ForeignKey(ProductLink, on_delete=models.CASCADE)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default="RUB")


class PriceAlert(Base):
    link = models.ForeignKey(ProductLink, on_delete=models.CASCADE)
    target_price = models.DecimalField(max_digits=10, decimal_places=2)
    is_triggered = models.BooleanField(default=False)


