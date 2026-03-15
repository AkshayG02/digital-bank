from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login,authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from transactions.models import BankAccount
from accounts.models import UserProfile
from .forms import ProfileUpdateForm

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                user = form.save()                
                account = BankAccount.objects.create(user=user)
                
                UserProfile.objects.create(user=user, phone_number="", address="")
                
                login(request, user)
                messages.success(request, f"Welcome {user.username}! Your account number is {account.account_number}.")
                return redirect('dashboard')
    else:
        form = UserCreationForm()
    
    return render(request, 'accounts/register.html',{'form':form})


def home(request):
    
    return render(request, 'home.html')


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            
            user = authenticate(username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {username}!")
                return redirect('dashboard')
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
        
    return render(request, 'accounts/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, "You have securely logged out.")
    return redirect('login')
    
    
    
       

# Add this at the bottom of the file
@login_required(login_url='login')
def profile_view(request):
    # Get the logged-in user's profile
    profile = request.user.profile
    
    if request.method == 'POST':
        # Notice request.FILES! This is crucial for handling image uploads.
        form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated successfully!")
            return redirect('profile')
    else:
        # If it's a GET request, load the form with the user's current data
        form = ProfileUpdateForm(instance=profile)
        
    return render(request, 'accounts/profile.html', {'form': form})    
    

def admin_dashboard(request):
    return render(request, 'admin_dashboard.html')
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        