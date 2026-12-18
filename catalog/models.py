from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q

from catalog import images
from catalog.fields import ChoiceArrayField


class Department(models.Model):
    """An administrative division of Mendoza province (Capital, Godoy Cruz, ...)."""

    name = models.CharField("nombre", max_length=60, unique=True)
    slug = models.SlugField(unique=True)
    is_launch_area = models.BooleanField(
        "zona de lanzamiento",
        default=False,
        help_text="Departamentos de Gran Mendoza, donde arranca la búsqueda.",
    )

    class Meta:
        ordering = ["name"]
        verbose_name = "departamento"
        verbose_name_plural = "departamentos"

    def __str__(self):
        return self.name


class ProjectType(models.Model):
    """A kind of project clients search by, such as a house or a winery."""

    name = models.CharField("nombre", max_length=60, unique=True)
    slug = models.SlugField(unique=True)
    position = models.PositiveSmallIntegerField("orden", default=0)

    class Meta:
        ordering = ["position", "name"]
        verbose_name = "tipo de obra"
        verbose_name_plural = "tipos de obra"

    def __str__(self):
        return self.name


class Service(models.Model):
    """A service a studio offers, such as design or site supervision."""

    name = models.CharField("nombre", max_length=60, unique=True)
    slug = models.SlugField(unique=True)
    position = models.PositiveSmallIntegerField("orden", default=0)

    class Meta:
        ordering = ["position", "name"]
        verbose_name = "servicio"
        verbose_name_plural = "servicios"

    def __str__(self):
        return self.name


def studio_logo_path(studio, filename):
    return f"studios/{studio.slug}/logo/{filename}"


class Studio(models.Model):
    """An architecture firm or an independent architect listed in the catalog."""

    class Kind(models.TextChoices):
        FIRM = "firm", "Estudio"
        INDEPENDENT = "independent", "Profesional independiente"

    class SizeRange(models.TextChoices):
        UP_TO_80 = "up_to_80", "Hasta 80 m²"
        FROM_80_TO_200 = "80_to_200", "De 80 a 200 m²"
        OVER_200 = "over_200", "Más de 200 m²"

    class ClientSegment(models.TextChoices):
        ECONOMY = "economy", "Económico"
        STANDARD = "standard", "Estándar"
        PREMIUM = "premium", "Premium"

    class Plan(models.TextChoices):
        FREE = "free", "Gratuito"
        PREMIUM = "premium", "Premium"

    class AcceptanceChannel(models.TextChoices):
        EMAIL = "email", "Mail"
        WHATSAPP = "whatsapp", "WhatsApp"

    # Public profile
    name = models.CharField("nombre", max_length=120)
    slug = models.SlugField(unique=True, help_text="Se usa en la URL: /estudios/<slug>.")
    kind = models.CharField("tipo", max_length=20, choices=Kind.choices, default=Kind.FIRM)
    logo = models.ImageField("logo o foto", upload_to=studio_logo_path, blank=True)
    description = models.TextField("descripción corta", max_length=500, blank=True)
    founded_year = models.PositiveSmallIntegerField("año de inicio", null=True, blank=True)
    website_url = models.URLField("sitio web", blank=True)
    instagram_handle = models.CharField(
        "Instagram", max_length=60, blank=True, help_text="Sin @, por ejemplo: estudio.ejemplo"
    )

    # Scope: what clients filter by
    departments = models.ManyToManyField(
        Department, related_name="studios", verbose_name="departamentos donde trabaja"
    )
    project_types = models.ManyToManyField(
        ProjectType, related_name="studios", verbose_name="tipos de obra"
    )
    services = models.ManyToManyField(Service, related_name="studios", verbose_name="servicios")
    size_ranges = ChoiceArrayField(
        models.CharField(max_length=20, choices=SizeRange.choices),
        verbose_name="escala de obra",
        default=list,
        blank=True,
    )
    client_segments = ChoiceArrayField(
        models.CharField(max_length=20, choices=ClientSegment.choices),
        verbose_name="tipo de cliente",
        default=list,
        blank=True,
    )

    # Contact: never shown on the profile, only revealed after a lead
    contact_email = models.EmailField("mail para consultas")
    # One number only: for studios the phone and WhatsApp are almost always the same.
    whatsapp = models.CharField(
        "WhatsApp", max_length=30, blank=True, help_text="Con código de área, ej.: 261 555 1234"
    )

    # Internal
    plan = models.CharField("plan", max_length=20, choices=Plan.choices, default=Plan.FREE)
    is_published = models.BooleanField("publicado", default=False)
    terms_accepted_at = models.DateTimeField("aceptación de términos", null=True, blank=True)
    terms_accepted_via = models.CharField(
        "aceptación recibida por",
        max_length=20,
        choices=AcceptanceChannel.choices,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "estudio"
        verbose_name_plural = "estudios"
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(terms_accepted_at__isnull=True, terms_accepted_via="")
                    | (Q(terms_accepted_at__isnull=False) & ~Q(terms_accepted_via=""))
                ),
                name="studio_terms_acceptance_complete",
                violation_error_message=(
                    "La aceptación necesita fecha y canal juntos, o ninguno de los dos."
                ),
            ),
        ]

    def __str__(self):
        return self.name


class Member(models.Model):
    """A person in a studio. Their license number is verified but never published."""

    studio = models.ForeignKey(
        Studio, on_delete=models.CASCADE, related_name="members", verbose_name="estudio"
    )
    full_name = models.CharField("nombre y apellido", max_length=120)
    role = models.CharField("rol en el estudio", max_length=80, blank=True)
    license_number = models.CharField("número de matrícula", max_length=30)
    license_verified_at = models.DateTimeField("matrícula verificada el", null=True, blank=True)

    class Meta:
        ordering = ["full_name"]
        verbose_name = "integrante"
        verbose_name_plural = "integrantes"

    def __str__(self):
        return self.full_name

    @property
    def is_license_verified(self):
        return self.license_verified_at is not None


class Project(models.Model):
    """A piece of work a studio shows on its profile, built or not."""

    class Status(models.TextChoices):
        BUILT = "built", "Construida"
        UNDER_CONSTRUCTION = "under_construction", "En obra"
        DESIGN = "design", "Proyecto"

    studio = models.ForeignKey(
        Studio, on_delete=models.CASCADE, related_name="projects", verbose_name="estudio"
    )
    title = models.CharField("nombre de la obra", max_length=120)
    slug = models.SlugField()
    project_type = models.ForeignKey(
        ProjectType,
        on_delete=models.PROTECT,
        related_name="projects",
        verbose_name="tipo de obra",
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name="projects",
        verbose_name="departamento",
    )
    locality = models.CharField("localidad", max_length=80, blank=True)
    area_m2 = models.PositiveIntegerField("superficie (m²)", null=True, blank=True)
    year = models.PositiveSmallIntegerField("año", null=True, blank=True)
    status = models.CharField("estado", max_length=20, choices=Status.choices, default=Status.BUILT)
    description = models.TextField("descripción corta", max_length=400, blank=True)
    position = models.PositiveSmallIntegerField(
        "orden",
        null=True,
        blank=True,
        help_text=(
            "Orden en la ficha del estudio. Vacío: se ordena por año, "
            "de la más nueva a la más vieja."
        ),
    )

    class Meta:
        # Projects with a position come first, in that order; the rest follow, newest first.
        ordering = [
            F("position").asc(nulls_last=True),
            F("year").desc(nulls_last=True),
            "title",
        ]
        verbose_name = "obra"
        verbose_name_plural = "obras"
        constraints = [
            models.UniqueConstraint(
                fields=["studio", "slug"],
                name="project_slug_unique_per_studio",
                violation_error_message="El estudio ya tiene una obra con ese slug.",
            ),
        ]

    def __str__(self):
        return f"{self.title} ({self.studio})"


def project_photo_path(photo, filename):
    project = photo.project
    return f"studios/{project.studio.slug}/projects/{project.slug}/{filename}"


class Photo(models.Model):
    """
    A photo or render of a project, with its photographer credit.

    On save, a newly uploaded image is cleaned up and gets three WebP variants
    (see catalog.images).
    """

    project = models.ForeignKey(
        Project, on_delete=models.CASCADE, related_name="photos", verbose_name="obra"
    )
    image = models.ImageField("imagen", upload_to=project_photo_path)
    # Size of the processed original, set by catalog.images. Pages use it to
    # reserve space for each image before it loads.
    width = models.PositiveIntegerField(null=True, editable=False)
    height = models.PositiveIntegerField(null=True, editable=False)
    image_small = models.ImageField(upload_to=project_photo_path, blank=True, editable=False)
    image_medium = models.ImageField(upload_to=project_photo_path, blank=True, editable=False)
    image_large = models.ImageField(upload_to=project_photo_path, blank=True, editable=False)
    position = models.PositiveSmallIntegerField("orden", default=0)
    is_cover = models.BooleanField("portada", default=False)
    credit = models.CharField(
        "crédito", max_length=120, blank=True, help_text='Autor de la foto, o "propia".'
    )
    is_render = models.BooleanField(
        "es render",
        default=False,
        help_text="Solo para obras en proyecto o en ejecución.",
    )

    class Meta:
        ordering = ["project", "position", "id"]
        verbose_name = "foto"
        verbose_name_plural = "fotos"
        constraints = [
            models.UniqueConstraint(
                fields=["project"],
                condition=Q(is_cover=True),
                name="photo_one_cover_per_project",
                violation_error_message="La obra ya tiene una foto de portada.",
            ),
        ]

    # Name of the image file as loaded from the database, to detect a new upload.
    _loaded_image_name = None

    def __str__(self):
        return f"{self.project.title} #{self.position}"

    def save(self, *args, **kwargs):
        if self.image and self.image.name != self._loaded_image_name:
            images.process_photo(self)
        super().save(*args, **kwargs)
        self._loaded_image_name = self.image.name

    @classmethod
    def from_db(cls, db, field_names, values, **kwargs):
        instance = super().from_db(db, field_names, values, **kwargs)
        if "image" in field_names:
            instance._loaded_image_name = instance.image.name
        return instance

    def clean(self):
        if self.is_render and self.project_id and self.project.status == Project.Status.BUILT:
            raise ValidationError(
                {"is_render": "Una obra construida tiene que mostrarse con fotos, no renders."}
            )
