from io import BytesIO
from uuid import uuid4

from django import forms
from django.core.files.base import ContentFile
from PIL import Image, ImageOps

from .models import Car


class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ("make", "model", "year", "plate", "mileage", "photo")
        widgets = {"photo": forms.FileInput(attrs={"accept": "image/*"})}

    def clean_plate(self):
        return self.cleaned_data["plate"].upper().replace(" ", "")

    def clean_mileage(self):
        value = self.cleaned_data["mileage"]
        if self.instance.pk and value < self.initial["mileage"]:
            raise forms.ValidationError("Пробег не может уменьшаться.")
        return value

    def clean_photo(self):
        photo = self.cleaned_data.get("photo")
        if "photo" in self.changed_data and photo and photo.size > 5 * 1024 * 1024:
            raise forms.ValidationError("Файл больше 5 МБ.")
        return photo

    def save(self, commit=True):
        photo = self.cleaned_data.get("photo")
        if "photo" in self.changed_data and photo:
            # сервер сам приводит к 1200x900, даже если обрезку в браузере обошли
            img = ImageOps.exif_transpose(Image.open(photo)).convert("RGB")
            img = ImageOps.fit(img, (1200, 900))
            buffer = BytesIO()
            img.save(buffer, "JPEG", quality=85)
            self.instance.photo = ContentFile(buffer.getvalue(), name=f"{uuid4().hex}.jpg")
        return super().save(commit)