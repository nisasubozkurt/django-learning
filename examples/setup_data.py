import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'examples.settings')
django.setup()

from django.contrib.auth.models import User
from API.models import Kategori, Kitap

# Superuser oluşturma
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print("Superuser 'admin' (şifre: admin123) oluşturuldu.")
else:
    print("Superuser zaten mevcut.")

Kitap.objects.all().delete() # Temizle

# Örnek Kategori ve Kitap verileri ekleme
k1, _ = Kategori.objects.get_or_create(isim='Roman')
k2, _ = Kategori.objects.get_or_create(isim='Bilim Kurgu')

Kitap.objects.create(
    baslik='Sefiller',
    yazar='Victor Hugo',
    isbn='9781234567890',
    kategori=k1,
    yayin_yili=1862,
    sayfa_sayisi=1462,
    stok=5
)
print("Sefiller kitabı eklendi.")

Kitap.objects.create(
    baslik='Dune',
    yazar='Frank Herbert',
    isbn='9780987654321',
    kategori=k2,
    yayin_yili=1965,
    sayfa_sayisi=412,
    stok=2
)
print("Dune kitabı eklendi.")
