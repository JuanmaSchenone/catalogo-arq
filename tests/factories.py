import factory
from factory.django import DjangoModelFactory

from catalog.models import Department, Member, Photo, Project, ProjectType, Service, Studio


class DepartmentFactory(DjangoModelFactory):
    class Meta:
        model = Department
        django_get_or_create = ["slug"]

    name = factory.Sequence(lambda n: f"Departamento {n}")
    slug = factory.Sequence(lambda n: f"departamento-{n}")
    is_launch_area = True


class ProjectTypeFactory(DjangoModelFactory):
    class Meta:
        model = ProjectType
        django_get_or_create = ["slug"]

    name = factory.Sequence(lambda n: f"Tipo de obra {n}")
    slug = factory.Sequence(lambda n: f"tipo-de-obra-{n}")


class ServiceFactory(DjangoModelFactory):
    class Meta:
        model = Service
        django_get_or_create = ["slug"]

    name = factory.Sequence(lambda n: f"Servicio {n}")
    slug = factory.Sequence(lambda n: f"servicio-{n}")


class StudioFactory(DjangoModelFactory):
    class Meta:
        model = Studio

    name = factory.Sequence(lambda n: f"Estudio {n}")
    slug = factory.Sequence(lambda n: f"estudio-{n}")
    contact_email = factory.Sequence(lambda n: f"estudio{n}@example.com")


class MemberFactory(DjangoModelFactory):
    class Meta:
        model = Member

    studio = factory.SubFactory(StudioFactory)
    full_name = factory.Sequence(lambda n: f"Arquitecta {n}")
    license_number = factory.Sequence(lambda n: f"{1000 + n}")


class ProjectFactory(DjangoModelFactory):
    class Meta:
        model = Project

    studio = factory.SubFactory(StudioFactory)
    title = factory.Sequence(lambda n: f"Casa {n}")
    slug = factory.Sequence(lambda n: f"casa-{n}")
    project_type = factory.SubFactory(ProjectTypeFactory)
    department = factory.SubFactory(DepartmentFactory)


class PhotoFactory(DjangoModelFactory):
    class Meta:
        model = Photo

    project = factory.SubFactory(ProjectFactory)
    image = factory.django.ImageField(width=40, height=30)
