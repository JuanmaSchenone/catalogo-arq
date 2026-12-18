from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import ExifTags, Image

EXIF_ORIENTATION_ROTATE_90 = 6  # "rotate 90° clockwise to display", as phones write it


def jpeg_upload(name="foto.jpg", size=(800, 600), orientation=None, camera=None):
    """An in-memory JPEG upload, optionally with EXIF orientation and camera metadata."""
    image = Image.new("RGB", size, "steelblue")
    exif = Image.Exif()
    if orientation:
        exif[ExifTags.Base.Orientation] = orientation
    if camera:
        exif[ExifTags.Base.Make] = camera
    buffer = BytesIO()
    image.save(buffer, format="JPEG", exif=exif)
    return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/jpeg")


def open_stored(field_file):
    """Open a stored image field and return (format, size, exif) without leaking the file."""
    with field_file.open("rb") as stored, Image.open(stored) as image:
        return image.format, image.size, dict(image.getexif())
