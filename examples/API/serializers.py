from datetime import datetime
from rest_framework import serializers
from API.models import Kategori, Kitap

# ==========================================
# SERIALIZER & VALIDATION ÖRNEKLERİ
# ==========================================

class KategoriSerializer(serializers.ModelSerializer):
    """
    Kategori modelinin API formatına dönüştürülmesini sağlar.
    """
    class Meta:
        model = Kategori
        fields = '__all__'  # Tüm alanları dahil et (id, isim)


class KitapSerializer(serializers.ModelSerializer):
    """
    Kitap modelinin API formatına dönüştürülmesini ve gelen verilerin doğrulanmasını (validation) sağlar.
    """
    
    # Kategori detaylarını sadece okuma işlemlerinde (GET) göstermek için ilişkili alan.
    # write_only=True yaparak kaydederken sadece id kabul etmesini sağlarız.
    kategori_detay = KategoriSerializer(source='kategori', read_only=True)

    class Meta:
        model = Kitap
        fields = [
            'id', 'baslik', 'yazar', 'isbn', 
            'sayfa_sayisi', 'yayin_yili', 'kategori', 
            'kategori_detay', 'stok', 'olusturulma_tarihi'
        ]
        # olusturulma_tarihi alanını sadece okunabilir yaparız, kullanıcı post edemez.
        read_only_fields = ['olusturulma_tarihi']

    # 1. ALAN DÜZEYİNDE DOĞRULAMA (Field-level Validation)
    # validate_<field_name> formatında tanımlanır.
    def validate_sayfa_sayisi(self, value):
        """
        Sayfa sayısının sıfır veya negatif olmasını engeller.
        """
        if value <= 0:
            raise serializers.ValidationError("Sayfa sayısı 0'dan büyük olmalıdır.")
        return value

    def validate_isbn(self, value):
        """
        ISBN numarasının tam olarak 13 karakterden oluşup oluşmadığını 
        ve sadece rakamlardan oluştuğunu kontrol eder.
        """
        # Sadece rakamları ayıkla
        cleaned_isbn = "".join(filter(str.isdigit, value))
        if len(cleaned_isbn) != 13:
            raise serializers.ValidationError("ISBN numarası tam olarak 13 haneli rakam olmalıdır.")
        return cleaned_isbn

    # 2. NESNE DÜZEYİNDE DOĞRULAMA (Object-level Validation)
    # validate(self, data) formatında tanımlanır. Birden fazla alanı birbiriyle kıyaslamak için kullanılır.
    def validate(self, attrs):
        """
        Kitabın yayın yılını kontrol eder. Yayın yılı gelecekteki bir tarih 
        veya matbaanın icadından (1440) önceki bir tarih olamaz.
        """
        yayin_yili = attrs.get('yayin_yili')
        current_year = datetime.now().year

        if yayin_yili:
            if yayin_yili < 1440:
                raise serializers.ValidationError(
                    {"yayin_yili": "Yayın yılı matbaanın icat edildiği 1440 yılından küçük olamaz."}
                )
            if yayin_yili > current_year:
                raise serializers.ValidationError(
                    {"yayin_yili": f"Yayın yılı gelecekteki bir yıl ({current_year}'den büyük) olamaz."}
                )

        return attrs