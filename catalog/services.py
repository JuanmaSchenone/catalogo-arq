from django.db import transaction
from django.db.models import Max

from catalog.models import Photo, Project


@transaction.atomic
def add_photos(project: Project, files, credit: str = "") -> list[Photo]:
    """Add several photos to a project at once, after the ones it already has.

    The first photo becomes the cover if the project has none yet, and every
    photo gets the same credit (studios usually work with one photographer).
    """
    last_position = project.photos.aggregate(last=Max("position"))["last"]
    next_position = 0 if last_position is None else last_position + 1
    needs_cover = not project.photos.filter(is_cover=True).exists()

    photos = []
    for offset, file in enumerate(files):
        photo = Photo(
            project=project,
            image=file,
            position=next_position + offset,
            is_cover=needs_cover and offset == 0,
            credit=credit,
        )
        photo.full_clean()
        photo.save()
        photos.append(photo)
    return photos
