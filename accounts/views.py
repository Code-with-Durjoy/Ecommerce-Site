from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from .forms import CustomUserCreationForm
from django.contrib.auth.decorators import login_required, user_passes_test

# ----- Register -----
def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            # Normal users go to product list after registration
            return redirect('product_list')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})


# ----- Login -----
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            # Admin/staff redirect
            if user.is_staff or user.is_superuser:
                return redirect('admin_dashboard')  # shop admin dashboard
            else:
                return redirect('product_list')  # normal user home
        else:
            messages.error(request, 'Invalid username or password')

    return render(request, 'accounts/login.html')


# ----- Logout -----
def custom_logout(request):
    logout(request)
    messages.success(request, "You have logged out successfully.")
    return redirect('login')


# ----- Admin check -----
def is_admin(user):
    return user.is_staff or user.is_superuser


# ----- Admin dashboard -----
@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    # For now, simple admin dashboard template
    return render(request, 'shop/admin_dashboard.html')  # use shop dashboard
