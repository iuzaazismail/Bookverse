from django.contrib import admin
from .models import Genre, Book, Order, OrderItem

admin.site.register(Genre)
admin.site.register(Order)
admin.site.register(OrderItem)

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'price', 'is_featured', 'is_members_lounge', 'is_free_chapter')
    list_editable = ('is_featured', 'is_members_lounge', 'is_free_chapter')
    list_filter = ('is_featured', 'is_members_lounge', 'is_free_chapter')
    search_fields = ('title', 'author')
