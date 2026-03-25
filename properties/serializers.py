from rest_framework import serializers


class PropertySearchSerializer(serializers.Serializer):
    village = serializers.CharField()
    survey_no = serializers.CharField()
    owner_name = serializers.CharField()