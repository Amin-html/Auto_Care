from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import User
from io import BytesIO
from uuid import uuid4

from django import forms
from django.core.files.base import ContentFile
from PIL import Image, ImageOps


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "phone", "avatar")
        widgets = {"avatar": forms.FileInput(attrs={"accept": "image/*", "data-ratio": "1", "data-width": "400"})}

    def save(self, commit=True):
        photo = self.cleaned_data.get("avatar")
        if "avatar" in self.changed_data and photo:
            img = ImageOps.exif_transpose(Image.open(photo)).convert("RGB")
            buffer = BytesIO()
            ImageOps.fit(img, (400, 400)).save(buffer, "JPEG", quality=85)
            self.instance.avatar = ContentFile(buffer.getvalue(), name=f"{uuid4().hex}.jpg")
        return super().save(commit)


class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("first_name", "email", "phone")   # роли тут нет специально

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email=email).exists():
            raise self.instance.unique_error_message(User, ["email"])
        return email


class LoginForm(AuthenticationForm):
    def clean_username(self):
        return self.cleaned_data["username"].lower()