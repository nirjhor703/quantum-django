from django.shortcuts import render, redirect
from django.contrib import messages
from .models import LoginUser
import bcrypt
from .decorators import login_required_session


# ================================
# LOGIN VIEW
# ================================
def login_view(request):
    if request.session.get('login_user_id'):
        return redirect('dashboard')  # already logged in

    if request.method == 'POST':
        identifier = request.POST.get('identifier')
        password = request.POST.get('password')

        if not identifier or not password:
            messages.error(request, 'Email and password are required.')
            return redirect('login')

        try:
            user = LoginUser.objects.get(email=identifier, status=1)

            if bcrypt.checkpw(password.encode('utf-8'), user.password.encode('utf-8')):
                # login success
                request.session['login_user_id'] = user.id
                request.session['login_user_name'] = user.name
                request.session['login_user_email'] = user.email
                request.session['login_user_role'] = user.role
                return redirect('dashboard')
            else:
                messages.error(request, 'Invalid email or password.')

        except LoginUser.DoesNotExist:
            messages.error(request, 'Invalid email or password.')

    return render(request, 'accounts/login.html')


# ================================
# REGISTER VIEW
# ================================
def register_view(request):
    if request.session.get('login_user_id'):
        return redirect('dashboard')

    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        name = f"{request.POST.get('first_name', '').strip()} {request.POST.get('last_name', '').strip()}"
        password = request.POST.get('password')
        password2 = request.POST.get('password2')

        if password != password2:
            messages.error(request, "Passwords do not match.")
            return redirect('register')

        if LoginUser.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return redirect('register')

        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        LoginUser.objects.create(
            user_id=f"SA{LoginUser.objects.count()+1:09d}",
            name=name.strip(),
            email=email,
            password=hashed_password,
            role=1,
            status=1
        )

        messages.success(request, "Account created successfully. Please log in.")
        return redirect('login')

    return render(request, 'accounts/register.html')


# ================================
# LOGOUT VIEW
# ================================
def logout_view(request):
    request.session.flush()
    return redirect('login')


# ================================
# DASHBOARD VIEW
# ================================
@login_required_session
def dashboard_view(request):
    return render(request, "dashboard/home.html")
