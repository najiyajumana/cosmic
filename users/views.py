from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.conf import settings
from datetime import timedelta
from .models import OTP
from .forms import *
import random
from django.views.decorators.cache import never_cache
from django.utils import timezone




# ---------------- SIGNUP ----------------



def signup_view(request):

    if request.method == 'POST':
        form = SignupForm(request.POST)

        if form.is_valid():
            email = form.cleaned_data['email']

            if User.objects.filter(email=email).exists():
                return render(request, 'signup.html', {
                    'form': form,
                    'error': 'Email already registered 🚨'
                })

            user = form.save(commit=False)

            
            base_username = email.split('@')[0]
            username = base_username
            counter = 1

            while User.objects.filter(username=username).exists():
                username = f"{base_username}{counter}"
                counter += 1

            user.username = username
            user.set_password(form.cleaned_data['password'])
            user.is_active = False
            user.save()

            
            request.session.flush()

            
            otp = str(random.randint(100000, 999999))

            request.session['otp'] = otp

            
            request.session['otp_expiry'] = (
                timezone.now() + timedelta(minutes=5)
            ).timestamp()

            request.session['user_id'] = user.id

            print("OTP:", otp)

            send_mail(
                'Your Cosmiq OTP Code',
                f'Your OTP is {otp}',
                settings.EMAIL_HOST_USER,
                [user.email],
            )

            return redirect('verify_otp')

    else:
        form = SignupForm()

    return render(request, 'signup.html', {'form': form})
# ---------------- LOGIN ----------------

@never_cache
def login_view(request):

    error = None

    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        user_obj = User.objects.filter(email=email).first()

        if user_obj:

            if not user_obj.is_active:
                error = "Account not verified"

            else:
                user = authenticate(username=user_obj.username, password=password)

                if user:
                    login(request, user)

                    # 🔥 IMPORTANT FIX
                    if user.is_staff:
                        return redirect('admin_dashboard')   # admin panel
                    else:
                        return redirect('home')              # normal user

                else:
                    error = "Invalid password"
        else:
            error = "Email not registered"

    return render(request, 'login.html', {'error': error})
# ---------------- LOGOUT ----------------
@never_cache
def logout_view(request):
    logout(request)
    return redirect('login')


# ---------------- VERIFY OTP ----------------




@never_cache
def verify_otp_view(request):

    form = OTPForm(request.POST or None)
    error = None

    otp_session = request.session.get('otp')
    expiry = request.session.get('otp_expiry')
    user_id = request.session.get('user_id')

    if not otp_session or not user_id:
        return redirect('signup')

    user = User.objects.get(id=user_id)

    if request.method == 'POST':
        otp_input = request.POST.get('otp')

        
        if not expiry or timezone.now().timestamp() > expiry:
            error = "OTP expired"

        elif otp_input == otp_session:

            user.is_active = True
            user.save()

            
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')

            
            request.session.pop('otp', None)
            request.session.pop('otp_expiry', None)
            request.session.pop('user_id', None)

            return redirect('home')

        else:
            error = "Invalid OTP"

    return render(request, 'verify_otp.html', {
        'form': form,
        'error': error,
        'user': user,
        'expiry_timestamp': int(expiry * 1000) if expiry else None
    })
    
# ---------------- RESEND OTP ----------------
def resend_otp_view(request):

    user_id = request.session.get('user_id')

    if not user_id:
        return redirect('signup')

    user = User.objects.get(id=user_id)

    otp = str(random.randint(100000, 999999))

    request.session['otp'] = otp
    request.session['otp_expiry'] = (timezone.now() + timedelta(minutes=5)).timestamp()

    print("NEW OTP:", otp)

    send_mail(
        'Your Cosmiq OTP Code',
        f'Your new OTP is {otp}',
        settings.EMAIL_HOST_USER,
        [user.email],
    )

    return redirect('verify_otp')   
# ---------------- FORGOT PASSWORD ----------------
def forgot_password_view(request):

    if request.method == 'POST':
        email = request.POST.get('email')
        user = User.objects.filter(email=email).first()

        if user:
            otp = str(random.randint(100000, 999999))

            request.session['reset_otp'] = otp
            request.session['reset_user'] = user.id
            request.session['reset_expiry'] = (timezone.now() + timedelta(minutes=5)).timestamp()

            print("RESET OTP:", otp)

            send_mail(
                'Reset OTP',
                f'Your OTP is {otp}',
                settings.EMAIL_HOST_USER,
                [user.email],
            )

            return redirect('reset_password_otp')

    return render(request, 'forgot_password.html')


# ---------------- RESET PASSWORD OTP ----------------
@never_cache
def reset_password_otp_view(request):

    error = None

    if request.method == 'POST':
        otp_input = request.POST.get('otp')

        if timezone.now().timestamp() > request.session.get('reset_expiry'):
            error = "OTP expired"

        elif otp_input == request.session.get('reset_otp'):
            return redirect('reset_password')

        else:
            error = "Invalid OTP"

    return render(request, 'reset_password_otp.html', {'error': error})

# ---------------- RESET PASSWORD ----------------
@never_cache
def reset_password_view(request):

    user_id = request.session.get('reset_user')
    user = User.objects.get(id=user_id)

    if request.method == 'POST':
        password = request.POST.get('password')

        user.set_password(password)
        user.save()

        
        request.session.flush()

        return redirect('login')

    return render(request, 'reset_password.html')