from django.urls import path, include
from . import views
from .api import group_count, group_list, admin_login, admin_logout, group_create

urlpatterns = [
    path('', views.welcome, name='welcome'),
    path ('admin_login', views.admin_login, name='admin_login'),

    path('dashboard/', views.dashboard, name='dashboard'),
    path('groups/', views.groups, name='groups'),
    path('group_detail/<int:group_id>', views.group_detail, name='group_detail'),
    path('edit_group/<int:group_id>', views.edit_group, name='edit_group'),
    path('delete_group/<int:group_id>', views.delete_group, name='delete_group'),


    path('members/', views.members, name='members'),
    path('member_detail/<int:member_id>', views.member_detail, name='member_detail'),
    path('edit_member/<int:member_id>', views.edit_member, name='edit_member'),
    path('delete_member/<int:member_id>', views.delete_member, name='delete_member'),



    path('group_memberships/', views.group_memberships, name='group_memberships'),
    # path('group_memberships/search/', views.searchgm, name='searchgm'),

    path('message_list/', views.message_list, name='message_list'),
    # path('messages/search/', views.searchmsg, name='searchmsg'),

    path('message_detail/<int:message_id>', views.message_detail, name='message_detail'),
    path('edit_message/<int:message_id>', views.edit_message, name='edit_message'),
    path('delete_message/<int:message_id>', views.delete_message, name='delete_message'),



    path('add_message/', views.add_message, name='add_message'),
    path('get_sender_groups/', views.get_sender_groups, name='get_sender_groups'),
    path('create-group/', views.create_group, name='create_group'),
    path('add-member/', views.add_members, name='add_member'),
    path('logout/', views.admin_logout, name='logout'),

    path('api/auth/login/', admin_login, name='admin_login'),
    path('api/group/create/', group_create, name='group_create'),
    path('api/auth/logout/', admin_logout, name='admin_logout'),
    path('api/group/count/', group_count, name='group_count'),
    path('api/group/', group_list, name='group_list'),

]