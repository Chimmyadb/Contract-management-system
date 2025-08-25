from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from contract.views import api_view
from contract.views import*

from rest_framework_simplejwt.views import (
    TokenObtainPairView, TokenRefreshView
    ) 

urlpatterns = [
    
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
   
    path('register/', register_user, name='register_user'),
    
    # Login API
    path('login/', login_user, name='login_user'),  # <= hii ni mpya

     # Users
    path('users/', manage_users_list, name='manage_users_list'),
    path('users/<int:pk>/', manage_users_detail, name='manage_users_detail'),

    # Contracts
    path('contracts/', manage_contracts_list, name='manage_contracts_list'),
    path('contracts/<int:pk>/', manage_contracts_detail, name='manage_contracts_detail'),

    # Notifications
    path('notifications/', manage_notifications_list, name='manage_notifications_list'),
    path('notifications/<int:pk>/', manage_notifications_detail, name='manage_notifications_detail'),

    # Reports
    path('reports/', manage_reports_list, name='manage_reports_list'),
    path('reports/<int:pk>/', manage_reports_detail, name='manage_reports_detail'),
    
    path("contracts/count/", contracts_count),
    path("users/count/", users_count),
    
    path("forgot-password/", forgot_password, name="forgot-password"),
    path("reset-password/", reset_password, name="reset-password"),


] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)