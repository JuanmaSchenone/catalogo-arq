# catalogo-arq

A directory of architecture studios and independent architects in Gran Mendoza, Argentina.
People who want to build, renovate or extend their home browse studios by area, project type,
services and project scale, look at their past work, and contact them. Every contact request is
recorded, so each studio can see how many clients the directory brought them.

> Working name. The product is in Spanish; the code and docs are in English.

**Status:** Milestone 0 (project setup). Runs locally only; there is no production deploy yet.

## Product decisions

| Area | Decision |
| --- | --- |
| Market | Private clients (new homes, renovations, extensions) in Gran Mendoza. Areas are departments (Capital, Godoy Cruz, Guaymallén, ...). |
| Discovery | A catalog of studios with filters: area, project type, services, scale (m² ranges) and finish level. No fees are shown. |
| Contact | The client fills in a form; the lead is stored and emailed to the studio, and only then are the studio's phone and WhatsApp revealed. |
| Supply | Studios are onboarded by hand and verified against the Mendoza College of Architects registry. Only the admin edits profiles for now. |
| Ordering | Random with a daily seed: fair to every studio and stable within a day. |
| Acquisition | SEO: indexable pages per area and project type, server-rendered. |
| Pricing | Free during launch. No payments in the MVP. |

## Stack

- **Python 3.14** and **Django 6.1**, managed with [uv](https://docs.astral.sh/uv/)
- **PostgreSQL**
- Server-rendered templates with **HTMX** (via `django-htmx`) and **Tailwind CSS** (standalone CLI via `django-tailwind-cli`, no Node)
- **pytest**, `pytest-django` and `factory_boy` for tests; **ruff** for linting and formatting
- **GitHub Actions** runs lint, migration checks and tests on every pull request

Configuration follows the twelve-factor approach: everything that differs between environments
comes from environment variables (see `.env.example`).

## Running it locally

Requirements: uv and a local PostgreSQL server.

```bash
uv sync                                  # install Python and dependencies
cp .env.example .env                     # then set DJANGO_SECRET_KEY
createdb catalogo_arq_development
uv run python manage.py migrate
uv run python manage.py createsuperuser
uv run python manage.py tailwind runserver   # Django + Tailwind in watch mode
```

The site runs at http://localhost:8000 and the admin at http://localhost:8000/admin/.

## Common commands

```bash
uv run pytest                            # tests
uv run ruff check . && uv run ruff format .
uv run python manage.py tailwind build   # one-off CSS build
```

## Layout

```
config/      settings, root URLs, WSGI/ASGI
core/        home page and shared pieces
templates/   project templates (base layout, pages)
tailwind/    Tailwind source CSS
assets/      static files (compiled CSS lands in assets/css/)
tests/       pytest suite
```

## Roadmap

1. **Milestone 0:** project setup, tooling and CI.
2. **Milestone 1:** data model and admin: studios, members, projects and photos (WebP variants, bulk upload), verification and consent records, local backup command.
3. **Milestone 2:** public site: home, filterable catalog, studio pages, SEO (sitemap, canonical URLs, schema.org).
4. **Milestone 3:** leads: contact form with spam protection, emails, contact reveal, metrics. This completes the MVP.
5. **Milestone 4:** production deploy.

After the MVP: lead follow-up emails, natural-language search with an LLM, architect accounts,
a project-first browsing mode, and a premium plan.
