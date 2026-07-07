from django.db import migrations


def seed_marketplaces(apps, schema_editor):
    Marketplace = apps.get_model("pricewatcher", "Marketplace")
    Marketplace.objects.bulk_create([
        Marketplace(name="Ozon", slug="ozon", domain="ozon.ru"),
        Marketplace(name="Wildberries", slug="wildberries", domain="wildberries.ru"),
        Marketplace(name="Avito", slug="avito", domain="avito.ru"),
        Marketplace(name="Yandex Market", slug="yandex_market", domain="market.yandex.ru"),
        Marketplace(name="Yandex Afisha", slug="yandex_afisha", domain="afisha.yandex.ru"),
    ])


def unseed_marketplaces(apps, schema_editor):
    Marketplace = apps.get_model("pricewatcher", "Marketplace")
    Marketplace.objects.filter(
        slug__in=["ozon", "wildberries", "avito", "yandex_market", "afisha.yandex.ru"]
    ).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("pricewatcher", "0001_initial"),  # поставь реальный номер предыдущей миграции
    ]
    operations = [
        migrations.RunPython(seed_marketplaces, reverse_code=unseed_marketplaces),
    ]