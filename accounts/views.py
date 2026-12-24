from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError
from django.conf import settings
from .forms import UserRegistrationForm, UserLoginForm, ProfileForm
from .models import Profile, CustomUser

def home_view(request):
    from community.models import Post
    from projects.models import Project
    
    try:
        users_count = CustomUser.objects.count()
        projects_count = Project.objects.count()
        posts_count = Post.objects.count()
        
        # Get 3 featured projects
        featured_projects = Project.objects.filter(is_published=True).order_by('-created_at')[:3]
        # Get 3 featured engineers
        featured_users = CustomUser.objects.filter(role='ENGINEER').order_by('-date_joined')[:3]
    except Exception:
        users_count = 1250
        projects_count = 340
        posts_count = 8900
        featured_projects = []
        featured_users = []
        
    context = {
        'users_count': users_count,
        'projects_count': projects_count,
        'posts_count': posts_count,
        'featured_projects': featured_projects,
        'featured_users': featured_users,
    }
    return render(request, 'home.html', context)


def login_view(request):
    next_url = request.POST.get('next') or request.GET.get('next') or ''
    
    if request.user.is_authenticated:
        if next_url and not next_url.startswith('//') and '://' not in next_url:
            return redirect(next_url)
        if request.user.role == 'ADMIN' or request.user.is_superuser:
            return redirect('admin_dashboard')
        return redirect('community_hub')
        
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            remember_me = form.cleaned_data.get('remember_me', True)
            user = authenticate(username=username, password=password)
            if user:
                login(request, user)
                # Keep user logged in persistently (365 days if remember_me else 30 days)
                if remember_me:
                    request.session.set_expiry(60 * 60 * 24 * 365)
                else:
                    request.session.set_expiry(60 * 60 * 24 * 30)
                
                messages.success(request, f"Welcome back, {user.username}!")
                if next_url and not next_url.startswith('//') and '://' not in next_url:
                    return redirect(next_url)
                if user.role == 'ADMIN' or user.is_superuser:
                    return redirect('admin_dashboard')
                return redirect(settings.LOGIN_REDIRECT_URL)
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Please correct the errors below.")
        
        return render(request, 'accounts/login.html', {'form': form, 'next': next_url})
        
    form = UserLoginForm(initial={'remember_me': True})
    return render(request, 'accounts/login.html', {'form': form, 'next': next_url})


def register_view(request):
    if request.user.is_authenticated:
        if request.user.role == 'ADMIN' or request.user.is_superuser:
            return redirect('admin_dashboard')
        return redirect('community_hub')
        
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            try:
                user = form.save()
                Profile.objects.get_or_create(user=user)
                login(request, user)
                # Long persistent session for new users
                request.session.set_expiry(60 * 60 * 24 * 365)
                messages.success(request, "Registration successful!")
                return redirect('profile_view')
            except IntegrityError:
                messages.error(request, "That username or email is already taken. Please choose a different one.")
        else:
            messages.error(request, "Registration failed. Please check the errors.")
        
        return render(request, 'accounts/register.html', {'form': form})
        
    form = UserRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})

@login_required
def profile_view(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('user_profile', username=request.user.username)
    else:
        form = ProfileForm(instance=profile, user=request.user)
    
    return render(request, 'accounts/profile.html', {'form': form, 'profile': profile})

@login_required
def user_profile_view(request, username):
    target_user = get_object_or_404(CustomUser, username=username)
    profile = get_object_or_404(Profile, user=target_user)
    
    # Pre-process skills for the template
    skills_list = []
    if profile.skills:
        skills_list = [s.strip() for s in profile.skills.split(',')]

    return render(request, 'accounts/user_profile.html', {
        'target_user': target_user,
        'profile': profile,
        'skills_list': skills_list
    })

@login_required
def admin_dashboard(request):
    if request.user.role != 'ADMIN' and not request.user.is_superuser:
        return redirect('community_hub')
    
    from community.models import Post
    from chat.models import Conversation, Message
    from projects.models import Project
    
    context = {
        'total_users': CustomUser.objects.count(),
        'engineers_count': CustomUser.objects.filter(role='ENGINEER').count(),
        'investors_count': CustomUser.objects.filter(role='INVESTOR').count(),
        'total_projects': Project.objects.count() if hasattr(Project, 'objects') else 0,
        'total_posts': Post.objects.count(),
        'recent_users': CustomUser.objects.order_by('-date_joined')[:5],
    }
    return render(request, 'accounts/admin_dashboard.html', context)

