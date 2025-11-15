# core/admin.py
from django.contrib import admin
from .models import FoodItem, Order

# Register FoodItem for Admin CRUD
@admin.register(FoodItem)
class FoodItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'is_available')
    list_editable = ('price', 'is_available') # Allow quick edits
    search_fields = ('name', 'description')

# Register Order for Admin Management
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'total_amount', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    # Allow admin to change status from the list view
    list_editable = ('status',) 
    search_fields = ('user__username', 'status')