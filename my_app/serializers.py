from rest_framework import serializers
from .models import group

class groupserializer(serializers.ModelSerializer):
    class Meta:
        model = group
        fields = '__all__'

class groupcountserializer(serializers.Serializer):
    total_groups = serializers.IntegerField()
    active_groups = serializers.IntegerField()
    whatsapp_groups = serializers.IntegerField()
    telegram_groups = serializers.IntegerField()