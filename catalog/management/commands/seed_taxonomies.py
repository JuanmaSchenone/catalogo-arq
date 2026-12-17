from django.core.management.base import BaseCommand
from django.db import transaction

from catalog.models import Department, ProjectType, Service

# (slug, name, is_launch_area). The slugs appear in public URLs: never change one
# that is already published.
DEPARTMENTS = [
    ("capital", "Capital", True),
    ("general-alvear", "General Alvear", False),
    ("godoy-cruz", "Godoy Cruz", True),
    ("guaymallen", "Guaymallén", True),
    ("junin", "Junín", False),
    ("la-paz", "La Paz", False),
    ("las-heras", "Las Heras", True),
    ("lavalle", "Lavalle", True),
    ("lujan-de-cuyo", "Luján de Cuyo", True),
    ("maipu", "Maipú", True),
    ("malargue", "Malargüe", False),
    ("rivadavia", "Rivadavia", False),
    ("san-carlos", "San Carlos", False),
    ("san-martin", "San Martín", False),
    ("san-rafael", "San Rafael", False),
    ("santa-rosa", "Santa Rosa", False),
    ("tunuyan", "Tunuyán", False),
    ("tupungato", "Tupungato", False),
]

# (slug, name), in the order they are shown.
PROJECT_TYPES = [
    ("vivienda-unifamiliar", "Vivienda unifamiliar"),
    ("ampliacion-y-reforma", "Ampliación y reforma"),
    ("interiorismo", "Interiorismo"),
    ("comercial-y-oficinas", "Comercial y oficinas"),
    ("vivienda-multifamiliar", "Vivienda multifamiliar"),
    ("bodegas-y-enoturismo", "Bodegas y enoturismo"),
    ("fincas-y-casas-de-campo", "Fincas y casas de campo"),
]

SERVICES = [
    ("anteproyecto", "Anteproyecto"),
    ("proyecto-ejecutivo", "Proyecto ejecutivo"),
    ("direccion-de-obra", "Dirección de obra"),
    ("tramites-municipales", "Trámites municipales"),
    ("llave-en-mano", "Construcción llave en mano"),
    ("interiorismo", "Interiorismo"),
    ("paisajismo", "Paisajismo"),
]


class Command(BaseCommand):
    help = "Create or update departments, project types and services. Safe to run repeatedly."

    @transaction.atomic
    def handle(self, *args, **options):
        for slug, name, is_launch_area in DEPARTMENTS:
            Department.objects.update_or_create(
                slug=slug, defaults={"name": name, "is_launch_area": is_launch_area}
            )
        for position, (slug, name) in enumerate(PROJECT_TYPES):
            ProjectType.objects.update_or_create(
                slug=slug, defaults={"name": name, "position": position}
            )
        for position, (slug, name) in enumerate(SERVICES):
            Service.objects.update_or_create(
                slug=slug, defaults={"name": name, "position": position}
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"{Department.objects.count()} departments, "
                f"{ProjectType.objects.count()} project types, "
                f"{Service.objects.count()} services."
            )
        )
