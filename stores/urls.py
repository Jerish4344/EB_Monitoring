"""
URL configuration for stores app
"""

from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    
    # Dashboard
    path('', views.dashboard, name='dashboard'),
    
    # Store URLs
    path('stores/', views.StoreListView.as_view(), name='store_list'),
    path('stores/create/', views.StoreCreateView.as_view(), name='store_create'),
    path('stores/<int:pk>/update/', views.StoreUpdateView.as_view(), name='store_update'),
    path('stores/<int:pk>/delete/', views.StoreDeleteView.as_view(), name='store_delete'),
    
    # EB Reading URLs
    path('readings/', views.EBReadingListView.as_view(), name='reading_list'),
    path('readings/create/', views.EBReadingCreateView.as_view(), name='reading_create'),
    path('readings/<int:pk>/update/', views.EBReadingUpdateView.as_view(), name='reading_update'),
    path('readings/<int:pk>/delete/', views.EBReadingDeleteView.as_view(), name='reading_delete'),
    
    # Tariff Rates
    path('tariffs/', views.tariff_rate_list, name='tariff_list'),
]
