from django import forms
from django.contrib.postgres.fields import ArrayField


class ChoiceArrayField(ArrayField):
    """
    A Postgres array of values from a fixed list of choices.

    Django's ArrayField is edited as comma-separated text by default. This one
    renders as checkboxes, and each value is still validated against the
    base field's choices.
    """

    def formfield(self, **kwargs):
        defaults = {
            "form_class": forms.TypedMultipleChoiceField,
            "choices": self.base_field.choices,
            "coerce": self.base_field.to_python,
            "widget": forms.CheckboxSelectMultiple,
        }
        defaults.update(kwargs)
        # Skip ArrayField.formfield, which always builds a SimpleArrayField.
        return super(ArrayField, self).formfield(**defaults)
