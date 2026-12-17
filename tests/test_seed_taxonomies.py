import pytest
from django.core.management import call_command

from catalog.models import Department, ProjectType, Service

pytestmark = pytest.mark.django_db


def test_creates_every_department_of_mendoza():
    call_command("seed_taxonomies")

    assert Department.objects.count() == 18
    assert set(Department.objects.filter(is_launch_area=True).values_list("slug", flat=True)) == {
        "capital",
        "godoy-cruz",
        "guaymallen",
        "las-heras",
        "lavalle",
        "lujan-de-cuyo",
        "maipu",
    }


def test_creates_project_types_and_services_in_order():
    call_command("seed_taxonomies")

    assert ProjectType.objects.count() == 7
    assert ProjectType.objects.first().slug == "vivienda-unifamiliar"
    assert Service.objects.count() == 7
    assert Service.objects.first().slug == "anteproyecto"


def test_running_it_twice_changes_nothing():
    call_command("seed_taxonomies")
    call_command("seed_taxonomies")

    assert Department.objects.count() == 18
    assert ProjectType.objects.count() == 7
    assert Service.objects.count() == 7


def test_restores_a_renamed_entry():
    call_command("seed_taxonomies")
    Department.objects.filter(slug="guaymallen").update(name="Guaymallen")

    call_command("seed_taxonomies")

    assert Department.objects.get(slug="guaymallen").name == "Guaymallén"
