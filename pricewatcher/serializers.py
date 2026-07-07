from rest_framework import serializers

from pricewatcher.models import ProductLink

class AddProductLinkSerializer(serializers.Serializer):
    url = serializers.URLField()
    comment = serializers.CharField(required=False, allow_blank=True)


class AddProductLinkResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductLink
        fields = ["id", "url", "status"]
