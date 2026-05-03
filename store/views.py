from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
import json
from decimal import Decimal
from .models import Book, Cart, CartItem, Genre, Order, OrderItem, ContactMessage
from .forms import ContactForm



def home(request):
    # Limit featured books to 5
    featured_books = Book.objects.filter(is_featured=True, is_active=True)[:5]

    # Limit to 1 free chapter book
    free_chapter_book = Book.objects.filter(is_free_chapter=True, is_active=True).first()

    # Limit to 1 member’s lounge book
    members_pick_book = Book.objects.filter(is_members_lounge=True, is_active=True).first()

    # Genres for the Magical Genres section
    wanted_genres = ["Romance", "Historical Fiction", "Poetry", "Classic", "Folklore & Fables"]
    genres = Genre.objects.filter(name__in=wanted_genres)

    return render(request, 'store/home.html', {
        'featured_books': featured_books,
        'free_chapter_book': free_chapter_book,
        'members_pick_book': members_pick_book,
        'genres': genres
    })


def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk, is_active=True)

    members_pick_title = "The Viscount Who Loved Me"
    is_members_pick = book.title == members_pick_title

    discount = Decimal('0')
    if request.user.is_authenticated and is_members_pick:
        discount = Decimal('0.10')

    discounted_price = (book.price * (Decimal('1') - discount)).quantize(Decimal('0.01'))

    if request.method == "POST" and "add_to_cart" in request.POST:
        if is_members_pick and not request.user.is_authenticated:
            return redirect('login')

        cart, created = Cart.objects.get_or_create(user=request.user)
        cart_item, item_created = CartItem.objects.get_or_create(cart=cart, book=book)

        # Always set price correctly
        cart_item.price = discounted_price if discount > 0 else book.price

        # Set quantity
        if item_created:
            cart_item.quantity = 1
        else:
            cart_item.quantity += 1

        cart_item.save()
        return redirect('cart')

    return render(request, 'store/book_detail.html', {
        'book': book,
        'discount': discount,
        'discounted_price': discounted_price,
        'is_members_pick': is_members_pick
    })

@login_required
def checkout(request):
    cart = Cart.objects.filter(user=request.user).first()

    if not cart or cart.items.count() == 0:
        messages.warning(request, "Your cart is empty.")
        return redirect('cart')

    messages.success(request, "Thank you for your order! (Checkout simulation)")
    cart.items.all().delete()  # Empty the cart

    return render(request, 'store/checkout.html')


def catalog(request):
    books = Book.objects.filter(is_active=True)
    genres = Genre.objects.all()

    # Search filter
    search_query = request.GET.get('search', '')
    if search_query:
        books = books.filter(title__icontains=search_query) | books.filter(author__icontains=search_query)

    # Genre filter
    genre_filter = request.GET.get('genre', '').strip()
    if genre_filter:
        if genre_filter.isdigit():
            books = books.filter(genre__id=int(genre_filter))
        else:
            books = books.filter(genre__name__iexact=genre_filter)

    # Sort
    sort_option = request.GET.get('sort', '')
    if sort_option == 'price_asc':
        books = books.order_by('price')
    elif sort_option == 'price_desc':
        books = books.order_by('-price')
    elif sort_option == 'title_asc':
        books = books.order_by('title')
    elif sort_option == 'title_desc':
        books = books.order_by('-title')

    return render(request, 'store/catalog.html', {
        'books': books,
        'genres': genres,
        'search_query': search_query,
        'genre_filter': genre_filter,
        'sort_option': sort_option
    })

def read_trial(request, book_id):
    book = get_object_or_404(Book, id=book_id)

    pages = [
        f"{settings.MEDIA_URL}trial_pages/trial-page.webp",
        f"{settings.MEDIA_URL}trial_pages/locked-page.webp",
    ]

    return render(request, "store/read_trial.html", {
        "book": book,
        "pages_json": json.dumps(pages)
    })

@login_required
def cart_view(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    return render(request, 'store/cart.html', {'cart': cart})

@login_required
def add_to_cart(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_item, item_created = CartItem.objects.get_or_create(cart=cart, book=book)

    if item_created:
        cart_item.quantity = 1
        cart_item.price = book.price  # ✅ Save the price when first added
    else:
        cart_item.quantity += 1
    
    cart_item.save()
    return redirect('cart')

@login_required
def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    item.delete()
    return redirect('cart')

def about(request):
    return render(request, 'store/about.html')

def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Your message has been sent successfully!")
            return redirect('contact')  # Redirect to clear POST data
    else:
        form = ContactForm()

    return render(request, 'store/contact.html', {'form': form})