import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from catalog.services import add_photos
from tests.factories import PhotoFactory, ProjectFactory
from tests.helpers import jpeg_upload

pytestmark = pytest.mark.django_db


class TestAddPhotos:
    def test_first_photo_becomes_the_cover_when_there_is_none(self):
        project = ProjectFactory()

        photos = add_photos(project, [jpeg_upload("a.jpg"), jpeg_upload("b.jpg")])

        assert [photo.is_cover for photo in photos] == [True, False]
        assert [photo.position for photo in photos] == [0, 1]

    def test_new_photos_go_after_the_existing_ones(self):
        project = ProjectFactory()
        PhotoFactory(project=project, position=4, is_cover=True)

        photos = add_photos(project, [jpeg_upload("a.jpg"), jpeg_upload("b.jpg")])

        assert [photo.position for photo in photos] == [5, 6]
        assert not any(photo.is_cover for photo in photos)

    def test_credit_applies_to_every_new_photo(self):
        photos = add_photos(
            ProjectFactory(), [jpeg_upload("a.jpg"), jpeg_upload("b.jpg")], credit="Ana Foto"
        )

        assert {photo.credit for photo in photos} == {"Ana Foto"}


def project_form_data(project, **extra):
    """The project change form as the admin posts it, with no inline edits."""
    return {
        "studio": project.studio.pk,
        "title": project.title,
        "slug": project.slug,
        "project_type": project.project_type.pk,
        "department": project.department.pk,
        "locality": "",
        "area_m2": "",
        "year": "",
        "status": project.status,
        "description": "",
        "position": "",
        "photos-TOTAL_FORMS": "0",
        "photos-INITIAL_FORMS": "0",
        "photos-MIN_NUM_FORMS": "0",
        "photos-MAX_NUM_FORMS": "1000",
        "new_photos_credit": "",
        **extra,
    }


class TestAdminBulkUpload:
    def test_uploads_several_photos_at_once(self, admin_client):
        project = ProjectFactory()
        url = reverse("admin:catalog_project_change", args=[project.pk])

        response = admin_client.post(
            url,
            project_form_data(
                project,
                new_photos=[jpeg_upload("a.jpg"), jpeg_upload("b.jpg"), jpeg_upload("c.jpg")],
                new_photos_credit="Fotógrafa Ejemplo",
            ),
        )

        assert response.status_code == 302
        assert project.photos.count() == 3
        assert project.photos.filter(is_cover=True).count() == 1
        assert set(project.photos.values_list("credit", flat=True)) == {"Fotógrafa Ejemplo"}

    def test_rejects_files_that_are_not_images(self, admin_client):
        project = ProjectFactory()
        url = reverse("admin:catalog_project_change", args=[project.pk])
        not_an_image = SimpleUploadedFile("notas.txt", b"hola", content_type="text/plain")

        response = admin_client.post(url, project_form_data(project, new_photos=[not_an_image]))

        assert response.status_code == 200  # the form is shown again with the error
        assert project.photos.count() == 0

    def test_saving_without_files_changes_no_photos(self, admin_client):
        project = ProjectFactory()
        url = reverse("admin:catalog_project_change", args=[project.pk])

        response = admin_client.post(url, project_form_data(project))

        assert response.status_code == 302
        assert project.photos.count() == 0
