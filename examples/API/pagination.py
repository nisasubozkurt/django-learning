from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

# ==========================================
# SAYFALAMA ÖRNEĞİ (Pagination Example)
# ==========================================

class KitapPagination(PageNumberPagination):
    """
    Kitap listeleme API'si için özelleştirilmiş sayfalama sınıfı.
    Bu sınıf sayesinde veriler parça parça (sayfa sayfa) yüklenir.
    """
    # Varsayılan olarak her sayfada kaç adet veri gösterileceği
    page_size = 5
    
    # İstemcinin sorgu parametresiyle (query parameter) sayfa boyutunu belirlemesini sağlar.
    # Örn: /api/books/?sayfa_boyutu=10
    page_size_query_param = 'sayfa_boyutu'
    
    # İstemcinin hangi sayfayı istediğini belirttiği parametre adı.
    # Örn: /api/books/?sayfa=2
    page_query_param = 'sayfa'
    
    # Bir sayfada en fazla kaç veri gösterilebileceğinin üst sınırı.
    # İstemci sayfa_boyutu=1000 gönderse bile en fazla 50 veri döner.
    max_page_size = 50

    def get_paginated_response(self, data):
        """
        API çıktısını (response) özelleştirerek ek meta veriler ekleriz.
        """
        return Response({
            'sayfalama_bilgisi': {
                'toplam_kayit': self.page.paginator.count,
                'toplam_sayfa': self.page.paginator.num_pages,
                'aktif_sayfa': self.page.number,
                'sonraki_sayfa_url': self.get_next_link(),
                'onceki_sayfa_url': self.get_previous_link(),
            },
            'sonuclar': data
        })
