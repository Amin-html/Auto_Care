from django.conf import settings
from django.core.files import File
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand, CommandError

from apps.booking.models import Service
from apps.garage.models import Car, CarPhoto
from apps.users.models import User


class Command(BaseCommand):
    help = "Переносит локальные фото из media/ в Cloudinary."

    def handle(self, *args, **options):
        if "Cloudinary" not in settings.STORAGES["default"]["BACKEND"]:
            raise CommandError("Не задан CLOUDINARY_URL.")
        for model, field in ((Car, "photo"), (CarPhoto, "image"), (User, "avatar"), (Service, "image")):
            for item in model.objects.exclude(**{field: ""}).exclude(**{f"{field}__isnull": True}):
                name = getattr(item, field).name
                path = settings.MEDIA_ROOT / name
                if not path.is_file():
                    continue
                with path.open("rb") as source:
                    new_name = default_storage.save(name, File(source))
                model.objects.filter(pk=item.pk).update(**{field: new_name})
                self.stdout.write(f"{name} загружен")
