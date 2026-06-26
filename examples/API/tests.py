from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from API.models import Kategori, Kitap

# ==========================================
# DJANGO TEST ÖRNEĞİ (APITestCase Example)
# ==========================================

class KutuphaneAPITests(APITestCase):
    """
    Kütüphane API'sinin tüm bileşenlerini (serializers, views, pagination,
    authentication, validation, custom exception) test eden test sınıfı.
    """

    def setUp(self):
        # Test veritabanı için kategoriler ve kitaplar oluşturuyoruz
        self.kategori_roman = Kategori.objects.create(isim="Roman")
        self.kategori_bilim = Kategori.objects.create(isim="Bilim")
        
        self.kitap1 = Kitap.objects.create(
            baslik="Suç ve Ceza",
            yazar="Dostoyevski",
            isbn="1234567890123",
            sayfa_sayisi=680,
            yayin_yili=1866,
            kategori=self.kategori_roman,
            stok=5
        )
        
        # Test kullanıcıları oluşturuyoruz (Biri normal üye, diğeri kütüphane görevlisi/personel)
        self.normal_uye = User.objects.create_user(username="ahmet", password="password123")
        
        self.gorevli_kullanici = User.objects.create_user(
            username="gorevli_veli", 
            password="password123", 
            is_staff=True # Kütüphane görevlisi izni
        )

        # URL endpoint yolları
        self.kitap_list_url = reverse('kitap-list')
        self.kategori_list_url = reverse('kategori-list')

    # 1. KİMLİK DOĞRULAMA & YETKİLENDİRME TESTLERİ (Authentication & Permissions Tests)
    def test_ziyaretci_kitap_listesini_gorebilir(self):
        """
        Giriş yapmamış bir ziyaretçinin (anonim) kitap listesini okuyabilmesi gerekir (IsAuthenticatedOrReadOnly).
        """
        response = self.client.get(self.kitap_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_ziyaretci_kitap_ekleyemez(self):
        """
        Giriş yapmamış bir ziyaretçinin kitap ekleme izni olmamalıdır (403 veya 401).
        """
        data = {
            "baslik": "Yeni Kitap",
            "yazar": "Yeni Yazar",
            "isbn": "9876543210123",
            "sayfa_sayisi": 300,
            "yayin_yili": 2020,
            "kategori": self.kategori_roman.id
        }
        response = self.client.post(self.kitap_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_normal_uye_kitap_ekleyemez(self):
        """
        Giriş yapmış fakat staff (görevli) olmayan normal bir üye kitap eklemeye çalıştığında 
        has_permission engeline takılıp 403 Forbidden almalıdır (IsKutuphaneGorevlisiOrReadOnly).
        """
        self.client.force_authenticate(user=self.normal_uye)
        data = {
            "baslik": "Yeni Kitap",
            "yazar": "Yeni Yazar",
            "isbn": "9876543210123",
            "sayfa_sayisi": 300,
            "yayin_yili": 2020,
            "kategori": self.kategori_roman.id
        }
        response = self.client.post(self.kitap_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_gorevli_kitap_ekleyebilir(self):
        """
        Giriş yapmış ve is_staff=True olan görevli kullanıcı başarıyla kitap ekleyebilmelidir.
        """
        self.client.force_authenticate(user=self.gorevli_kullanici)
        data = {
            "baslik": "Nutuk",
            "yazar": "Mustafa Kemal Atatürk",
            "isbn": "9789751601234",
            "sayfa_sayisi": 600,
            "yayin_yili": 1927,
            "kategori": self.kategori_roman.id
        }
        response = self.client.post(self.kitap_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Kitap.objects.filter(baslik="Nutuk").count(), 1)

    # 2. DOĞRULAMA TESTLERİ (Validation Tests)
    def test_sayfa_sayisi_sifirdan_buyuk_olmali_validation(self):
        """
        Sayfa sayısı <= 0 olduğunda serializer validation_error fırlatmalıdır.
        """
        self.client.force_authenticate(user=self.gorevli_kullanici)
        data = {
            "baslik": "Hatalı Kitap",
            "yazar": "Yazar",
            "isbn": "1111111111111",
            "sayfa_sayisi": -5,  # Hatalı değer
            "yayin_yili": 2010,
            "kategori": self.kategori_roman.id
        }
        response = self.client.post(self.kitap_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        # Custom Exception formatımızda detaylar altından hatayı teyit ediyoruz
        self.assertIn("sayfa_sayisi", response.data["detaylar"])

    def test_isbn_format_validation(self):
        """
        ISBN numarası 13 karakterden farklı veya harf içerirse validation_error vermelidir.
        """
        self.client.force_authenticate(user=self.gorevli_kullanici)
        data = {
            "baslik": "Hatalı ISBN'li Kitap",
            "yazar": "Yazar",
            "isbn": "123-hatali-isbn",  # Hatalı değer
            "sayfa_sayisi": 150,
            "yayin_yili": 2010,
            "kategori": self.kategori_roman.id
        }
        response = self.client.post(self.kitap_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("isbn", response.data["detaylar"])

    def test_yayin_yili_limitleri_validation(self):
        """
        Yayın yılı gelecekteki bir tarih veya 1440 öncesi olduğunda nesne düzeyinde validation vermeli.
        """
        self.client.force_authenticate(user=self.gorevli_kullanici)
        
        # Gelecek yıl hatası
        data = {
            "baslik": "Gelecek Zaman",
            "yazar": "Gezgin",
            "isbn": "9999999999999",
            "sayfa_sayisi": 250,
            "yayin_yili": 2050,  # Gelecek yıl
            "kategori": self.kategori_roman.id
        }
        response = self.client.post(self.kitap_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    # 3. SAYFALAMA TESTİ (Pagination Test)
    def test_ozellestirilmis_sayfalama_yapisi(self):
        """
        Sistemimizin get_paginated_response ile özelleştirilmiş 'sayfalama_bilgisi' 
        ve 'sonuclar' anahtarlarını içerdiğini doğrular.
        """
        response = self.client.get(self.kitap_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Custom pagination anahtarlarını kontrol ediyoruz
        self.assertIn("sayfalama_bilgisi", response.data)
        self.assertIn("sonuclar", response.data)
        self.assertEqual(response.data["sayfalama_bilgisi"]["toplam_kayit"], 1)

    # 4. ÖZEL AKSİYON TESTİ (Custom Action Test)
    def test_uye_kitap_odunc_alabilir(self):
        """
        Giriş yapmış bir normal üye odunc-al endpoint'ine POST isteği atarak kitap ödünç alabilir.
        Bu işlem stok miktarını 1 azaltmalıdır.
        """
        self.client.force_authenticate(user=self.normal_uye)
        odunc_al_url = reverse('kitap-odunc-al', kwargs={'pk': self.kitap1.id})
        
        # Önceki stok 5 idi
        response = self.client.post(odunc_al_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["durum"], "basarili")
        
        # Stok durumunu veritabanından tazeleyip kontrol ediyoruz
        self.kitap1.refresh_from_db()
        self.assertEqual(self.kitap1.stok, 4)

    # 5. HATA YÖNETİMİ TESTİ (Custom Exception Handling Test)
    def test_gecersiz_endpoint_hata_yapisi(self):
        """
        Olmayan bir kitaba (örneğin id=999) ödünç alma isteği atıldığında fırlatılan 404 hatasının 
        custom_exception_handler tarafından yakalanıp özel formatımızda dönmesini kontrol eder.
        """
        self.client.force_authenticate(user=self.normal_uye)
        gecersiz_url = reverse('kitap-odunc-al', kwargs={'pk': 999})
        response = self.client.post(gecersiz_url)
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        # Ortak hata şemamızı kontrol ediyoruz
        self.assertEqual(response.data["durum"], "hata")
        self.assertEqual(response.data["hata_kodu"], "Http404")
        self.assertIn("mesaj", response.data)
