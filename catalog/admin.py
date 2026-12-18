from django.contrib import admin, messages
from django.db.models import F
from django.utils.html import format_html

from catalog.forms import ProjectAdminForm
from catalog.models import Department, Member, Photo, Project, ProjectType, Service, Studio
from catalog.services import add_photos


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ["name", "is_launch_area"]
    list_filter = ["is_launch_area"]
    prepopulated_fields = {"slug": ["name"]}


@admin.register(ProjectType, Service)
class TaxonomyAdmin(admin.ModelAdmin):
    list_display = ["name", "position"]
    list_editable = ["position"]
    prepopulated_fields = {"slug": ["name"]}


class MemberInline(admin.TabularInline):
    model = Member
    extra = 1
    fields = ["full_name", "role", "license_number", "license_verified_at"]


class ProjectInline(admin.TabularInline):
    """Read-only list of a studio's projects; they are edited on their own page."""

    model = Project
    extra = 0
    fields = ["position", "title", "project_type", "department", "year", "status"]
    readonly_fields = fields
    show_change_link = True
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Studio)
class StudioAdmin(admin.ModelAdmin):
    list_display = ["name", "kind", "is_published", "plan", "terms_accepted_at"]
    list_filter = ["is_published", "kind", "plan", "departments"]
    search_fields = ["name", "members__full_name"]
    prepopulated_fields = {"slug": ["name"]}
    filter_horizontal = ["departments", "project_types", "services"]
    # Publishing gets its own action with checks in a later PR; until then it stays read-only.
    readonly_fields = ["is_published", "created_at", "updated_at"]
    inlines = [MemberInline, ProjectInline]
    fieldsets = [
        (
            "Perfil público",
            {
                "fields": [
                    "name",
                    "slug",
                    "kind",
                    "logo",
                    "description",
                    "founded_year",
                    "website_url",
                    "instagram_handle",
                ]
            },
        ),
        (
            "Alcance (filtros de búsqueda)",
            {
                "fields": [
                    "departments",
                    "project_types",
                    "services",
                    "size_ranges",
                    "client_segments",
                ]
            },
        ),
        (
            "Contacto (no se publica)",
            {"fields": ["contact_email", "whatsapp"]},
        ),
        (
            "Interno",
            {
                "fields": [
                    "plan",
                    "is_published",
                    "terms_accepted_at",
                    "terms_accepted_via",
                    "created_at",
                    "updated_at",
                ]
            },
        ),
    ]


class PhotoInline(admin.TabularInline):
    """Existing photos. New ones are added with the bulk upload field on the project form."""

    model = Photo
    extra = 0
    fields = ["preview", "image", "position", "is_cover", "credit", "is_render"]
    readonly_fields = ["preview"]

    @admin.display(description="vista previa")
    def preview(self, photo):
        if not photo.image_small:
            return "—"
        return format_html('<img src="{}" alt="" style="height: 72px">', photo.image_small.url)


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ["title", "studio", "position", "project_type", "department", "year", "status"]
    # Group by studio, then the same order the studio's profile uses.
    ordering = [
        "studio__name",
        F("position").asc(nulls_last=True),
        F("year").desc(nulls_last=True),
    ]
    list_filter = ["status", "project_type", "department"]
    list_select_related = ["studio", "project_type", "department"]
    search_fields = ["title", "studio__name"]
    autocomplete_fields = ["studio"]
    prepopulated_fields = {"slug": ["title"]}
    form = ProjectAdminForm
    inlines = [PhotoInline]

    def save_related(self, request, form, formsets, change):
        # Inline edits first, so new photos are positioned after the current ones.
        super().save_related(request, form, formsets, change)
        files = form.cleaned_data.get("new_photos") or []
        if files:
            photos = add_photos(form.instance, files, credit=form.cleaned_data["new_photos_credit"])
            self.message_user(request, f"Se agregaron {len(photos)} fotos.", messages.SUCCESS)
