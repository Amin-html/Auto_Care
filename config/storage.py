import cloudinary.uploader
from cloudinary.utils import cloudinary_url
from django.core.files.storage import Storage


class CloudinaryStorage(Storage):
    def _save(self, name, content):
        public_id = name.replace("\\", "/").rsplit(".", 1)[0]
        result = cloudinary.uploader.upload(content, public_id=public_id)
        return f'{result["public_id"]}.{result["format"]}'

    def exists(self, name):
        return False   # имена и так уникальные (uuid)

    def url(self, name):
        return cloudinary_url(name, secure=True)[0]

    def delete(self, name):
        cloudinary.uploader.destroy(name.rsplit(".", 1)[0])