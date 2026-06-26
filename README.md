# 📚 TAM KAPSAMLI KÜTÜPHANE API SUNUM VE CANLI DEMO REHBERİ

Bu belge, proje savunmanızda veya jüri/izleyici karşısında yapacağınız sunumun **tam bir senaryosudur.** İki ana bölümden oluşur:
1. **Slayt Senaryosu:** Slaytlarınıza kopyalayıp yapıştıracağınız kodlar ve ekranda o kodu gösterirken kuracağınız cümleler.
2. **Canlı Demo Senaryosu:** Sunumunuz bittikten sonra ekranınızı paylaşıp projenin çalıştığını Swagger ve Postman üzerinden adım adım nasıl kanıtlayacağınız.

---

# BÖLÜM 1: SLAYTLAR İÇİN KODLAR VE KONUŞMA METİNLERİ

Sunumunuzu hazırlarken aşağıdaki her bir başlığı ayrı bir slayt yapabilirsiniz. Kod bloklarını kopyalayıp slayta yapıştırın, hemen altındaki "Sahnede Ne Anlatılacak?" bölümünü de kendi notlarınız olarak kullanın.

## Slayt 1: API Yönlendirme (URL Routing)
**Slayt Başlığı:** Django REST Framework ile Otomatik Yönlendirme (Routing)
**Slayta Kopyalanacak Kod:**
```python
from rest_framework.routers import DefaultRouter
from API.views import KategoriViewSet, KitapViewSet
from django.urls import path, include

# DefaultRouter; ViewSet sınıflarından CRUD url şablonlarını otomatik üretir.
router = DefaultRouter()
router.register(r'kategoriler', KategoriViewSet, basename='kategori')
router.register(r'kitaplar', KitapViewSet, basename='kitap')

urlpatterns = [
    # Router tarafından oluşturulan tüm URL'leri buraya dahil ediyoruz
    path('', include(router.urls)),
]
```
🎙️ **Sahnede Ne Anlatılacak:**
> "Değerli hocalarım/arkadaşlarım, projemizin başlangıç noktasında klasik URL tanımlamalarından kaçındık. Klasik sistemde her bir işlem (Listeleme, Detay, Ekleme, Güncelleme, Silme) için ayrı ayrı URL yazmak gerekirken, biz DRF'in (Django REST Framework) sunduğu `DefaultRouter` yapısını kullandık. Gördüğünüz gibi sadece iki satırlık `router.register` koduyla hem kategoriler hem de kitaplar için tüm RESTful endpoint'leri (uç noktaları) arka planda otomatik olarak oluşturmuş olduk. Bu bize inanılmaz bir hız ve temiz bir kod mimarisi sağladı."

---

## Slayt 2: Serializers (Veri Dönüştürme ve Kapsülleme)
**Slayt Başlığı:** ModelSerializer ile Veri Dönüştürme
**Slayta Kopyalanacak Kod:**
```python
class KitapSerializer(serializers.ModelSerializer):
    # Kategori detaylarını GET işlemlerinde göstermek için ilişkili alan
    kategori_detay = KategoriSerializer(source='kategori', read_only=True)

    class Meta:
        model = Kitap
        fields = [
            'id', 'baslik', 'yazar', 'isbn', 
            'sayfa_sayisi', 'yayin_yili', 'kategori', 
            'kategori_detay', 'stok', 'olusturulma_tarihi'
        ]
        # olusturulma_tarihi kullanıcının değiştirmemesi için sadece okunabilir
        read_only_fields = ['olusturulma_tarihi']
```
🎙️ **Sahnede Ne Anlatılacak:**
> "Veritabanındaki modellerimizi API'nin anlayabileceği bir dil olan JSON formatına çevirmek için `ModelSerializer` sınıfını kullandık. Sadece çevirmekle kalmadık, verinin kontrolünü de elimize aldık. Örneğin dışarıya hangi alanların açılacağını `fields` ile belirlerken, kayıt tarihi gibi kritik verilerin kullanıcılar tarafından değiştirilememesi için `read_only_fields` özelliğini kullandık. Ayrıca, `kategori_detay` gibi ilişkisel (Nested) alanlar yaratarak istemciye (Front-end'e) daha zengin bir JSON verisi sunuyoruz."

---

## Slayt 3: Views & ViewSets (İş Mantığı Kontrolcüleri)
**Slayt Başlığı:** ModelViewSet ile Hızlı CRUD Operasyonları
**Slayta Kopyalanacak Kod:**
```python
from rest_framework import viewsets
from API.models import Kitap
from API.serializers import KitapSerializer

class KitapViewSet(viewsets.ModelViewSet):
    """
    Kitap CRUD işlemlerini gerçekleştiren ModelViewSet sınıfı.
    Filtreleme, arama, sıralama ve sayfalama özelliklerini barındırır.
    """
    queryset = Kitap.objects.all()
    serializer_class = KitapSerializer
    permission_classes = [IsKutuphaneGorevlisiOrReadOnly]
```
🎙️ **Sahnede Ne Anlatılacak:**
> "İş mantığımızı (Business Logic) Views (Kontrolcüler) katmanında kurguladık. Normal şartlarda API geliştirmede GET, POST, PUT ve DELETE istekleri için uzun uzun ayrı fonksiyonlar yazılır. Biz DRF'in zirve noktası olan `ModelViewSet` yapısını kullanarak, sadece veritabanı sorgusunu (`queryset`) ve kullanacağımız dönüştürücüyü (`serializer_class`) belirterek tüm veritabanı operasyonlarını API'mize bağladık. Hem kod satır sayısını azalttık hem de standartlara tam uyum sağladık."

---

## Slayt 4: Doğrulama (Validation) Mimarisi
**Slayt Başlığı:** API Veri Doğrulama (Validation) Yöntemlerimiz
**Slayta Kopyalanacak Kod:**
```python
# 1. ALAN DÜZEYİNDE DOĞRULAMA (Field-level Validation)
def validate_sayfa_sayisi(self, value):
    if value <= 0:
        raise serializers.ValidationError("Sayfa sayısı 0'dan büyük olmalıdır.")
    return value

# 2. NESNE DÜZEYİNDE DOĞRULAMA (Object-level Validation)
def validate(self, attrs):
    yayin_yili = attrs.get('yayin_yili')
    current_year = datetime.now().year

    if yayin_yili:
        if yayin_yili < 1440:
            raise serializers.ValidationError(
                {"yayin_yili": "Yayın yılı matbaanın icadı olan 1440'tan küçük olamaz."}
            )
        if yayin_yili > current_year:
            raise serializers.ValidationError(
                {"yayin_yili": f"Yayın yılı gelecekteki bir yıl olamaz."}
            )
    return attrs
```
🎙️ **Sahnede Ne Anlatılacak:**
> "API'mizi hatalı veya kötü niyetli verilere karşı korumak için doğrulama kuralları (Validation) ekledik. İki farklı seviyede doğrulama yaptık. Birincisi **Alan Düzeyinde (Field-level)**: sayfa sayısının 0'dan büyük olmasını zorunlu kıldık. İkincisi ise **Nesne Düzeyinde (Object-level)**: Sistem mantığımıza göre bir kitabın yayın yılı, matbaanın icadı olan 1440 yılından eski veya henüz yaşanmamış gelecekteki bir tarih olamaz dedik ve sistemimizi güvenceye aldık."

---

## Slayt 5: Özelleştirilmiş Sayfalama (Pagination)
**Slayt Başlığı:** Özelleştirilmiş API Sayfalama Yapısı
**Slayta Kopyalanacak Kod:**
```python
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

class KitapPagination(PageNumberPagination):
    page_size = 5 # Her sayfada kaç kitap gösterilecek
    
    # Standart İngilizce JSON yapısını ezip Türkçe ve daha detaylı bir yapı kurduk
    def get_paginated_response(self, data):
        return Response({
            'sayfalama_bilgisi': {
                'toplam_kayit': self.page.paginator.count,
                'mevcut_sayfa': self.page.number,
                'toplam_sayfa': self.page.paginator.num_pages,
            },
            'sonuclar': data
        })
```
🎙️ **Sahnede Ne Anlatılacak:**
> "Kütüphanemizde binlerce kitap olabileceği için istemcinin (Front-end'in) tüm veriyi aynı anda çekip sistemi yormasını engellemek adına Sayfalama (Pagination) kullandık. DRF'in varsayılan ayarlarını olduğu gibi kabul etmeyip `PageNumberPagination` sınıfını ezerek (Override ederek) Türkçe, daha anlaşılır ve kendi belirlediğimiz bir veri modeli formatına soktuk."

---

## Slayt 6: Filtreleme, Arama ve Sıralama (Filtering)
**Slayt Başlığı:** Django Filter Backend ile Veri Arama Katmanı
**Slayta Kopyalanacak Kod:**
```python
    # API/views.py içindeki KitapViewSet
    filter_backends = [
        DjangoFilterBackend,            # Birebir eşleşme filtrelemesi için
        filters.SearchFilter,           # Metin bazlı arama için
        filters.OrderingFilter          # Sıralama için
    ]
    
    filterset_fields = ['kategori', 'yayin_yili']
    search_fields = ['baslik', 'yazar']
    ordering_fields = ['sayfa_sayisi', 'yayin_yili']
    ordering = ['-olusturulma_tarihi'] # Varsayılan sıralama
```
🎙️ **Sahnede Ne Anlatılacak:**
> "Kullanıcı deneyimini artırmak için API'mize filtreleme mekanizması ekledik. `DjangoFilterBackend` entegrasyonu sayesinde kullanıcılar örneğin `?kategori=1` diyerek nokta atışı filtreleme yapabiliyor, `?search=Victor` diyerek yazar adına göre kelime araması gerçekleştirebiliyor veya sayfa sayısına göre artan/azalan sıralama yapabiliyorlar."

---

## Slayt 7: Kimlik Doğrulama ve Yetki (Authentication & Permissions)
**Slayt Başlığı:** Güvenlik ve Özel Yetkilendirme Sınıfı
**Slayta Kopyalanacak Kod:**
```python
# API/permissions.py
from rest_framework import permissions

class IsKutuphaneGorevlisiOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        # GET, HEAD veya OPTIONS gibi güvenli okuma isteklerine herkes izinlidir.
        if request.method in permissions.SAFE_METHODS:
            return True
        # POST, PUT, DELETE isteklerinde ise kullanıcının görevli(staff) olması zorunludur.
        return bool(request.user and request.user.is_staff)
```
🎙️ **Sahnede Ne Anlatılacak:**
> "API güvenliğimizin kalbi Yetkilendirme (Permissions) mekanizmasıdır. Sadece hazır sınıfları kullanmadık, kendi özel izin sınıfımızı (`IsKutuphaneGorevlisiOrReadOnly`) oluşturduk. Kuralımız net: Herkes kütüphaneye girip kitapları okuyabilir (GET isteği atabilir), ancak sisteme yeni bir kitap eklemek, silmek veya güncellemek için kullanıcının mutlaka giriş yapmış olması ve 'Kütüphane Görevlisi' (Staff) yetkisine sahip olması gerekir."

---

## Slayt 8: Özel Aksiyonlar (Custom Actions)
**Slayt Başlığı:** CRUD Dışındaki Özel İş Süreçleri Tasarımı
**Slayta Kopyalanacak Kod:**
```python
    @action(detail=True, methods=['post'], url_path='odunc-al', permission_classes=[IsAuthenticated])
    def odunc_al(self, request, pk=None):
        kitap = self.get_object()
        
        if kitap.stok <= 0:
            return Response({"durum": "hata", "mesaj": "Kitap stokta bulunmamaktadır!"}, status=400)
            
        kitap.stok -= 1
        kitap.save()
        
        return Response({"durum": "basarili", "mesaj": "Kitap ödünç alındı."}, status=200)
```
🎙️ **Sahnede Ne Anlatılacak:**
> "API'ler sadece veritabanına kayıt ekleyip çıkaran düz yapılar değildir, projenin iş mantığını barındırırlar. DRF'in `@action` dekoratörünü kullanarak kendimize özel bir endpoint (uç nokta) tasarladık: `/api/kitaplar/{id}/odunc-al/`. Bu adrese POST isteği atıldığında, sistem kitabı buluyor, stok miktarını kontrol ediyor, stok varsa 1 düşürüp veritabanını güncelleyerek işlemi tamamlıyor."

---

## Slayt 9: Özel Hata Yönetimi (Exception Handling)
**Slayt Başlığı:** Merkezi (Global) JSON Hata Yönetimi
**Slayta Kopyalanacak Kod:**
```python
# API/exceptions.py
def custom_exception_handler(exc, context):
    # Öncelikle DRF'in varsayılan hata yakalayıcısını çağırıyoruz
    response = exception_handler(exc, context)

    if response is not None:
        # Django'nun klasik hata mesajını ezip, kurumsal standartlarda JSON formatlıyoruz
        custom_response_data = {
            "durum": "hata",
            "hata_kodu": exc.__class__.__name__,
            "mesaj": "İşlem sırasında bir hata oluştu.",
            "detaylar": response.data
        }
        response.data = custom_response_data

    return response
```
🎙️ **Sahnede Ne Anlatılacak:**
> "Büyük yazılım projelerinde hataların istemciye (Front-end'e) standart bir yapıda dönmesi gerekir. Bir sayfa bulunamadığında farklı, doğrulama hatasında farklı bir JSON yapısı dönerse projeyi bağlayan ekip zorlanır. Biz `custom_exception_handler` yazarak ve bunu `settings.py` içinde global olarak tanımlayarak, sistemde fırlatılan tüm hataları (404, 400 vb.) yakaladık ve her seferinde aynı yapıda `{"durum": "hata", "hata_kodu": ...}` JSON objesi olarak dönmesini sağladık."

---

## Slayt 10: Otomatik Testler (Unit Tests)
**Slayt Başlığı:** Django APITestCase ile Sistem Güvenilirliği
**Slayta Kopyalanacak Kod:**
```python
# API/tests.py
class KutuphaneAPITests(APITestCase):
    def test_sayfa_sayisi_sifirdan_buyuk_olmali_validation(self):
        # Admin kullanıcısı ile giriş yapıyoruz
        self.client.force_authenticate(user=self.gorevli_kullanici)
        
        data = {
            "baslik": "Hatalı Kitap", "yazar": "Yazar", "isbn": "1111111111111",
            "sayfa_sayisi": -5,  # Hatalı/Negatif değer
            "yayin_yili": 2010, "kategori": self.kategori_roman.id
        }
        
        # Sistemi test etmek için POST isteği simüle ediyoruz
        response = self.client.post(self.kitap_list_url, data, format='json')
        
        # Testin başarılı sayılması için sistemin 400 (Bad Request) dönmesini bekliyoruz
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("sayfa_sayisi", response.data["detaylar"])
```
🎙️ **Sahnede Ne Anlatılacak:**
> "Yazdığımız kodların zamanla veya eklemelerle bozulmaması çok önemlidir. Bu nedenle `APITestCase` sınıfıyla projenin tüm durumları için otomatik testler yazdık. Örneğin yukarıdaki kodda, sisteme yapay olarak -5 sayfa sayılı bir veri gönderiyoruz ve sistemimizin bunu yakalayıp 400 Hata Kodu döndüğünü otomatik olarak teyit ediyoruz. Şu an projemizde toplam 10 adet test var ve tamamı %100 başarılı geçiyor."

---
---

# BÖLÜM 2: CANLI DEMO - JÜRİ KARŞISINDA TEST ETMEYE BAŞLAMAK

Slaytlar bittikten sonra "Şimdi isterseniz projemizin gerçekte nasıl çalıştığını birlikte test edelim" diyebilirsiniz.
**Ön Koşul:** Sahnede testi başlatmadan önce mutlaka VS Code veya terminalinizden şu komutun çalıştığından emin olun:
```bash
python manage.py runserver
```

Demoyu iki platform üzerinden gösterebilirsiniz. İkisini birden veya tercih ettiğiniz birini seçebilirsiniz.

## SEÇENEK A: Swagger Üzerinden Demo (Görselliği yüksek, tavsiye edilir)

1. Tarayıcınızı açın ve projeye entegre ettiğiniz Swagger arayüzüne girin:
   👉 **URL:** `http://127.0.0.1:8000/api/schema/swagger-ui/`
2. Ekranda projenizin adını ("Kütüphane Yönetim Sistemi API Portalı") ve uç noktalarını göreceksiniz.

**Test 1: Normal Ziyaretçi Olarak Kitapları Görmek**
1. **GET /api/kitaplar/** çubuğuna tıklayıp genişletin.
2. Sağdaki **Try it out** butonuna basın.
3. Alttaki dev mavi **Execute** butonuna basın.
4. "Gördüğünüz gibi sisteme henüz giriş yapmadım ama kitap listesini çekebiliyorum" diyerek Sefiller ve Dune kitaplarını gösterin.

**Test 2: Validation (Doğrulama) Hatasını Göstermek**
1. Sayfayı hafif aşağı kaydırıp bu kez **POST /api/kitaplar/** çubuğunu açın.
2. **Try it out** deyin ve Request Body (JSON) kısmını silip tamamen şunu yapıştırın:
```json
{
    "baslik": "Zaman Makinesi",
    "yazar": "H.G. Wells",
    "isbn": "9781234567890",
    "sayfa_sayisi": -10,
    "yayin_yili": 2050,
    "kategori": 1
}
```
3. "Şimdi hatalı verilerle, gelecekte yazılmış ve -10 sayfası olan bir kitap eklemeye çalışacağım" diyerek **Execute**'a basın.
4. Çıkan sonucu gösterin: Önce sistem yetkiniz olmadığı için `401 Unauthorized` verecektir.
5. "Gördüğünüz gibi sistem izin vermedi. Şimdi giriş yapalım" deyin.

**Test 3: Sisteme Yönetici Olarak Giriş Yapmak**
1. Sayfanın en üstüne çıkın ve sağdaki kilit ikonlu **Authorize** butonuna tıklayın. (Veya `POST /api/auth/token/` kullanarak token yaratabilirsiniz, ancak Authorize butonu Swagger'da yeterlidir.)
2. Username yerine `admin`, Password yerine `admin123` yazın ve onayla deyin.

**Test 4: Tekrar Hatalı Veri Yollamak**
1. Geri dönüp az önceki hatalı JSON'u tekrar **Execute** yapın.
2. Bu sefer 401 hatası yerine sizin yazdığınız hatanın geldiğini ekranda gösterin: `{"durum": "hata", "detaylar": {"sayfa_sayisi": ["Sayfa sayısı 0'dan büyük olmalıdır."], "yayin_yili": ["Yayın yılı gelecekteki bir yıl olamaz."]}}`
3. "İşte yazdığımız Object ve Field validation'lar burada devreye girip veri tabanını çöpten korudu." diyebilirsiniz.

---

## SEÇENEK B: POSTMAN Üzerinden Kapsamlı Demo (Çok Profesyonel)

Postman programını açıp adım adım şunları yapın:

### 1. Adım: Herkesin Veri Okuyabilmesi (GET İsteği)
* **Method:** `GET`
* **URL:** `http://127.0.0.1:8000/api/kitaplar/`
* **Headers:** (Boş bırakın, Auth sekmesinde No Auth seçili olsun)
* **Body:** (Boş)
* **Mavi SEND butonuna basın.**
* Alt ekranda `Status: 200 OK` belirecek ve *Sefiller*, *Dune* kitaplarının listesi JSON olarak gelecektir. "Şu an herhangi bir şifremiz yok ama public datayı görebiliyoruz" diyin.

### 2. Adım: Yetkisiz Birinin Kitap Eklemeye Çalışması (Güvenlik Kontrolü)
* **Method:** `POST`
* **URL:** `http://127.0.0.1:8000/api/kitaplar/`
* **Auth Sekmesi:** No Auth
* **Body Sekmesi:** `raw` ve `JSON` seçili olsun.
* İçeriğe şunu yapıştırın:
  ```json
  {
      "baslik": "Yeni Bir Kitap",
      "yazar": "Ahmet Yazar",
      "isbn": "9998887776665",
      "sayfa_sayisi": 300,
      "yayin_yili": 2021,
      "kategori": 1
  }
  ```
* **SEND butonuna basın.**
* Beklenen sonuç: `Status: 401 Unauthorized`. Ekranda "Kimlik doğrulama bilgileri sağlanmadı." mesajı dönecektir. "İşte yazdığımız `IsKutuphaneGorevlisiOrReadOnly` izni burada devreye girdi ve dışarıdan müdahaleyi engelledi" diyin.

### 3. Adım: Giriş Yapıp Token Alma (Authentication Süreci)
* Sol taraftan **Yeni Bir Sekme (+)** açın.
* **Method:** `POST`
* **URL:** `http://127.0.0.1:8000/api/auth/token/`
* **Body Sekmesi:** `raw` ve `JSON` seçili olsun.
* İçeriğe şunu yapıştırın:
  ```json
  {
      "username": "admin",
      "password": "admin123"
  }
  ```
* **SEND butonuna basın.**
* Beklenen sonuç: `Status: 200 OK` ve alt kısımda şöyle bir yanıt gelecek: `{"token": "abcd1234efgh5678"}`.
* "İşte bu sistemimizin bize atadığı kimlik kartımız (Token). Bunu kopyalıyorum." deyin ve token değerini seçip `Ctrl+C` ile kopyalayın.

### 4. Adım: Token ile Başarılı Bir Şekilde Kitap Eklemek
* **Adım 2**'de kullandığınız sekmesine geri dönün (POST kitap ekleme sekmesi).
* **Headers** sekmesine geçiş yapın. (Veya Authorization sekmesinden API Key / Token seçebilirsiniz). Biz Headers üzerinden gidelim:
* `Key` sütununa: **Authorization** yazın.
* `Value` sütununa: **Token abcd1234efgh5678** yazın. *(Not: Token kelimesi ile yapıştırdığınız kod arasında bir boşluk olmalı!)*
* **SEND butonuna basın.**
* Beklenen sonuç: `Status: 201 Created` ve kitabın başarıyla eklendiğine dair bilgiler ekrana gelir.
* "Gördüğünüz gibi token'ımızla (kimliğimizle) giriş yaptık ve sistem yetkili olduğumuzu anlayıp kitabın veritabanına kaydını gerçekleştirdi." diyerek şovunuzu tamamlayın.

### 5. Adım (Opsiyonel): Validation (Doğrulama) Hatasını Kanıtlamak
* Aynı eklemede `sayfa_sayisi` değerini `-100` yapın ve tekrar **SEND** butonuna basın.
* Beklenen sonuç: `Status: 400 Bad Request` ve detaylarda "Sayfa sayısı 0'dan büyük olmalıdır" yazacaktır. "Yazdığımız validation mekanizması her daim devrede" diyebilirsiniz.

Tebrikler, bu yönergelerle harika bir sunum gerçekleştireceksiniz! Başarılar. 🌟
