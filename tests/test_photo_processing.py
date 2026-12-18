import pytest

from catalog.models import Photo
from tests.factories import ProjectFactory
from tests.helpers import EXIF_ORIENTATION_ROTATE_90, jpeg_upload, open_stored

pytestmark = pytest.mark.django_db


def save_photo(upload):
    photo = Photo(project=ProjectFactory(), image=upload)
    photo.save()
    return photo


class TestOriginal:
    def test_large_originals_are_shrunk_to_4000_px(self):
        photo = save_photo(jpeg_upload(size=(5000, 3000)))

        image_format, size, _ = open_stored(photo.image)
        assert image_format == "JPEG"
        assert size == (4000, 2400)
        assert (photo.width, photo.height) == (4000, 2400)

    def test_small_originals_keep_their_size(self):
        photo = save_photo(jpeg_upload(size=(900, 600)))

        assert open_stored(photo.image)[1] == (900, 600)

    def test_phone_rotation_is_applied(self):
        photo = save_photo(jpeg_upload(size=(300, 100), orientation=EXIF_ORIENTATION_ROTATE_90))

        assert open_stored(photo.image)[1] == (100, 300)
        assert open_stored(photo.image_small)[1] == (100, 300)

    def test_metadata_is_removed(self):
        photo = save_photo(jpeg_upload(orientation=EXIF_ORIENTATION_ROTATE_90, camera="PhoneMaker"))

        for field in (photo.image, photo.image_small, photo.image_medium, photo.image_large):
            assert open_stored(field)[2] == {}, field.name


class TestVariants:
    def test_three_webp_sizes_are_generated(self):
        photo = save_photo(jpeg_upload(size=(5000, 3000)))

        assert open_stored(photo.image_small)[:2] == ("WEBP", (400, 240))
        assert open_stored(photo.image_medium)[:2] == ("WEBP", (1200, 720))
        assert open_stored(photo.image_large)[:2] == ("WEBP", (2000, 1200))

    def test_variants_are_never_upscaled(self):
        photo = save_photo(jpeg_upload(size=(900, 600)))

        assert open_stored(photo.image_small)[1] == (400, 267)
        assert open_stored(photo.image_medium)[1] == (900, 600)
        assert open_stored(photo.image_large)[1] == (900, 600)

    def test_files_live_in_the_project_folder(self):
        photo = save_photo(jpeg_upload(name="living.jpg"))

        folder = f"studios/{photo.project.studio.slug}/projects/{photo.project.slug}/"
        assert photo.image.name == f"{folder}living.jpg"
        assert photo.image_small.name == f"{folder}living-400.webp"


class TestReprocessing:
    def test_saving_other_fields_does_not_reprocess(self):
        photo = save_photo(jpeg_upload())
        names = (photo.image.name, photo.image_small.name)

        reloaded = Photo.objects.get(pk=photo.pk)
        reloaded.credit = "Otra persona"
        reloaded.save()

        assert (reloaded.image.name, reloaded.image_small.name) == names

    def test_a_new_upload_is_processed(self):
        photo = save_photo(jpeg_upload(name="antes.jpg"))

        reloaded = Photo.objects.get(pk=photo.pk)
        reloaded.image = jpeg_upload(name="despues.jpg", size=(1000, 500))
        reloaded.save()

        assert reloaded.image_small.name.endswith("despues-400.webp")
        assert open_stored(reloaded.image_small)[1] == (400, 200)
