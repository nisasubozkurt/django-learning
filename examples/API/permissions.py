from rest_framework import permissions

# ==========================================
# YETKİLENDİRME ÖRNEĞİ (Custom Permission Example)
# ==========================================

class IsKutuphaneGorevlisiOrReadOnly(permissions.BasePermission):
    """
    Kütüphane görevlisi (is_staff=True olan kullanıcılar) için yazma/güncelleme/silme izni verir.
    Diğer giriş yapmış veya ziyaretçi kullanıcılar ise sadece okuma (GET, HEAD, OPTIONS) yapabilir.
    """
    def has_permission(self, request, view):
        # 1. Okuma amaçlı güvenli istekler (GET, HEAD, OPTIONS) her zaman kabul edilir.
        if request.method in permissions.SAFE_METHODS:
            return True

        # 2. Yazma (POST, PUT, PATCH, DELETE) işlemleri için kullanıcının sisteme giriş yapmış 
        # ve kütüphane görevlisi (is_staff=True) olması gerekir.
        return bool(request.user and request.user.is_authenticated and request.user.is_staff)
