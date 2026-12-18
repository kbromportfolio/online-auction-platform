import re

from app.extensions import db
from app.models import User


def _csrf_token(response):
    match = re.search(
        rb'name="csrf_token"[^>]*value="([^"]+)"',
        response.data,
    )
    assert match is not None
    return match.group(1).decode()


def test_registration_creates_hashed_password_and_authenticates_user(app):
    client = app.test_client()
    response = client.get("/register")

    response = client.post(
        "/register",
        data={
            "csrf_token": _csrf_token(response),
            "username": "new-bidder",
            "email": "bidder@example.com",
            "password": "secure-password",
            "confirm_password": "secure-password",
            "submit": "Create account",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Signed in as new-bidder" in response.data
    user = User.query.filter_by(email="bidder@example.com").one()
    assert user.password_hash != "secure-password"
    assert user.check_password("secure-password")


def test_registration_rejects_duplicate_email(app):
    user = User(username="existing-bidder", email="taken@example.com")
    user.set_password("secure-password")
    db.session.add(user)
    db.session.commit()

    client = app.test_client()
    response = client.get("/register")
    response = client.post(
        "/register",
        data={
            "csrf_token": _csrf_token(response),
            "username": "another-bidder",
            "email": "taken@example.com",
            "password": "secure-password",
            "confirm_password": "secure-password",
            "submit": "Create account",
        },
    )

    assert response.status_code == 200
    assert b"already registered" in response.data
    assert User.query.count() == 1


def test_login_logout_and_protected_account(app):
    user = User(username="returning-bidder", email="returning@example.com")
    user.set_password("secure-password")
    db.session.add(user)
    db.session.commit()

    client = app.test_client()
    protected_response = client.get("/account")
    assert protected_response.status_code == 302
    assert "/login?next=%2Faccount" in protected_response.headers["Location"]

    login_page = client.get("/login")
    response = client.post(
        "/login",
        data={
            "csrf_token": _csrf_token(login_page),
            "email": "returning@example.com",
            "password": "secure-password",
            "submit": "Log in",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Signed in as returning-bidder" in response.data

    account_page = client.get("/account")
    response = client.post(
        "/logout",
        data={"csrf_token": _csrf_token(account_page)},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"You have been logged out." in response.data
    assert client.get("/account").status_code == 302


def test_authentication_forms_require_csrf_token(app):
    response = app.test_client().post(
        "/login",
        data={"email": "bidder@example.com", "password": "secure-password"},
    )

    assert response.status_code == 400