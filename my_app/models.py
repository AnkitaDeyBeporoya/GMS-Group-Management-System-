from django.db import models
from django.utils import timezone
import os

class admin(models.Model):
    id = models.IntegerField(primary_key=True)
    full_name = models.CharField(max_length=255)
    phone_number = models.CharField(max_length=20, unique=True)
    email = models.EmailField(unique=True)
    username = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=255)  
    status = models.CharField(
        max_length=1,
        choices=[('0', 'inactive'), ('1', 'active'), ('5', 'deleted')], 
        default='1'
    )

    class Meta:
        db_table = 'admins'
        managed = False

class group(models.Model):
    PLATFORM_CHOICES = [
        ('whatsapp', 'WhatsApp'),
        ('telegram', 'Telegram'),
    ]

    GROUP_TYPE_CHOICES = [
        ('group', 'Group'),
        ('channel', 'Channel'),
        ('broadcast', 'Broadcast'),
    ]


    name = models.CharField(max_length=255)
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES)
    group_type = models.CharField(max_length=20, choices=GROUP_TYPE_CHOICES)
    status = models.CharField(
        max_length=1,
        choices=[('0', 'inactive'), ('1', 'active'), ('5', 'deleted')], 
        default='1'
    )
    created_time = models.DateTimeField(auto_now_add=True)
    # member_count = models.IntegerField(default=0)
    
   

    class Meta:
        db_table = 'gms_groups'
        managed = True


class member(models.Model):
    PLATFORM_CHOICES = [
        ('whatsapp', 'WhatsApp'),
        ('telegram', 'Telegram'),
        ('both', 'Both Platforms'),
    ]

    full_name = models.CharField(max_length=255)
    phone_number = models.CharField(max_length=20, unique=True)
    email = models.EmailField(unique=True)
    username = models.CharField(max_length=100, unique=True, blank=True, null=True)
    
    platforms = models.CharField(
        max_length=20, 
        choices=PLATFORM_CHOICES,
        default='whatsapp'
    )
    
    status = models.CharField(
        max_length=1,
        choices=[('0', 'inactive'), ('1', 'active'), ('5', 'deleted')], 
        default='1'
    )
    groups = models.ManyToManyField(
        'group',
        through='groupmembership',
        related_name='members'
    )
    class Meta:
        db_table = 'gms_members'

class groupmembership(models.Model):
    member = models.ForeignKey(member, on_delete=models.CASCADE)
    group = models.ForeignKey(group, on_delete=models.CASCADE)
    join_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=1,
        choices=[('0', 'inactive'), ('1', 'active'), ('5', 'deleted')], 
        default='1'
    )
    class Meta:
        db_table = 'gms_group_membership'
        unique_together = ("member", "group")  

def message_media_path(instance, filename):
    ext = filename.split('.')[-1]
    timestamp = timezone.now().strftime('%d%m%Y_%H%M%S')
    new_filename = f'{instance.sender.id}_{instance.group.id}_{timestamp}.{ext}'
    return os.path.join('messages', new_filename)

class messege(models.Model):
    text_body = models.TextField()
    media_url = models.URLField(blank=True, null=True)
    has_media = models.BooleanField(default=False)  
    group = models.ForeignKey(group, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(member, on_delete=models.CASCADE, related_name='sent_messages')
    status = models.CharField(
        max_length=1,
        choices=[('0', 'inactive'), ('1', 'active'), ('5', 'deleted')], 
        default='1'
    )   
    added_time = models.DateTimeField(auto_now_add=True)
    media_file = models.FileField(
        upload_to = message_media_path,
        blank=True,
        null=True
    )
    class Meta:
        db_table = 'gms_messages'
    