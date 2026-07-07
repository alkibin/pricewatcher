from rest_framework.views import APIView, Response, Request

from rest_framework import status

from pricewatcher.serializers import AddProductLinkSerializer, AddProductLinkResponseSerializer
from pricewatcher.service.use_cases import add_product_link


class AddProductLinkApiView(APIView):

    def post(self, request: Request, *args, **kwargs):
        serializer = AddProductLinkSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)   # кинет 400 с деталями, если url невалиден
        url = serializer.validated_data["url"]

        link_obj = add_product_link(url, serializer.validated_data["comment"])
        response_serializer = AddProductLinkResponseSerializer(link_obj)

        return Response(response_serializer.data, status=status.HTTP_201_CREATED, )
