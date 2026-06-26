from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

# Yerel modüllerimiz
from API.models import Kategori, Kitap
from API.serializers import KategoriSerializer, KitapSerializer
from API.pagination import KitapPagination
from API.permissions import IsKutuphaneGorevlisiOrReadOnly

# ==========================================
# VIEW & VIEWSET ÖRNEKLERİ (Views and ViewSets)
# ==========================================

class KategoriViewSet(viewsets.ModelViewSet):
    """
    Kategori CRUD işlemlerini (Listeleme, Detay, Ekleme, Güncelleme, Silme)
    otomatik olarak sağlayan ModelViewSet sınıfı.
    """
    queryset = Kategori.objects.all()
    serializer_class = KategoriSerializer
    
    # Kimlik doğrulama varsayılan olarak settings.py'den alınır.
    # Ancak burada ezerek sadece kütüphane görevlisinin yazabilmesini, 
    # diğerlerinin sadece okuyabilmesini sağlıyoruz.
    permission_classes = [IsKutuphaneGorevlisiOrReadOnly]


class KitapViewSet(viewsets.ModelViewSet):
    """
    Kitap CRUD işlemlerini gerçekleştiren ModelViewSet sınıfı.
    Filtreleme, arama, sıralama ve sayfalama özelliklerini barındırır.
    """
    queryset = Kitap.objects.all()
    serializer_class = KitapSerializer
    
    # 1. YETKİLENDİRME (Custom Permission)
    # Kütüphane görevlisi dışında kimse kitap ekleyemez/silemez, ancak herkes okuyabilir.
    permission_classes = [IsKutuphaneGorevlisiOrReadOnly]
    
    # 2. ÖZELLEŞTİRİLMİŞ SAYFALAMA (Custom Pagination)
    # Kitapları listelerken sayfa_boyutu ve sayfa parametrelerini özelleştirdiğimiz pagination sınıfı.
    pagination_class = KitapPagination
    
    # 3. FİLTRELEME & ARAMA & SIRALAMA (Filtering, Searching, Ordering)
    filter_backends = [
        DjangoFilterBackend,            # Birebir eşleşme filtrelemesi için (django-filter)
        filters.SearchFilter,           # Metin bazlı arama için
        filters.OrderingFilter          # Sıralama için
    ]
    
    # Birebir eşleşme yapılacak alanlar
    # Örn: /api/kitaplar/?kategori=1&yayin_yili=2020
    filterset_fields = ['kategori', 'yayin_yili']
    
    # Metin araması yapılacak alanlar (icontains araması yapar)
    # Örn: /api/kitaplar/?search=Nutuk
    search_fields = ['baslik', 'yazar']
    
    # Kullanıcının sıralama yapabileceği alanlar
    # Örn: /api/kitaplar/?ordering=sayfa_sayisi (artan) veya /api/kitaplar/?ordering=-sayfa_sayisi (azalan)
    ordering_fields = ['sayfa_sayisi', 'yayin_yili', 'olusturulma_tarihi']
    
    # Varsayılan sıralama ölçütü
    ordering = ['-olusturulma_tarihi']

    # 4. ÖZEL AKSİYON ÖRNEĞİ (Custom Action Example)
    # detail=True -> /api/kitaplar/<id>/odunc-al/ şeklinde çalışır.
    # detail=False -> /api/kitaplar/aktif-kitaplar/ şeklinde çalışır.
    @action(detail=True, methods=['post'], url_path='odunc-al', permission_classes=[IsAuthenticated])
    def odunc_al(self, request, pk=None):
        """
        Giriş yapmış herhangi bir üyenin kütüphaneden kitap ödünç almasını sağlar.
        İşlem başarılı olursa stok miktarını 1 azaltır.
        """
        kitap = self.get_object()
        
        if kitap.stok <= 0:
            # custom_exception_handler tarafından yakalanacak veya direkt dönecek hata
            return Response(
                {
                    "durum": "hata", 
                    "mesaj": "Kitap stokta bulunmamaktadır!"
                }, 
                status=status.HTTP_400_BAD_REQUEST
            )
            
        kitap.stok -= 1
        kitap.save()
        
        return Response(
            {
                "durum": "basarili",
                "mesaj": f"'{kitap.baslik}' kitabı başarıyla ödünç alındı.",
                "kalan_stok": kitap.stok
            },
            status=status.HTTP_200_OK
        )