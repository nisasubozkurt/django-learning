from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status

# ==========================================
# HATA YÖNETİMİ ÖRNEĞİ (Custom Exception Handling Example)
# ==========================================

def custom_exception_handler(exc, context):
    """
    API'de fırlatılan tüm istisnaları (exception) yakalayan ortak fonksiyon.
    Hata çıktılarını standart ve anlaşılır bir JSON yapısına dönüştürür.
    """
    # Önce DRF'in varsayılan hata yakalayıcısını çağırırız
    response = exception_handler(exc, context)

    # Eğer DRF bu hatayı tanıyorsa (APIException alt sınıfı ise)
    if response is not None:
        custom_data = {
            "durum": "hata",
            "hata_kodu": exc.__class__.__name__,
            "mesaj": "Bir API hatası oluştu.",
            "detaylar": response.data
        }
        
        # Eğer özel bir mesaj varsa veya ValidationError ise mesajı daha anlamlı hale getirebiliriz
        if isinstance(response.data, dict) and "detail" in response.data:
            custom_data["mesaj"] = response.data["detail"]
            # Eğer başka detay yoksa detaylar sözlüğünden çıkarabiliriz veya saklayabiliriz
            
        response.data = custom_data
    else:
        # Beklenmeyen 500 hatalarını (örn. kod içi Python hataları) düzgün bir JSON ile sararız.
        # Loglama yapmak veya hata takip araçlarına (Sentry vb.) göndermek için burası uygundur.
        return Response({
            "durum": "hata",
            "hata_kodu": "InternalServerError",
            "mesaj": "Sunucuda beklenmeyen bir hata oluştu. Lütfen sistem yöneticisiyle iletişime geçin.",
            "detaylar": str(exc)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    return response
