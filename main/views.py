from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from datetime import datetime, timedelta
import calendar
import random

from .forms import LoginForm, UserManagementForm, AddUserForm
from .models import UserProfile, WorkSchedule

def index(request):
    return render(request, 'index.html')

def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                profile, created = UserProfile.objects.get_or_create(user=user)
                
                if profile.needs_password_change:
                    messages.warning(request, 'Please change your password.')
                    return redirect('change_password')
                
                return redirect('portal')
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('index')

@login_required
def portal(request):
    return render(request, 'portal.html')

@login_required
def car_schedule(request):
    # Generate car sharing schedule
    oct_2025 = generate_car_schedule(2025, 10)
    nov_2025 = generate_car_schedule(2025, 11)
    
    context = {
        'october': oct_2025,
        'november': nov_2025,
    }
    return render(request, 'car_schedule.html', context)

@login_required
def work_schedule(request, user):
    # Placeholder for work schedule
    context = {'user': user}
    return render(request, 'work_schedule.html', context)

@login_required
def admin_panel(request):
    profile = get_object_or_404(UserProfile, user=request.user)
    if not profile.is_admin:
        messages.error(request, 'Access denied.')
        return redirect('portal')
    
    users = User.objects.all()
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'add_user':
            form = AddUserForm(request.POST)
            if form.is_valid():
                user = form.save(commit=False)
                user.set_password(form.cleaned_data['password'])
                user.save()
                UserProfile.objects.create(user=user)
                messages.success(request, f'User {user.username} added successfully.')
                return redirect('admin_panel')
        
        elif action == 'reset_password':
            user_id = request.POST.get('user_id')
            new_password = request.POST.get('new_password')
            user = get_object_or_404(User, id=user_id)
            user.set_password(new_password)
            user.save()
            messages.success(request, f'Password reset for {user.username}.')
            return redirect('admin_panel')
    
    add_user_form = AddUserForm()
    context = {
        'users': users,
        'add_user_form': add_user_form,
    }
    return render(request, 'admin_panel.html', context)

@login_required
def change_password(request):
    if request.method == 'POST':
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        
        if new_password == confirm_password:
            request.user.set_password(new_password)
            request.user.save()
            
            profile = UserProfile.objects.get(user=request.user)
            profile.needs_password_change = False
            profile.save()
            
            messages.success(request, 'Password changed successfully.')
            return redirect('login')
        else:
            messages.error(request, 'Passwords do not match.')
    
    return render(request, 'change_password.html')

def generate_car_schedule(year, month):
    """Generate car sharing schedule for a given month"""
    cal = calendar.monthcalendar(year, month)
    schedule = {}
    
    # Find first Saturday of the month
    first_saturday = None
    for week in cal:
        if week[5] != 0:  # Saturday is index 5
            first_saturday = week[5]
            break
    
    # Randomly choose who gets first weekend (Oct 11, 2025 is a Saturday)
    if month == 10 and first_saturday == 11:
        andrew_first = random.choice([True, False])
    else:
        andrew_first = True  # Default for other months
    
    week_num = 0
    for week in cal:
        for day_idx, day in enumerate(week):
            if day == 0:
                continue
            
            # Determine which week we're in
            if day <= 7:
                current_week = 0
            elif day <= 14:
                current_week = 1
            elif day <= 21:
                current_week = 2
            else:
                current_week = 3
            
            # Andrew gets Sat/Sun/Tues/Thurs on his weeks
            # Eduardo gets Mon/Wed/Fri on Andrew's weeks (opposite on Eduardo's weeks)
            andrew_week = (current_week % 2 == 0) if andrew_first else (current_week % 2 == 1)
            
            if andrew_week:
                # Andrew's week: Sat(5)/Sun(6)/Tues(1)/Thurs(3)
                if day_idx in [5, 6, 1, 3]:
                    schedule[day] = 'Andrew'
                else:
                    schedule[day] = 'Eduardo'
            else:
                # Eduardo's week: flip the schedule
                if day_idx in [5, 6, 1, 3]:
                    schedule[day] = 'Eduardo'
                else:
                    schedule[day] = 'Andrew'
    
    return {
        'year': year,
        'month': month,
        'month_name': calendar.month_name[month],
        'calendar': cal,
        'schedule': schedule
    }

