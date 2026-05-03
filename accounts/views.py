# Django core imports
from django.shortcuts import render, redirect
from django.urls import reverse_lazy

# Authentication imports
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import render

# Forms
from .forms import CustomUserCreationForm

# Models
from store.models import Order, CartItem, Book

@login_required
def dashboard(request):
    # Get recent orders for this user
    recent_orders = Order.objects.filter(user=request.user).order_by('-id')[:5]

    # Example: saved items could be a "wishlist" in session or a model
    saved_items_ids = request.session.get('saved_items', [])
    saved_items = Book.objects.filter(id__in=saved_items_ids)

    return render(request, 'accounts/dashboard.html', {
        'recent_orders': recent_orders,
        'saved_items': saved_items
    })

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})

class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'  # your login page template

    def get_success_url(self):
        return reverse_lazy('dashboard')