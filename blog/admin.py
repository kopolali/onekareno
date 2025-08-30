from django.contrib import admin
from django.db.models import Count, Q, Sum
from .models import *


# ===========================
# پنل ادمین فارسی
# ===========================
admin.site.site_header = "پنل مدیریت فروشگاه آنلاین"
admin.site.site_title = "ادمین فروشگاه"
admin.site.index_title = "به بخش مدیریت خوش آمدید"


# ===========================
# کاربر اختصاصی
# ===========================
@admin.register(MyUser)
class MyUserAdmin(admin.ModelAdmin):
    list_display = ("username", "phone", "is_active", "is_admin")
    list_filter = ("is_active", "is_admin")
    search_fields = ("username", "phone")
    ordering = ("-id",)
    list_per_page = 20
    fieldsets = (
        ("اطلاعات ورود", {"fields": ("phone", "username", "password")}),
        ("دسترسی‌ها", {"fields": ("is_active", "is_admin")}),
    )


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "first_name", "last_name", "email", "nalCode", "postCode")
    search_fields = ("first_name", "last_name", "nalCode", "email")
    list_filter = ("postCode",)


# ===========================
# محصولات
# ===========================
def make_discount_10(modeladmin, request, queryset):
    for product in queryset:
        product.price = int(product.price * 0.9)
        product.save()
make_discount_10.short_description = "اعمال تخفیف ۱۰٪"



@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("title", "price", "is_available", "created", "views_count", "cart_count", "engagement_score")
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        qs = qs.annotate(
            views=Count("activities", filter=Q(activities__event_type="view")),
            carts=Count("activities", filter=Q(activities__event_type="cart")),
            likes=Count("activities", filter=Q(activities__event_type="like")),
            purchases=Count("activities", filter=Q(activities__event_type="purchase")),
            total_score=Sum(
                models.Case(
                    models.When(activities__event_type='view', then=1),
                    models.When(activities__event_type='like', then=2),
                    models.When(activities__event_type='cart', then=3),
                    models.When(activities__event_type='purchase', then=5),
                    default=0,
                    output_field=models.IntegerField()
                )
            )
        )
        return qs

    def views_count(self, obj):
        return obj.views
    views_count.short_description = "بازدید"

    def cart_count(self, obj):
        return obj.carts
    cart_count.short_description = "افزودن به سبد"

    def engagement_score(self, obj):
        # مقیاس ۱ تا ۵ برای فعالیت کلی
        if not obj.total_score:
            return 0
        if obj.total_score < 10:
            return 1
        elif obj.total_score < 20:
            return 2
        elif obj.total_score < 30:
            return 3
        elif obj.total_score < 50:
            return 4
        else:
            return 5
    engagement_score.short_description = "امتیاز تعامل کاربران"



@admin.register(Image)
class ImageAdmin(admin.ModelAdmin):
    list_display = ("product", "show_image")

    def show_image(self, obj):
        if obj.image:
            return f"<img src='{obj.image.url}' width='70' height='70' style='object-fit:cover;' />"
        return "—"
    show_image.allow_tags = True
    show_image.short_description = "عکس"


# ===========================
# سبد خرید
# ===========================
@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ("user", "product")
    search_fields = ("user__username", "product__title")


# ===========================
# کامنت‌ها
# ===========================
@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("user", "product", "content", "timestamp")
    list_filter = ("timestamp",)
    search_fields = ("content", "user__username", "product__title")
    ordering = ("-timestamp",)


# ===========================
# علاقه‌مندی‌ها
# ===========================
@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ("post",)
    search_fields = ("post__title","user__username")


# ===========================
# تماس با ما
# ===========================
@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "phone", "subject", "created_at")
    search_fields = ("name", "email", "subject")
    ordering = ("-created_at",)
    list_per_page = 25


# ===========================
# رویدادهای کاربر (بازدید/افزودن به سبد)
# ===========================
@admin.register(UserEvent)
class UserEventAdmin(admin.ModelAdmin):
    list_display = ("user", "product", "event_type", "timestamp")
    list_filter = ("event_type", "timestamp")




from django.db.models import Count, Sum, Case, When, IntegerField, Q

from django.contrib import admin
from django.db.models import Count, Sum, Q, Case, When, IntegerField
from .models import UserActivity, Product

@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "product",
        "event_type",
        "timestamp",
        "product_views",
        "product_likes",
        "product_cart",
        "product_total_score",
    )
    list_filter = ("event_type", "timestamp")
    search_fields = ("user__username", "product__title")

    # ستون‌ها برای نمایش تعداد هر رویداد برای محصول مربوطه
    def product_views(self, obj):
        return obj.product.activities.filter(event_type="view").count()
    product_views.short_description = "بازدید کل محصول"

    def product_likes(self, obj):
        return obj.product.activities.filter(event_type="like").count()
    product_likes.short_description = "لایک کل محصول"

    def product_cart(self, obj):
        return obj.product.activities.filter(event_type="cart").count()
    product_cart.short_description = "افزودن به سبد کل محصول"

    def product_total_score(self, obj):
        agg = obj.product.activities.aggregate(
            total=Sum(
                Case(
                    When(event_type="view", then=1),
                    When(event_type="like", then=2),
                    When(event_type="cart", then=3),
                    When(event_type="purchase", then=5),
                    default=0,
                    output_field=IntegerField()
                )
            )
        )
        return agg["total"] or 0
    product_total_score.short_description = "امتیاز کل محصول"

    # برای تمیزتر شدن می‌توان ستون‌ها را قابل مرتب‌سازی کرد
    product_views.admin_order_field = "product__activities__event_type"
    product_likes.admin_order_field = "product__activities__event_type"
    product_cart.admin_order_field = "product__activities__event_type"
    product_total_score.admin_order_field = "product__activities__event_type"


