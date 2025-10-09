from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db.models import Count, Q
from .models import group
from .serializers import groupserializer, groupcountserializer
import json

@api_view(['GET'])
def group_count(request):
    try: 
        total_groups = group.objects.count()
        active_groups = group.objects.exclude(status='5').count()
        whatsapp_groups = group.objects.filter(platform = 'whatsapp').exclude(status='5').count()
        telegram_groups = group.objects.filter(platform = 'telegram').exclude(status='5').count()


        data = {
            'status': 'success',
            'total_groups': total_groups,
            'active_groups': active_groups,
            'whatsapp_groups': whatsapp_groups,
            'telegram_groups': telegram_groups,
                }
        serializer = groupcountserializer(data)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    except Exception as e:
        return Response({
            'status':'error',
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def group_list(request):
    try:
        groups = group.objects.filter(status='1')
        serializer = groupserializer(groups, many=True)

        return Response({
            'count': groups.count(),
            'groups': serializer.data
        }, status=status.HTTP_200_OK)
    except group.DoesNotExist:
        return Response({
            'status' : 'error',
            # 'message' : str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)










        