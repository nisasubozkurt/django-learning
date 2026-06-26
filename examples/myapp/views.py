from django.http import HttpResponse, HttpResponseNotFound, HttpResponseRedirect
from django.shortcuts import redirect, render
from django.urls import reverse

#http://127.0.0.1:8000

data = {
    "telefon":'telefon kategorisindeki ürünler',
    "bilgisayar":'bilgisayar kategorisindeki ürünler',
    "elektronik": 'elektronik kategorisindeki ürünler'
}

def index(request):
    list_items = ""
    category_list = list(data.keys())

    for category in category_list:
        redirect_path = reverse("products_by_category",args=[category])
        list_items += f"<li><a href=\"{redirect_path}\">{category}</a></li>"
    
    html = f"<ul>{list_items}</ul>"
    #return HttpResponse(html)
    return render(request, 'myapp/index.html')

def getProductsByCategoryId(request,category_id):
    category_list = list(data.keys())
    if category_id > len(category_list):
        return HttpResponseNotFound("yanlış kategori seçimi")
    category_name = category_list[category_id-1]
    redirect_path = reverse("products_by_category",args=[category_name])
    return redirect(redirect_path)

"""
def getProductsByCategoryId(request, category_Id):
    category_text = None
    if category_Id == 1:
        category_text = 'bilgisayar'
    elif  category_Id == 2:
        category_text = 'telefon'
    return HttpResponse(category_text)
"""
def getProductsByCategory(request, category):
    try:
        category_text = data[category]
        return render(request, 'myapp/products.html',{
            "category": category,
            "category_text": category_text
        })
    except:
        return HttpResponseNotFound(f"<h1>yanlış kategori seçimi</h1>")
    
    