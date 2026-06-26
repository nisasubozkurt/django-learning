from django.urls import path, include
from rest_framework.routers import DefaultRouter
from API.views import KategoriViewSet, KitapViewSet

# ==========================================
# API ROUTING (Yönlendirme) ÖRNEĞİ
# ==========================================

# DefaultRouter; ViewSet sınıflarından CRUD url şablonlarını otomatik üretir.
# Örneğin:
# GET /api/kitaplar/ -> listeleme
# POST /api/kitaplar/ -> ekleme
# GET /api/kitaplar/<id>/ -> detay görüntüleme
# PUT /api/kitaplar/<id>/ -> güncelleme
# DELETE /api/kitaplar/<id>/ -> silme
# POST /api/kitaplar/<id>/odunc-al/ -> özel ödünç alma aksiyonu
router = DefaultRouter()
router.register(r'kategoriler', KategoriViewSet, basename='kategori')
router.register(r'kitaplar', KitapViewSet, basename='kitap')

urlpatterns = [
    # Router tarafından oluşturulan tüm URL'leri buraya dahil ediyoruz
    path('', include(router.urls)),
]
