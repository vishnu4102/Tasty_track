from django.contrib import admin
from .models import CustomUser, MenuItem, Order, OrderItem, Payment

# -------------------------
# Custom User
# -------------------------
@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('username', 'role')
    list_filter = ('role',)
    search_fields = ('username',)


# -------------------------
# Menu Item
# -------------------------
@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'restaurant', 'price', 'available')
    list_filter = ('restaurant', 'available')
    search_fields = ('name', 'restaurant__username')


# -------------------------
# Inline Order Items (inside Order)
# -------------------------
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1


# -------------------------
# Order
# -------------------------
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'restaurant', 'status', 'created_at', 'delivery_boy')
    list_filter = ('status', 'restaurant', 'created_at')
    search_fields = ('user__username', 'restaurant__username', 'pnr_number', 'train_number')
    inlines = [OrderItemInline]


# -------------------------
# Order Item
# -------------------------
@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'menu_item', 'quantity')
    search_fields = ('menu_item__name', 'order__user__username')


# -------------------------
# Payment
# -------------------------
@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('order', 'amount', 'upi_id', 'status_display')
    search_fields = ('order__id', 'upi_id')

    def status_display(self, obj):
        return "Paid" if obj.qr_code_url else "Pending"
    status_display.short_description = "Status"
