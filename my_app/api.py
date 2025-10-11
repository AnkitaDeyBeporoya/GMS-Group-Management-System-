from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, renderer_classes
from rest_framework.response import Response
from django.db.models import Q
from .models import group, admin
from .serializers import groupserializer, groupcountserializer
from django.contrib.auth import authenticate, login, logout
# from rest_framework.authtoken.models import Token
from rest_framework.permissions import IsAuthenticated
from .models import group, admin
import json
from rest_framework.renderers import JSONRenderer


@api_view(['POST'])
@permission_classes([])
@renderer_classes([JSONRenderer])
def admin_login(request):
    try: 
        username = request.data.get('username')
        password = request.data.get('password')

        print(f"=== DEBUG: Login attempt for {username} ===")

        if not username or not password:
            return Response({
                'status': 'error',
                'message': 'Username and password are required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            admin_user = admin.objects.get(
                username=username,
                status='1'
            )
            print(f"Admin user found: {admin_user.username}")
            print(f"Stored password: {admin_user.password}")
            print(f"Provided password: {password}")

            if admin_user.password == password:
                print("Password matches!")
                
                from django.contrib.auth.models import User
                from rest_framework.authtoken.models import Token


                try:
                    django_user = User.objects.get(username=admin_user.username)
                    print("Existing Django user found")
                except User.DoesNotExist:
                    print("Django user not found")
                    # django_user = User.objects.create_user(
                    #     username=admin_user.username,
                    #     email=admin_user.email,
                    #     first_name=admin_user.full_name,
                    #     is_active=True,
                        # password="default_password_123"  # Set a default password
                    # )
                    # print("New Django user created")
                
                try:
                    token = Token.objects.get(user=django_user)
                    print("Existing token found")
                except Token.DoesNotExist:
                    token = Token.objects.create(user=django_user)
                    print("New token created")
                
                print(f"Token: {token.key}")
                
                return Response({
                    'status': 'success',
                    'message': 'Login successful',
                    'token': token.key,
                    'user': {
                        'id': admin_user.id,
                        'username': admin_user.username,
                        'email': admin_user.email,
                        'full_name': admin_user.full_name
                    }
                }, status=status.HTTP_200_OK)
            else:
                print("Password does NOT match!")
                return Response({
                    'status': 'error',
                    'message': 'Invalid credentials'
                }, status=status.HTTP_401_UNAUTHORIZED)
                
        except admin.DoesNotExist:
            print("Admin user not found or not active")
            return Response({
                'status': 'error',
                'message': 'Invalid credentials or admin not active'
            }, status=status.HTTP_401_UNAUTHORIZED)
            
    except Exception as e:
        print(f"Exception: {str(e)}")
        import traceback
        traceback.print_exc()
        return Response({
            'status': 'error',
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def admin_logout(request):
    try:
        Token.objects.filter(user=request.user).delete()
        
        logout(request)
        
        return Response({
            'status': 'success',
            'message': 'Logout successful'
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'status': 'error',
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def group_count(request):
    try: 
        try:
            admin_user = admin.objects.get(username=request.user.username, status='1')
        except admin.DoesNotExist:
            return Response({
                'status': 'error',
                'message': 'Admin privileges required'
            }, status=status.HTTP_403_FORBIDDEN)
        
        total_groups = group.objects.count()
        active_groups = group.objects.exclude(status='5').count()
        whatsapp_groups = group.objects.filter(platform='whatsapp').exclude(status='5').count()
        telegram_groups = group.objects.filter(platform='telegram').exclude(status='5').count()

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
            'status': 'error',
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def group_list(request):
    try:
        # Check admin privileges using username
        try:
            admin_user = admin.objects.get(username=request.user.username, status='1')
        except admin.DoesNotExist:
            return Response({
                'status': 'error',
                'message': 'Admin privileges required'
            }, status=status.HTTP_403_FORBIDDEN)
        
        groups = group.objects.exclude(status='5')
        serializer = groupserializer(groups, many=True)

        return Response({
            'count': groups.count(),
            'groups': serializer.data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'status': 'error',
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def group_create(request):
    try:
        print("Request data:", request.data)
        try:
            admin_user = admin.objects.get(username=request.user.username,status='1')
        except admin.DoesNotExist:
            return Response({
                'status': 'error',
                'message' : 'Admin privileges requierd'
            }, status=status.HTTP_403_FORBIDDEN)
        
        serializer = groupserializer(data=request.data)

        if serializer.is_valid():
            group_instance = serializer.save()

            return Response({
                'status' : 'error',
                'message' : 'Group created successfully',
                'data' : serializer.data                            
                }, status=status.HTTP_201_CREATED)
        else:
            return Response({
                'status': 'error',
                'message': 'Invalid data',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
            return Response({
            'status': 'error',
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)