from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import MyUser, Profile , ContactMessage

#ثبت نام
class SignupForm(UserCreationForm):
    class Meta:
        model = MyUser
        fields = ('username', 'phone', 'password1', 'password2')

#ویرایش پروفایل
class UpdateUserForm(forms.ModelForm):
    username = forms.CharField(max_length=100,
                               required=True,
                               widget=forms.TextInput(attrs={'class': 'form-control'}))
    phone = forms.CharField(max_length=11, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))

    class Meta:
        model = MyUser
        fields = ['username', 'phone']


class UpdateProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['first_name', 'last_name', 'nalCode', 'postCode', 'address', 'email']






#تماس با ما
class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'phone', 'subject', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'نام شما'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'ایمیل شما'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'تلفن شما'}),
            'subject': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'موضوع پیام'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'متن پیام شما', 'rows': 5}),
        }
        labels = {
            'name': 'نام',
            'email': 'ایمیل',
            'phone': 'تلفن',
            'subject': 'موضوع',
            'message': 'پیام',
        }