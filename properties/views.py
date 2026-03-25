from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .serializers import PropertySearchSerializer
from services.property_pipeline import run_property_pipeline


class PropertySearchView(APIView):

    def post(self, request):

        serializer = PropertySearchSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data

        try:
            result = run_property_pipeline(data, request.user)

            return Response({
                "message": "Property analysis completed",
                "data": result
            })

        except Exception as e:
            return Response({
                "error": str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)