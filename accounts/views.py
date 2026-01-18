from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q  # for OR queries


# ================================
# LOGIN VIEW
# ================================
def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')  # Redirect logged-in users

    if request.method == 'POST':
        identifier = request.POST.get('identifier')  # can be username or email
        password = request.POST.get('password')

        # Authenticate by username or email
        # try:
        #     user_obj = User.objects.get(Q(username=identifier) | Q(email=identifier))
        #     user = authenticate(request, username=user_obj.username, password=password)
        # except User.DoesNotExist:
        #     user = None

        try:
            user_obj = User.objects.get(email=identifier)  # only email now
            user = authenticate(request, username=user_obj.username, password=password)
        except User.DoesNotExist:
            user = None


        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid email or password.')

    return render(request, 'accounts/login.html')


# ================================
# REGISTER VIEW
# ================================
# def register_view(request):
#     if request.user.is_authenticated:
#         return redirect('dashboard')

#     if request.method == 'POST':
#         username = request.POST.get('username').strip()
#         email = request.POST.get('email').strip()
#         first_name = request.POST.get('first_name').strip()
#         last_name = request.POST.get('last_name').strip()
#         password = request.POST.get('password')
#         password2 = request.POST.get('password2')

#         # Validation
#         if password != password2:
#             messages.error(request, "Passwords do not match.")
#         elif User.objects.filter(username=username).exists():
#             messages.error(request, "Username already exists.")
#         elif User.objects.filter(email=email).exists():
#             messages.error(request, "Email already exists.")
#         else:
#             # Create user
#             User.objects.create_user(
#                 # username=username,
#                 email=email,
#                 first_name=first_name,
#                 last_name=last_name,
#                 password=password
#             )
#             messages.success(request, "Account created successfully. Please log in.")
#             return redirect('login')

#     return render(request, 'accounts/register.html')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        email = request.POST.get('email').strip()
        first_name = request.POST.get('first_name').strip()
        last_name = request.POST.get('last_name').strip()
        password = request.POST.get('password')
        password2 = request.POST.get('password2')

        if password != password2:
            messages.error(request, "Passwords do not match.")
        elif User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
        else:
            username = email  # temporary username
            User.objects.create_user(
                username=username,
                email=email,
                first_name=first_name,
                last_name=last_name,
                password=password
            )
            messages.success(request, "Account created successfully. Please log in.")
            return redirect('login')

    return render(request, 'accounts/register.html')


# ================================
# LOGOUT VIEW
# ================================
def logout_view(request):
    logout(request)
    return redirect('login')


# ================================
# DASHBOARD VIEW
# ================================
@login_required(login_url='login')
def dashboard_view(request):
    return render(request, "dashboard/home.html")
