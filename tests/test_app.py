import pytest

from app import create_app


@pytest.fixture
def app():
    flask_app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test-secret",
            "APP_USERNAME": "admin",
            "APP_PASSWORD": "password123",
        }
    )
    return flask_app


@pytest.fixture
def client(app):
    return app.test_client()


def login(client, username="admin", password="password123"):
    return client.post(
        "/",
        data={"username": username, "password": password},
        follow_redirects=False,
    )


def authenticate(client):
    response = login(client)
    assert response.status_code == 302


def test_login_page_renders(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"LOGIN" in response.data


def test_successful_login_redirects_to_welcome_page(client):
    response = login(client)

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/welcomepage")


def test_invalid_login_shows_error_message(client):
    response = login(client, password="wrong-password")

    assert response.status_code == 200
    assert b"Invalid credentials" in response.data


def test_authenticated_user_can_open_product_page(client):
    authenticate(client)

    response = client.get("/welcomepage")

    assert response.status_code == 200
    assert b"Crypto Store" in response.data


def test_protected_routes_redirect_when_not_logged_in(client):
    response = client.get("/welcomepage")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")


def test_place_order_rejects_unknown_product(client):
    authenticate(client)

    response = client.get("/place_order?product=99")

    assert response.status_code == 404
    assert b"Product not found" in response.data


def test_submit_order_renders_confirmation_for_valid_input(client):
    authenticate(client)

    response = client.post(
        "/submit_order",
        data={
            "product_id": "1",
            "name": "Jane Doe",
            "address": "123 Market Street",
            "quantity": "2",
        },
    )

    assert response.status_code == 200
    assert b"Jane Doe" in response.data
    assert b"Product ID: <strong>1</strong>" in response.data


def test_submit_order_rejects_invalid_quantity(client):
    authenticate(client)

    response = client.post(
        "/submit_order",
        data={
            "product_id": "1",
            "name": "Jane Doe",
            "address": "123 Market Street",
            "quantity": "0",
        },
    )

    assert response.status_code == 400
    assert b"Quantity must be at least 1." in response.data


def test_healthcheck_returns_ok(client):
    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json == {"status": "ok"}
