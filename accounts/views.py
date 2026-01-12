from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import BuyerRegistrationForm, SupplierRegistrationForm, LoginForm, SupplierProfileForm

def buyer_register(request):
    if request.method == 'POST':
        form = BuyerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Buyer account created successfully! Please login to continue.')
            return redirect('accounts:login')
    else:
        form = BuyerRegistrationForm()
    return render(request, 'accounts/buyer_register.html', {'form': form})

def supplier_register(request):
    if request.method == 'POST':
        form = SupplierRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Supplier account created successfully! Please login to continue.')
            return redirect('accounts:login')
    else:
        form = SupplierRegistrationForm()
    return render(request, 'accounts/supplier_register.html', {'form': form})

@login_required
def supplier_profile(request):
    """Supplier profile management"""
    if request.user.role != 'supplier':
        messages.error(request, 'Access denied. Supplier account required.')
        return redirect('home')

    if request.method == 'POST':
        form = SupplierProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('accounts:supplier_profile')
    else:
        form = SupplierProfileForm(instance=request.user)

    context = {
        'form': form,
        'user': request.user
    }
    return render(request, 'accounts/supplier_profile.html', context)

@login_required
def buyer_profile(request):
    """Buyer profile management"""
    if request.user.role != 'buyer':
        messages.error(request, 'Access denied. Buyer account required.')
        return redirect('home')

    if request.method == 'POST':
        form = BuyerProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('accounts:buyer_profile')
    else:
        form = BuyerProfileForm(instance=request.user)

    context = {
        'form': form,
        'user': request.user
    }
    return render(request, 'accounts/buyer_profile.html', context)

def user_login(request):
    if request.method == 'POST':
        form = LoginForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            if user.role == 'supplier':
                return redirect('supplier:dashboard')
            else:
                return redirect('products:product_list')
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})

def user_logout(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')
