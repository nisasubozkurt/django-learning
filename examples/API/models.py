from django.db import models

# ==========================================
# VERİTABANI MODELLERİ (Database Models)
# ==========================================

class Kategori(models.Model):
    """
    Kütüphanedeki kitapların kategorilerini temsil eder.
    Örn: Roman, Bilim Kurgu, Tarih, Yazılım vb.
    """
    isim = models.CharField(max_length=100, unique=True, verbose_name="Kategori Adı")

    def __str__(self):
        return self.isim

    class Meta:
        verbose_name = "Kategori"
        verbose_name_plural = "Kategoriler"


class Kitap(models.Model):
    """
    Kütüphanedeki kitapları temsil eder.
    Her kitabın bir kategorisi vardır (Kategori modeline ForeignKey ile bağlıdır).
    """
    baslik = models.CharField(max_length=200, verbose_name="Kitap Başlığı")
    yazar = models.CharField(max_length=150, verbose_name="Yazar Adı")
    isbn = models.CharField(max_length=13, unique=True, verbose_name="ISBN Numarası")
    sayfa_sayisi = models.PositiveIntegerField(verbose_name="Sayfa Sayısı")
    yayin_yili = models.PositiveIntegerField(verbose_name="Yayın Yılı")
    
    # ForeignKey İlişkisi: Bir kategoride birden fazla kitap olabilir.
    # on_delete=models.PROTECT -> Kategori silinmek istendiğinde, o kategoriye ait kitaplar varsa silinmesini engeller.
    kategori = models.ForeignKey(
        Kategori, 
        on_delete=models.PROTECT, 
        related_name="kitaplar", 
        verbose_name="Kategori"
    )
    
    stok = models.PositiveIntegerField(default=1, verbose_name="Stok Adeti")
    olusturulma_tarihi = models.DateTimeField(auto_now_add=True, verbose_name="Sisteme Eklenme Tarihi")

    def __str__(self):
        return f"{self.baslik} - {self.yazar}"

    class Meta:
        verbose_name = "Kitap"
        verbose_name_plural = "Kitaplar"
        ordering = ['-olusturulma_tarihi'] # En son eklenen kitap en başta listelenir


