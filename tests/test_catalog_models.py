import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.forms import CheckboxSelectMultiple, modelform_factory
from django.utils import timezone

from catalog.models import Project, Studio
from tests.factories import PhotoFactory, ProjectFactory, StudioFactory

pytestmark = pytest.mark.django_db


class TestPhotoCover:
    def test_a_project_has_at_most_one_cover(self):
        cover = PhotoFactory(is_cover=True)
        second = PhotoFactory.build(project=cover.project, is_cover=True)

        with pytest.raises(ValidationError, match="ya tiene una foto de portada"):
            second.full_clean()

    def test_the_database_rejects_a_second_cover_too(self):
        cover = PhotoFactory(is_cover=True)

        with pytest.raises(IntegrityError):
            PhotoFactory(project=cover.project, is_cover=True)

    def test_each_project_can_have_its_own_cover(self):
        PhotoFactory(is_cover=True)
        PhotoFactory(is_cover=True)

    def test_a_project_can_have_many_photos_that_are_not_covers(self):
        project = ProjectFactory()
        PhotoFactory.create_batch(3, project=project, is_cover=False)

        assert project.photos.count() == 3


class TestPhotoRender:
    def test_a_built_project_cannot_show_renders(self):
        photo = PhotoFactory.build(
            project=ProjectFactory(status=Project.Status.BUILT), is_render=True
        )

        with pytest.raises(ValidationError) as error:
            photo.full_clean()

        assert "is_render" in error.value.message_dict

    @pytest.mark.parametrize("status", [Project.Status.DESIGN, Project.Status.UNDER_CONSTRUCTION])
    def test_unbuilt_projects_can_show_renders(self, status):
        photo = PhotoFactory.build(project=ProjectFactory(status=status), is_render=True)

        photo.full_clean()


class TestProjectSlug:
    def test_slug_is_unique_within_a_studio(self):
        project = ProjectFactory(slug="casa-chacras")
        duplicate = ProjectFactory.build(
            studio=project.studio,
            slug="casa-chacras",
            project_type=project.project_type,
            department=project.department,
        )

        with pytest.raises(ValidationError, match="ya tiene una obra con ese slug"):
            duplicate.full_clean()

    def test_two_studios_can_use_the_same_slug(self):
        ProjectFactory(slug="casa-chacras")
        ProjectFactory(slug="casa-chacras")


class TestTermsAcceptance:
    def test_date_without_channel_is_rejected(self):
        with pytest.raises(IntegrityError):
            StudioFactory(terms_accepted_at=timezone.now(), terms_accepted_via="")

    def test_channel_without_date_is_rejected(self):
        with pytest.raises(IntegrityError):
            StudioFactory(terms_accepted_at=None, terms_accepted_via="email")

    def test_date_and_channel_together_are_accepted(self):
        StudioFactory(terms_accepted_at=timezone.now(), terms_accepted_via="whatsapp")

    def test_neither_is_accepted(self):
        StudioFactory()


class TestChoiceArrayField:
    StudioScopeForm = modelform_factory(Studio, fields=["size_ranges", "client_segments"])

    def test_is_edited_with_checkboxes(self):
        form = self.StudioScopeForm()

        assert isinstance(form.fields["size_ranges"].widget, CheckboxSelectMultiple)
        assert isinstance(form.fields["client_segments"].widget, CheckboxSelectMultiple)

    def test_saves_the_selected_values(self):
        studio = StudioFactory()
        form = self.StudioScopeForm(
            data={"size_ranges": ["up_to_80", "over_200"], "client_segments": ["premium"]},
            instance=studio,
        )

        assert form.is_valid(), form.errors
        form.save()
        studio.refresh_from_db()
        assert studio.size_ranges == ["up_to_80", "over_200"]
        assert studio.client_segments == ["premium"]

    def test_rejects_values_outside_the_choices(self):
        form = self.StudioScopeForm(data={"size_ranges": ["huge"], "client_segments": []})

        assert not form.is_valid()
        assert "size_ranges" in form.errors

    def test_can_be_left_empty(self):
        form = self.StudioScopeForm(data={}, instance=StudioFactory())

        assert form.is_valid(), form.errors

    def test_filters_with_overlap(self):
        small = StudioFactory(size_ranges=["up_to_80"])
        StudioFactory(size_ranges=["over_200"])

        matches = Studio.objects.filter(size_ranges__overlap=["up_to_80", "80_to_200"])

        assert list(matches) == [small]


class TestProjectOrdering:
    def titles(self, studio):
        return list(studio.projects.values_list("title", flat=True))

    def test_without_positions_newest_comes_first(self):
        studio = StudioFactory()
        ProjectFactory(studio=studio, title="2015", year=2015)
        ProjectFactory(studio=studio, title="2024", year=2024)
        ProjectFactory(studio=studio, title="Sin año", year=None)

        assert self.titles(studio) == ["2024", "2015", "Sin año"]

    def test_positions_decide_the_order(self):
        studio = StudioFactory()
        ProjectFactory(studio=studio, title="Segunda", year=2024, position=2)
        ProjectFactory(studio=studio, title="Primera", year=2010, position=1)

        assert self.titles(studio) == ["Primera", "Segunda"]

    def test_projects_without_position_follow_the_ones_with_it(self):
        studio = StudioFactory()
        ProjectFactory(studio=studio, title="Sin orden, nueva", year=2025)
        ProjectFactory(studio=studio, title="Con orden", year=2005, position=1)
        ProjectFactory(studio=studio, title="Sin orden, vieja", year=2012)

        assert self.titles(studio) == ["Con orden", "Sin orden, nueva", "Sin orden, vieja"]
