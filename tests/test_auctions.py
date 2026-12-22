import io
import re

from app.extensions import db
from app.models import AuctionItem, Category, User


def _csrf_token(response):
    match = re.search(
        rb'name="csrf_token"[^>]*value="([^"]+)"',
        response.data,
    )
    assert match is not None
    return match.group(1).decode()


def _login(client, user):
    page = client.get("/login")
    return client.post(
        "/login",
        data={
            "csrf_token": _csrf_token(page),
            "email": user.email,
            "password": "test-password",
            "submit": "Log in",
        },
    )


def test_seller_can_create_list_view_edit_and_delete_auction(app):
    user = User(username="seller", email="seller@example.com")
    user.set_password("test-password")
    category = Category(name="Electronics")
    db.session.add_all([user, category])
    db.session.commit()

    client = app.test_client()
    _login(client, user)

    create_page = client.get("/auctions/create")
    response = client.post(
        "/auctions/create",
        data={
            "csrf_token": _csrf_token(create_page),
            "title": "Vintage radio",
            "description": "A fully working vintage radio.",
            "starting_price": "25.00",
            "category_id": str(category.id),
            "image": (io.BytesIO(b"not-a-real-image"), "radio.png"),
            "submit": "Create auction",
        },
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert response.status_code == 200
    item = AuctionItem.query.one()
    assert item.title == "Vintage radio"
    assert item.current_price == item.starting_price
    assert item.image_filename is not None

    listing = client.get("/auctions")
    assert b"Vintage radio" in listing.data
    detail = client.get(f"/auctions/{item.id}")
    assert b"Vintage radio" in detail.data

    edit_page = client.get(f"/auctions/{item.id}/edit")
    response = client.post(
        f"/auctions/{item.id}/edit",
        data={
            "csrf_token": _csrf_token(edit_page),
            "title": "Restored radio",
            "description": "A restored and working vintage radio.",
            "starting_price": "30.00",
            "category_id": str(category.id),
            "submit": "Save changes",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert AuctionItem.query.one().title == "Restored radio"

    manage_page = client.get("/auctions/manage")
    delete = client.post(
        f"/auctions/{item.id}/delete",
        data={"csrf_token": _csrf_token(manage_page)},
        follow_redirects=True,
    )
    assert delete.status_code == 200
    assert AuctionItem.query.count() == 0


def test_auction_creation_requires_login(app):
    response = app.test_client().get("/auctions/create")
    assert response.status_code == 302
    assert "/login?next=" in response.headers["Location"]


def test_auction_listing_supports_category_and_search(app):
    seller = User(username="seller", email="seller@example.com")
    seller.set_password("test-password")
    category = Category(name="Books")
    item = AuctionItem(
        title="Rare novel",
        description="A signed first edition.",
        starting_price=20,
        current_price=20,
        seller=seller,
        category=category,
    )
    db.session.add_all([seller, category, item])
    db.session.commit()

    response = app.test_client().get(
        "/auctions",
        query_string={"category": category.id, "q": "rare"},
    )
    assert response.status_code == 200
    assert b"Rare novel" in response.data


def test_auction_listing_supports_price_filters(app):
    seller = User(username="seller", email="seller@example.com")
    seller.set_password("test-password")
    category = Category(name="Collectibles")
    inexpensive = AuctionItem(
        title="Small collectible",
        description="An inexpensive item.",
        starting_price=10,
        current_price=10,
        seller=seller,
        category=category,
    )
    expensive = AuctionItem(
        title="Rare collectible",
        description="A valuable item.",
        starting_price=100,
        current_price=100,
        seller=seller,
        category=category,
    )
    db.session.add_all([seller, category, inexpensive, expensive])
    db.session.commit()

    response = app.test_client().get(
        "/auctions",
        query_string={"min_price": "50", "max_price": "150"},
    )
    assert response.status_code == 200
    assert b"Rare collectible" in response.data
    assert b"Small collectible" not in response.data


def test_auction_listing_is_paginated(app):
    seller = User(username="seller", email="seller@example.com")
    seller.set_password("test-password")
    category = Category(name="Books")
    db.session.add_all([seller, category])

    for number in range(12):
        db.session.add(AuctionItem(
            title=f"Book {number}",
            description="A paginated test listing.",
            starting_price=number + 1,
            current_price=number + 1,
            seller=seller,
            category=category,
        ))
    db.session.commit()

    client = app.test_client()
    first_page = client.get("/auctions")
    assert first_page.status_code == 200
    assert b"Page 1 of 2" in first_page.data
    assert b"Next" in first_page.data

    second_page = client.get("/auctions", query_string={"page": 2})
    assert second_page.status_code == 200
    assert b"Page 2 of 2" in second_page.data
    assert b"Previous" in second_page.data