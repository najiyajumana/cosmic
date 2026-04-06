from django.urls import path
from .views import *

urlpatterns = [
    

    path('signup/', signup_view, name='signup'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),

    path('verify-otp/', verify_otp_view, name='verify_otp'),
    path('resend-otp/', resend_otp_view, name='resend_otp'),

    path('forgot-password/', forgot_password_view, name='forgot_password'),
    path('reset-password-otp/<int:user_id>/', reset_password_otp_view, name='reset_password_otp'),
    path('reset-password/<int:user_id>/', reset_password_view, name='reset_password'),
]
