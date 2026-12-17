import pytest
from django.urls import reverse

from tests.factories import MemberFactory, PhotoFactory, ProjectFactory, StudioFactory

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize("model", ["studio", "project", "department", "projecttype", "service"])
def test_changelist_and_add_pages_load(admin_client, model):
    for view in ("changelist", "add"):
        response = admin_client.get(reverse(f"admin:catalog_{model}_{view}"))

        assert response.status_code == 200, f"{model} {view}"


def test_studio_page_shows_members_and_projects(admin_client):
    studio = StudioFactory()
    MemberFactory(studio=studio, full_name="Ana Pérez")
    ProjectFactory(studio=studio, title="Casa Chacras")

    response = admin_client.get(reverse("admin:catalog_studio_change", args=[studio.pk]))

    content = response.content.decode()
    assert "Ana Pérez" in content
    assert "Casa Chacras" in content


def test_studio_cannot_be_published_from_the_form_yet(admin_client):
    studio = StudioFactory()

    response = admin_client.get(reverse("admin:catalog_studio_change", args=[studio.pk]))

    assert 'name="is_published"' not in response.content.decode()


def test_project_page_lists_its_photos(admin_client):
    photo = PhotoFactory(credit="Fotógrafo Ejemplo")

    response = admin_client.get(reverse("admin:catalog_project_change", args=[photo.project.pk]))

    assert "Fotógrafo Ejemplo" in response.content.decode()
