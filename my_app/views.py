from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.hashers import check_password
from .models import admin, group, member, groupmembership, messege
from .forms import adminform, groupform, memberform
from django.db import transaction
from django.http import JsonResponse
from django.utils import timezone
from datetime import timedelta
from django.db.models import Q



def welcome(request):
    return render (request, 'welcome.html')

def admin_login(request):
    form = adminform(request.POST or None)

    storage = messages.get_messages(request)
    storage.used = True  

    if request.method == 'POST':
        username_or_email = request.POST.get('username')
        password = request.POST.get('password')

        print(f"Trying to login: {username_or_email}, Password: {password}")  

        try:
            user = admin.objects.get(username=username_or_email, status='1')
        except admin.DoesNotExist:
            try:
                user = admin.objects.get(email=username_or_email, status='1')
            except admin.DoesNotExist:
                user = None
                print ('user not found')

        if user and user.password == password:
            print("Access granted!")

            request.session['user_id'] = user.id
            request.session ['username'] = user.username
            request.session ['full_name'] = user.full_name
            print(request,f'hii {user.username}!')

            return redirect('dashboard')
        else:
            messages.error(request, "Access denied! invalid username/email or password!")
            print('Access denied!')
            print('invalid username/email or password!')
            
    return render(request, 'admin_login.html')
   

def dashboard(request):
    total_groups = group.objects.exclude(status='5').count()
    whatsapp_groups = group.objects.filter(platform='whatsapp').exclude(status='5').count()
    telegram_groups = group.objects.filter(platform='telegram').exclude(status='5').count()

    total_members = member.objects.exclude(status='5').count()

    total_memberships = groupmembership.objects.exclude(status='5').count()

    recent_messages = messege.objects.exclude(status='5').select_related('sender', 'group').order_by('-added_time')[:5]
    total_messages = messege.objects.exclude(status='5').count()


    context = {

            'total_groups': total_groups,
            'total_members': total_members,
            'total_memberships': total_memberships,

            

            'whatsapp_groups': whatsapp_groups,
            'telegram_groups': telegram_groups,

            'recent_messages': recent_messages,
            'total_messages': total_messages
        }
        
    return render(request, 'dashboard.html', context)


def groups(request):
    if request.method == 'GET':
        groups = group.objects.exclude(status=5)
    
    return render(request, 'groups.html', {'groups':groups})

def create_group(request):
    if request.method == 'POST':
        form = groupform(request.POST)
        if form.is_valid():
            group = form.save(commit=False)

            group.save()
            
            messages.success(request, f'Group "{group.name}" created successfully!')
            return redirect('groups') 
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = groupform()
    
    return render(request, 'create_group.html', {'form': form})

def group_detail(request, group_id):
    grp = group.objects.get(id=group_id)
    group_memberships = groupmembership.objects.filter(group_id=grp.id)

    actual_member_count = groupmembership.objects.filter(
        group=grp, 
        status='1', 
    ).count()

    context = {
        'group': grp,
        'actual_member_count':actual_member_count,
        'group_memberships': group_memberships,  
    }
    return render(request, 'group_detail.html', context)

def edit_group(request, group_id):
    grp = group.objects.get(id=group_id)

    if request.method == 'POST':
        form = groupform(request.POST, instance=grp)
        try:
            grp=form.save()
            grp.save()
            print("group data updated!")
            return redirect('groups')
        except Exception as e:
            print("Error!")
    else: 
        form = groupform(instance=grp)
    
    return render(request, 'edit_group.html', {'form': form, 'group':grp})

def delete_group(request, group_id):
    grp = group.objects.get(id=group_id)

    try: 
        grp.status ='5'
        grp.save()
        print(f"{grp.name} deleted!")
    except Exception as e:
        print(f'{e}error')
    return redirect('groups')

def members(request):
    if request.method == 'GET':
        members = member.objects.exclude(status=5)    
    return render(request, 'members.html', {'members': members})

def add_members(request):
    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        phone_number = request.POST.get('phone_number')
        email = request.POST.get('email')
        username = request.POST.get('username')
        platforms = request.POST.get('platforms')


        selected_groups = request.POST.getlist('groups')

        if not full_name or not phone_number or not platforms:
            messages.error(request, "Please fill in all required fields.")
        else:
            try:
                members = member.objects.create(
                    full_name=full_name,
                    phone_number=phone_number,
                    email=email,
                    username=username,
                    platforms=platforms,

                )
                if selected_groups:
                    for group_id in selected_groups:
                        try:
                            group_obj = group.objects.get(id=group_id)
                            groupmembership.objects.create(member=members, group=group_obj, status='1')
                        except group.DoesNotExist:
                            continue

                messages.success(request, f'Member "{full_name}" added successfully!')
                return redirect("members")
                
            except Exception as e:
                messages.error(request, f'Error adding member: {str(e)}')
    

    total_groups = group.objects.all().count()
    active_groups = group.objects.exclude(status=5).count()
    deleted_groups = group.objects.filter(status=5).count()
    groups = group.objects.exclude(status=5)

    return render(request, "add_member.html", {"total_groups": total_groups,
        "active_groups": active_groups,
        "deleted_groups": deleted_groups,
        'groups':groups
})

def member_detail(request, member_id):
    memb = member.objects.get(id=member_id)
    return render(request, 'member_detail.html', {'member':memb})

def edit_member(request, member_id):
    memb = member.objects.get(id=member_id)
    groups = group.objects.exclude(status='5')


    if request.method == 'POST':
        form = memberform(request.POST, instance=memb)
        if form.is_valid():
            memb = form.save(commit=False)
            memb.save()
            form.save_m2m()  # save ManyToMany groups
            return redirect('members')
    else:
        form = memberform(instance=memb)

    
    selected_group_ids = memb.groups.values_list('id', flat=True)

    return render(request, 'edit_member.html', {'form': form, 'member':memb, 'groups':groups, 'selected_group_ids':selected_group_ids})

def delete_member(request, member_id):
    memb = member.objects.get(id=member_id)

    try: 
        memb.status ='5'
        memb.save()
        print(f"{memb.name} deleted!")
    except Exception as e:
        print(f'{e}error')
    return redirect('members')


def group_memberships(request):
    memberships=member.objects.exclude(status='5').prefetch_related('groups')
    return render(request, 'group_memberships.html', {'memberships': memberships})


def message_list(request):
    messages = messege.objects.exclude(status='5').select_related('sender', 'group')
    return render(request, 'message_list.html', {'messages': messages})


def get_sender_groups(request):
    sender_id = request.GET.get("sender_id")
    groups_data = []
    if sender_id:
        try:
            sender = member.objects.exclude(status='5').get(id=sender_id)

            sender_groups = sender.groups.exclude(status='5')

            groups_data = [{
                "id": group.id, 
                "name": f"{group.name} ({group.platform})"
            } for group in sender_groups]

        except member.DoesNotExist:
            groups_data = []

    return JsonResponse({"groups": groups_data})

def add_message(request):
    members = member.objects.exclude(status='5')
    groups = group.objects.exclude(status='5')

    if request.method == 'POST':
        text_body = request.POST.get('text_body')
        media_url = request.POST.get('media_url')
        group_id = request.POST.get('group')
        sender_id = request.POST.get('sender')
        uploaded_file = request.FILES.get('media_file')

        if not text_body or not group_id or not sender_id:
            messages.error(request, "Please fill all required fields.")
        else:
            try:
                group_obj = group.objects.get(id=group_id)
                sender_obj = member.objects.get(id=sender_id)


                new_message = messege(
                    text_body=text_body,
                    media_url=media_url,
                    group=group_obj,
                    sender=sender_obj,
                )
                new_message.save()  


                if uploaded_file:
                    new_message.media_file = uploaded_file
                if media_url or uploaded_file:
                    new_message.has_media = True

                if uploaded_file or media_url:
                    new_message.save(update_fields=['media_file', 'has_media', 'media_url'])

                messages.success(request, "Message added successfully!")
                return redirect('message_list')

            except Exception as e:
                messages.error(request, f"Error: {str(e)}")

    return render(request, 'add_message.html', {
        'members': members,
        'groups': groups
    })



def message_detail(request, message_id):

    try:
        msg = messege.objects.select_related('sender', 'group').get(id=message_id)
    except messege.DoesNotExist:
        msg = None  
    return render(request, 'message_detail.html', {
        'message': msg
    })

def edit_message(request, message_id):
    msg = messege.objects.get(id=message_id)
    members = member.objects.exclude(status='5')
    groups = group.objects.exclude(status='5')


    if request.method == 'POST':
        sender_id = request.POST.get("sender")
        group_id = request.POST.get("group")
        text_body = request.POST.get("text_body")
        media_url = request.POST.get("media_url")
        uploaded_file = request.FILES.get("media_file")  
        
        try:
            msg.sender_id = sender_id
            msg.group_id = group_id
            msg.text_body = text_body
            msg.media_url = media_url
            # msg.save()
            if uploaded_file:
                if msg.media_file:
                    msg.media_file.delete(save=False)  
                msg.media_file = uploaded_file
            msg.has_media = bool(media_url or uploaded_file or msg.media_file)

            msg.save()


            messages.success(request, "Message updated successfully!")
            return redirect("message_list")
        except Exception as e:
            messages.error(request, f"Error updating message: {e}")

    return render(request, "edit_message.html", {
        "message": msg,
        "members": members,
        'groups':groups
    })

def delete_message(request, message_id):
    msg = messege.objects.get(id=message_id)

    try: 
        msg.status ='5'
        msg.save()
        print("message deleted!")
    except Exception as e:
        print(f'{e}error')
    return redirect('message_list')

def searchmsg(request):

    query = request.GET.get('q', '').strip()
    messages = messege.objects.exclude(status='5')

    if query:
        messages = messages.filter(
            Q(sender__full_name__icontains = query) | 
            Q(group__name__icontains=query) |
            Q(group__platform__icontains=query)

        ).distinct()
    context = {
        'messages': messages,
        'request': request
    }

    return render(request, 'message_list.html', context )


def admin_logout(request):
    request.session.flush() 
    messages.success(request, "You have been logged out!")
    return redirect('admin_login')