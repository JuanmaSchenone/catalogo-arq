from django import forms

from catalog.models import Project


class MultipleImageInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):
    """An image field that accepts several files and validates each one as an image."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleImageInput(attrs={"accept": "image/*"}))
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        clean_one = super().clean
        if not data:
            clean_one(None, initial)  # raises "required" if the field is required
            return []
        files = data if isinstance(data, (list, tuple)) else [data]
        return [clean_one(file, initial) for file in files]


class ProjectAdminForm(forms.ModelForm):
    new_photos = MultipleImageField(
        label="Subir fotos",
        required=False,
        help_text=(
            "Podés elegir varias a la vez. Se agregan después de las que ya tiene la obra; "
            "si no hay portada, la primera pasa a ser la portada."
        ),
    )
    new_photos_credit = forms.CharField(
        label="Crédito para las fotos nuevas",
        required=False,
        max_length=120,
        help_text='Se aplica a todas las que subas ahora. Ej.: "Juan Pérez" o "propia".',
    )

    class Meta:
        model = Project
        fields = [
            "studio",
            "title",
            "slug",
            "project_type",
            "department",
            "locality",
            "area_m2",
            "year",
            "status",
            "description",
            "position",
        ]
