from django.urls import path, include
from transactions import views
urlpatterns = [
    path('dashboard/', views.dashboard_view, name = 'dashboard'),
    path('deposit/', views.deposit_view, name = 'deposit'),
    path('withdraw/', views.withdraw_view, name = 'withdraw'),
    path('transfer/', views.transfer_view, name = 'transfer'),
    
]
