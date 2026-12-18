"""
Image processing for project photos.

Every uploaded photo is normalized once, when it is saved:

- The original is rotated upright (phones store rotation in EXIF), shrunk to at
  most 4000 px on its longest side and re-encoded as JPEG **without metadata**.
  Phone photos carry GPS coordinates in EXIF; publishing them would reveal the
  exact address of a client's home.
- Three WebP variants (400, 1200 and 2000 px on the longest side) are generated
  for the public site, so pages never send a 4000 px file to a phone.

Images are never upscaled: a 900 px photo gets a 900 px "large" variant.
"""

from io import BytesIO
from pathlib import PurePath

from django.core.files.base import ContentFile
from PIL import Image, ImageOps

MAX_ORIGINAL_SIDE = 4000
ORIGINAL_JPEG_QUALITY = 90
WEBP_QUALITY = 80
VARIANT_SIDES = {
    "image_small": 400,
    "image_medium": 1200,
    "image_large": 2000,
}


def _load_upright_rgb(file) -> Image.Image:
    file.seek(0)
    with Image.open(file) as image:
        upright = ImageOps.exif_transpose(image)
        return upright.convert("RGB")


def _fit(image: Image.Image, side: int) -> Image.Image:
    resized = image.copy()
    resized.thumbnail((side, side), Image.Resampling.LANCZOS)
    return resized


def _encode(image: Image.Image, image_format: str, **options) -> ContentFile:
    buffer = BytesIO()
    # No exif= argument: Pillow writes no metadata, so GPS and camera data are dropped.
    image.save(buffer, format=image_format, **options)
    return ContentFile(buffer.getvalue())


def process_photo(photo) -> None:
    """Replace the photo's uploaded file with a clean original and build its variants.

    Works on the unsaved instance: files are written to storage, fields are
    assigned, and the caller saves the row.
    """
    source = _load_upright_rgb(photo.image)
    stem = PurePath(photo.image.name).stem

    original = _fit(source, MAX_ORIGINAL_SIDE)
    photo.image.save(
        f"{stem}.jpg",
        _encode(original, "JPEG", quality=ORIGINAL_JPEG_QUALITY, optimize=True),
        save=False,
    )
    photo.width, photo.height = original.size

    for field_name, side in VARIANT_SIDES.items():
        variant = _fit(source, side)
        getattr(photo, field_name).save(
            f"{stem}-{side}.webp",
            _encode(variant, "WEBP", quality=WEBP_QUALITY),
            save=False,
        )
