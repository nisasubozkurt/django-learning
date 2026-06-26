"""
URL configuration for examples project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework.authtoken.views import obtain_auth_token
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

# ==========================================
# ANA PROJE YÖNLENDİRME ŞABLONLARI (Main Routing)
# ==========================================

urlpatterns = [
    # 1. Django Yönetici Paneli
    path('admin/', admin.site.urls),
    
    # 2. Hazırladığımız Kütüphane API'si (API uygulamasının altındaki urls.py'yi dahil ediyoruz)
    path('api/', include('API.urls')),

    # 3. TOKEN AUTHENTICATION ÖRNEĞİ (Token Edinme Ucu):
    # Bu uç üzerinden POST isteği yapılarak (kullanıcı adı ve şifre ile) 
    # API işlemlerinde kullanılacak kalıcı bir Token alınır.
    # Örn: POST /api/auth/token/ -> Dönen veri: {"token": "..."}
    path('api/auth/token/', obtain_auth_token, name='api_token_auth'),

    # 4. SWAGGER / API DÖKÜMANTASYON SAYFALARI (drf-spectacular):
    # OpenAPI 3.0 şemasını üreten temel uç (JSON formatında şema verir)
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    
    # Swagger UI arayüzü: İnteraktif olarak tarayıcıda API'leri test etmeyi sağlar.
    path('api/schema/swagger-ui/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    
    # ReDoc arayüzü: Daha okunabilir, temiz bir API dökümantasyon tasarımı sunar.
    path('api/schema/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
    
    # myapp URL'leri (mevcut olanlar varsa)
    path('products/', include('myapp.urls')),
]
