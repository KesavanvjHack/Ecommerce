from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
import json

from .models import Product, Cart, Favourite, Category
from .forms import CustomUserForm


# -------------------- Home --------------------
def home(request):
    products = Product.objects.filter(trending=1)
    return render(request, 'shop/index.html', {'products': products})


# -------------------- Authentication --------------------
def login_page(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        name = request.POST.get('username')
        pwd = request.POST.get('password')
        user = authenticate(request, username=name, password=pwd)
        
        if user:
            login(request, user)
            messages.success(request, "Login Success")
            return redirect('home')
        else:
            messages.error(request, "Invalid Username or Password")
            return redirect('login')
    
    return render(request, 'shop/login.html')


def logout_page(request):
    if request.user.is_authenticated:
        logout(request)
        messages.success(request, "Logout Success")
    return redirect('home')


def register(request):
    form = CustomUserForm()
    if request.method == 'POST':
        form = CustomUserForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Registration Success. You Can Login Now!")
            return redirect('login')
    return render(request, 'shop/register.html', {'form': form})


# -------------------- Collections --------------------
def collections(request):
    category = Category.objects.filter(status=0)
    return render(request, 'shop/collections.html', {'category': category})


def collectionsview(request, name):
    category = Category.objects.filter(name=name, status=0)
    if category.exists():
        products = Product.objects.filter(category__name=name)
        return render(request, 'shop/products/index.html', {'products': products, 'category_name': name})
    else:
        messages.warning(request, "No Such Category Found")
        return redirect('collections')


def product_details(request, cname, pname):
    if Category.objects.filter(name=cname, status=0).exists():
        product = Product.objects.filter(name=pname, category__name=cname).first()
        if product:
            return render(request, 'shop/products/product_details.html', {'products': product})
        else:
            messages.warning(request, "No Such Product Found")
            return redirect('collectionsview', name=cname)
    else:
        messages.warning(request, "No Such Category Found")
        return redirect('collections')


# -------------------- Cart --------------------
@login_required(login_url='/login/')
def cart_page(request):
    cart = Cart.objects.filter(user=request.user)
    return render(request, "shop/cart.html", {"cart": cart})


@login_required(login_url='/login/')
def add_to_cart(request):
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        data = json.load(request)
        product_qty = data.get('product_qty')
        product_id = data.get('pid')
        
        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return JsonResponse({'status': 'Product Not Found'}, status=404)

        if Cart.objects.filter(user=request.user, product_id=product_id).exists():
            return JsonResponse({'status': 'Product Already in Cart'}, status=200)
        else:
            if product.quantity >= int(product_qty):
                Cart.objects.create(user=request.user, product_id=product_id, product_qty=product_qty)
                return JsonResponse({'status': 'Product Added to Cart'}, status=200)
            else:
                return JsonResponse({'status': 'Product Stock Not Available'}, status=200)
    else:
        return JsonResponse({'status': 'Invalid Access'}, status=400)


@login_required(login_url='/login/')
def remove_cart(request, cid):
    try:
        cart_item = Cart.objects.get(id=cid, user=request.user)
        cart_item.delete()
    except Cart.DoesNotExist:
        messages.error(request, "Cart item not found")
    return redirect('cart')


# -------------------- Favourite --------------------
@login_required(login_url='/login/')
def fav_page(request):
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        data = json.load(request)
        product_id = data.get('pid')
        
        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return JsonResponse({'status': 'Product Not Found'}, status=404)

        if Favourite.objects.filter(user=request.user, product_id=product_id).exists():
            return JsonResponse({'status': 'Product Already in Favourite'}, status=200)
        else:
            Favourite.objects.create(user=request.user, product_id=product_id)
            return JsonResponse({'status': 'Product Added to Favourite'}, status=200)
    else:
        return JsonResponse({'status': 'Invalid Access'}, status=400)


@login_required(login_url='/login/')
def favviewpage(request):
    fav = Favourite.objects.filter(user=request.user)
    return render(request, "shop/fav.html", {"fav": fav})


@login_required(login_url='/login/')
def remove_fav(request, fid):
    try:
        fav_item = Favourite.objects.get(id=fid, user=request.user)
        fav_item.delete()
    except Favourite.DoesNotExist:
        messages.error(request, "Favourite item not found")
    return redirect('favviewpage')
