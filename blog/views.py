from django.shortcuts import render, redirect, get_object_or_404
from .models import *
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.http import HttpResponse
from .forms import *
from django.contrib.auth.decorators import login_required
from django.views.generic import TemplateView, ListView
from django.db.models import Q
from django.db.models import Count, Q, Sum, Case, When, IntegerField
from django.contrib.admin.views.decorators import staff_member_required
from django.utils import timezone
from django.utils.timezone import now, timedelta


# Create your views here.
#خانه
@login_required(login_url="/login")
def home(request):
    product = Product.objects.all().order_by('-created')
    context = {
        'product': product
    }
    return render(request, 'home.html', context)

#ورود
def login_request(request):
    if request.method == "POST":
        phone = request.POST.get('phone')
        password = request.POST.get('password')
        user = authenticate(phone=phone, password=password)
        if user is not None:
            login(request, user)
            messages.info(request, f"You are now logged in as {phone}.")
            return redirect("blog:home")
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, "login.html")

#خروج از حساب
def logout_view(request):
    logout(request)
    return redirect('blog:login')

#ثبت نام
def signup(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('blog:home')
    else:
        form = SignupForm()
    return render(request, 'signup.html', {'form': form})

#حساب کاربری
@login_required(login_url='/login')
def profile(request):
    if request.method == 'POST':
        user_form = UpdateUserForm(request.POST, instance=request.user)
        profile_form = UpdateProfileForm(request.POST, request.FILES, instance=request.user.profiles)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            return redirect('blog:home')
    else:
        user_form = UpdateUserForm(instance=request.user)
        profile_form = UpdateProfileForm(instance=request.user.profiles)
    

    return render(request, 'profile.html', {'user_form': user_form, 'profile_form': profile_form})

#مرکز خرید
def showProduc(request):
    product = Product.objects.all().order_by('-created')
    context = {
        'product': product,
    }
    return render(request, 'product.html', context)

#محصول
def singleProduct(request, slug):
    single = get_object_or_404(Product, slug=slug)
    img = Image.objects.filter(product_id=single.id)

    # ثبت بازدید کاربر
    if request.user.is_authenticated:
        UserActivity.objects.create(
            user=request.user,
            product=single,
            event_type="view"
        )

    context = {
        'single': single,
        'img': img,
    }
    return render(request, 'single.html', context)



#سبد خرید
def cart(request, id):
    product = get_object_or_404(Product, id=id)
    
    # افزودن به سبد خرید
    Cart.objects.create(user_id=request.user.id, product_id=id)

    # ثبت رفتار "افزودن به سبد"
    if request.user.is_authenticated:
        UserActivity.objects.create(
            user=request.user,
            product=product,
            event_type="cart"
        )

    return redirect('blog:viewCart')




#مبلغ پرداختی
def viewCart(request):
    cart = Cart.objects.filter(user_id=request.user.id)
    p = 0
    for carts in cart:
        p = carts.product.price + p
    context = {
        'cart': cart,
        'avg': p,
    }
    return render(request, 'cart.html' , context)

#تغییر رمز عبور
@login_required(login_url="/login/")
def changePassword(request):
    if request.method == 'POST':
        password = request.POST.get('password')
        users = MyUser.objects.filter(id=request.user.id).first()
        if users:
            users.set_password(password)
            users.save()
            return redirect('blog:login')
        else:
            return HttpResponse('not')
    return render(request, 'changePassword.html')

#حذف محصول
def deleteCart(request, id):
    if Cart.objects.filter(user=request.user.id):
        Cart.objects.filter(id=id).delete()
        return redirect('blog:viewCart')
    else:
        return redirect('blog:login')

#کامنت
def comment(request, id):
    if request.method == 'POST':
        messages = request.POST.get('message')
        Comment.objects.create(user_id=request.user.id, product_id=id, content=messages)
        return redirect('blog:showComment',id=id)
    else:
        return HttpResponse('false')

#نمایش کامنت
def showComment(request ,id):
    x = Comment.objects.filter(product_id=id)
    context = {
        'comment': x
    }
    return render(request, 'comment.html', context)

#جست و جو
class SearchResultsView(ListView):
    model = Product
    template_name = 'search.html'

    def get_queryset(self):
        query = self.request.GET.get("q")
        print(query)
        return Product.objects.filter(
            Q(title__icontains=query) | Q(desc__icontains=query)
        )
        return object_list
    
#چت بات
def chat(request):
    return render(request,'ai.html')


#درباره ما
def about(request):
    return render(request,'about.html')


#تماس با ما
def call(request):
    return render(request,'call.html')


#کپی لینک
def my_page(request):
    return render(request, 'singlepost.html')



#علاقه مندی ها
def likeView(request, id):
    url = request.META.get('HTTP_REFERER')
    product = get_object_or_404(Product, id=id)

    if request.user.is_authenticated and request.method == 'POST':
        # حذف یا اضافه کردن لایک
        if Like.objects.filter(post_id=product.id, user_id=request.user.id).exists():
            Like.objects.filter(post_id=product.id, user_id=request.user.id).delete()
        else:
            Like.objects.create(post_id=product.id, user_id=request.user.id)
            # ثبت رفتار "لایک"
            UserActivity.objects.create(
                user=request.user,
                product=product,
                event_type="like"
            )

    return redirect(url)




#تماس با ما
def contact_view(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'پیام شما با موفقیت ارسال شد. با تشکر!')
            return redirect('blog:call')
    else:
        form = ContactForm()
    
    return render(request, 'call.html', {'form': form})


@login_required(login_url='/login')
def recommended_products(request):
    # امتیازدهی کلی به هر محصول بر اساس نوع فعالیت
    products_with_score = UserActivity.objects.values('product') \
        .annotate(
            score=Sum(
                Case(
                    When(event_type='view', then=1),
                    When(event_type='like', then=2),
                    When(event_type='cart', then=3),
                    When(event_type='purchase', then=5),
                    default=0,
                    output_field=IntegerField()
                )
            )
        ).order_by('-score')[:4]  # فقط ۴ محصول برتر

    # استخراج ID محصولات
    product_ids = [item['product'] for item in products_with_score]

    # دریافت محصولات
    products = Product.objects.filter(id__in=product_ids, is_available=True)

    return render(request, 'recommended.html', {'products': products})









# فقط ادمین‌ها دسترسی دارند


def activity_charts(request):
    # اگر کاربر لاگین نبود یا ادمین نبود → ریدایرکت به صفحه هوم
    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect("blog:home")  # اسم url صفحه home شما

    product_id = request.GET.get("product")
    time_filter = request.GET.get("time_filter")

    # فیلتر محصول
    activities = UserActivity.objects.all()
    if product_id:
        activities = activities.filter(product_id=product_id)

    # فیلتر زمان
    if time_filter == "day":
        activities = activities.filter(timestamp__gte=now() - timedelta(days=1))
    elif time_filter == "week":
        activities = activities.filter(timestamp__gte=now() - timedelta(weeks=1))
    elif time_filter == "month":
        activities = activities.filter(timestamp__gte=now() - timedelta(days=30))
    elif time_filter == "3month":
        activities = activities.filter(timestamp__gte=now() - timedelta(days=90))
    elif time_filter == "6month":
        activities = activities.filter(timestamp__gte=now() - timedelta(days=180))
    elif time_filter == "year":
        activities = activities.filter(timestamp__gte=now() - timedelta(days=365))

    # شمارش رخدادها
    data = {
        "views": activities.filter(event_type="view").count(),
        "likes": activities.filter(event_type="like").count(),
        "carts": activities.filter(event_type="cart").count(),
        "purchases": activities.filter(event_type="purchase").count(),
    }

    return render(request, "product_activity_dashboard.html", {
        "products": Product.objects.all(),
        "selected_product": int(product_id) if product_id else None,
        "selected_filter": time_filter,
        "data": data,
    })
