from django.urls import reverse


def test_home_renders_in_spanish(client):
    response = client.get(reverse("core:home"))

    assert response.status_code == 200
    assert '<html lang="es">' in response.content.decode()
    assert "Encontrá el arquitecto para tu obra" in response.content.decode()


def test_home_loads_htmx(client):
    response = client.get(reverse("core:home"))

    assert "htmx" in response.content.decode()


def test_admin_login_page_is_available(client, db):
    response = client.get(reverse("admin:login"))

    assert response.status_code == 200
