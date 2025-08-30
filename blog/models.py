from django.db import models
# Create your models here.
from django.utils import timezone
from django.db import models
from django.contrib.auth.models import BaseUserManager, AbstractBaseUser, PermissionsMixin
from django.db.models.signals import post_save
from django.conf import settings

#ادمین
class MyUserManager(BaseUserManager):
    def create_user(self, phone, username, password=None):
        """
        Creates and saves a User with the given email, date of
        birth and password.
        """
        if not phone:
            raise ValueError("Users must have an email address")

        user = self.model(
            phone=phone,
            username=username,
        )

        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone, username, password=None):
        """
        Creates and saves a superuser with the given email, date of
        birth and password.
        """
        user = self.create_user(
            phone,
            password=password,
            username=username,
        )
        user.is_admin = True
        user.save(using=self._db)
        return user


class MyUser(AbstractBaseUser, PermissionsMixin):
    phone = models.CharField(max_length=11, unique=True,verbose_name='تلفن')
    username = models.CharField(max_length=50,verbose_name='نام کاربری')
    is_active = models.BooleanField(default=True)
    is_admin = models.BooleanField(default=False)

    objects = MyUserManager()

    USERNAME_FIELD = "phone"
    REQUIRED_FIELDS = ["username"]

    def __str__(self):
        return self.username

    def has_perm(self, perm, obj=None):
        "Does the user have a specific permission?"
        # Simplest possible answer: Yes, always
        return True

    def has_module_perms(self, app_label):
        'Does the user have permissions to view the app `app_label`?'
        # Simplest possible answer: Yes, always
        return True

    @property
    def is_staff(self):
        "Is the user a member of staff?"
        # Simplest possible answer: All admins are staff
        return self.is_admin

    class Meta:
        verbose_name = 'اطلاعات کاربر'
        verbose_name_plural = 'اطلاعات کاربر'


#حساب کاربری
class Profile(models.Model):
    user = models.OneToOneField(MyUser, on_delete=models.CASCADE, related_name='profiles',verbose_name='کاربر')
    first_name = models.CharField(max_length=50,verbose_name='نام')
    last_name = models.CharField(max_length=50,verbose_name='نام خانوادگی')
    address = models.TextField(verbose_name='آدرس')
    nalCode = models.CharField(max_length=10, unique=True, null=True, blank=False,verbose_name='کد ملی')
    postCode = models.CharField(max_length=10,verbose_name='کد پستی')
    email = models.EmailField(null=True, blank=False,verbose_name='ایمیل')

    
    def __str__(self):
        return self.user.phone

    class Meta:
        verbose_name = 'حساب کاربری'
        verbose_name_plural = 'حساب کاربری'


#ذخیره پروفایل
def save_profile_user(sender, **kwargs):
    if kwargs['created']:
        profile_user = Profile(user=kwargs['instance'])
        profile_user.save()


post_save.connect(save_profile_user, sender=MyUser)

STATUS_CHOICES=(
    ('P','publish'),
    ('D','draft')
)

#محصولات
class Product(models.Model):
    title = models.CharField(max_length=50,verbose_name='نام محصول')
    slug = models.CharField(max_length=50, unique=True,verbose_name='نوع')
    desc = models.TextField(verbose_name='توضیحات')
    price = models.PositiveIntegerField(verbose_name='قیمت')
    created = models.DateTimeField(default=timezone.now,verbose_name='زمان پست')
    img = models.ImageField(upload_to='product/',verbose_name='عکس محصول')
    is_available = models.BooleanField(default=True,verbose_name='موجودی')

    def __str__(self):
        return self.title
    
    class Meta:
        verbose_name = 'محصولات'
        verbose_name_plural = 'محصولات'

#مرکز خرید
class Image(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE,verbose_name='محصول')
    image = models.ImageField(upload_to="product_image/",verbose_name='عکس محصول')
    
    
    class Meta:
        verbose_name = 'مرکز خرید'
        verbose_name_plural = 'مرکز خرید'

#سبد خرید
class Cart(models.Model):
    user = models.ForeignKey(MyUser, on_delete=models.CASCADE,verbose_name='کاربر')
    product = models.ForeignKey(Product, on_delete=models.CASCADE,verbose_name='محصول')

    def __str__(self):
        return self.product.title
    
    class Meta:
        verbose_name = 'سبد خرید'
        verbose_name_plural = 'سبد خرید'

#پاسخ 
class Comment(models.Model):
    user = models.ForeignKey(MyUser, on_delete=models.CASCADE,verbose_name='کاربر')
    product = models.ForeignKey(Product, on_delete=models.CASCADE,verbose_name='محصول')
    content = models.TextField(max_length=200,verbose_name='پیام')
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.content
    class Meta:
        verbose_name = 'کامنت'
        verbose_name_plural = 'کامنت'

#علاقه مندی
class  Like(models.Model):
    post = models.ForeignKey(Product , on_delete=models.CASCADE,verbose_name='محصول')
    user = models.ForeignKey(MyUser, on_delete=models.CASCADE, verbose_name='کاربر')
    class Meta:
        verbose_name = 'علاقه مندی '
        verbose_name_plural = 'علاقه مندی '

#تماس با ما    
class ContactMessage(models.Model):
    name = models.CharField(max_length=100, verbose_name='نام')
    email = models.EmailField(verbose_name='ایمیل')
    phone = models.CharField(max_length=15, verbose_name='تلفن', blank=True, null=True)
    subject = models.CharField(max_length=200, verbose_name='موضوع')
    message = models.TextField(verbose_name='پیام')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')


    class Meta:
        verbose_name = 'پیام تماس'
        verbose_name_plural = 'پیام‌های تماس'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.subject} - {self.name}"
    
    
    
    
# ثبت رفتار کاربر

class UserEvent(models.Model):
    EVENT_CHOICES = (
        ("view", "بازدید"),
        ("cart", "افزودن به سبد"),
        ("purchase", "خرید"),
        ("like", "لایک"),
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="events"
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="userevent"   # 👈 همین اسم مهمه
    )
    event_type = models.CharField(max_length=20, choices=EVENT_CHOICES)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} - {self.product} - {self.event_type}"



# ثبت رفتار کاربر
class UserActivity(models.Model):
    EVENT_CHOICES = (
        ("view", "بازدید"),
        ("cart", "افزودن به سبد"),
        ("purchase", "خرید"),
        ("like", "لایک"),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="activities")
    product = models.ForeignKey("Product", on_delete=models.CASCADE, related_name="activities")
    event_type = models.CharField(max_length=20, choices=EVENT_CHOICES)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} - {self.product} - {self.event_type}"

    # امتیازدهی ساده برای تحلیل رفتار
    def score(self):
        if self.event_type == "view":
            return 1
        elif self.event_type == "like":
            return 2
        elif self.event_type == "cart":
            return 3
        elif self.event_type == "purchase":
            return 5
        return 0
    
    



