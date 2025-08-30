from django.urls import path
from .views import *
app_name = 'blog'

urlpatterns = [
    path('home/', home, name='home'),#خانه
    path('login/', login_request, name='login'),#ورود
    path('logout/', logout_view, name='logout'),#خروج
    path('signup/', signup, name='signup'),#ثبت نام
    path('profile/', profile, name='profile'),#حساب کاربری
    path('product/', showProduc, name='showProduc'),#نمایش محصولات
    path('singleProduct/<slug:slug>', singleProduct, name='singleProduct'),#نمایش محصول
    path('cart/<int:id>', cart, name='cart'),#سبد خرید
    path('viewCart/', viewCart, name='viewCart'),#قیمت
    path('changePassword/', changePassword, name='changePassword'),#تغییر رمز عبور
    path('deleteCart/<int:id>', deleteCart, name='deleteCart'),#حذف محصول از سبد خرید
    path('comment/<int:id>', comment, name='comment'),#کامنت
    path('showComment/<int:id>', showComment, name='showComment'),#نمایش کامنت
    path('search/', SearchResultsView.as_view(), name='searchView'),#جست و جو
    path('chat/',chat,name='chat'),#چت بات
    path('about/',about,name='about'),#درباره ما
    path('contact/', contact_view, name='call'),#تماس با ما
    path('mypage/',my_page, name='my_page'),#کپی لینک
    path('like/<int:id>' , likeView , name='likeView'),#علاقه مندی ها
    path('recommended/', recommended_products, name='recommended_products'),#محصولات پیشنهادی
    path('dashboard/',activity_charts, name='activity_charts'),#نمودار محصولات

]
