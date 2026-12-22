import re

from app.extensions import db
from app.models import AuctionItem, Category, User, Watchlist


def _csrf_token(response):
    match = re.search(rb'name="csrf_token"[^>]*value="([^"]+)"', response.data)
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


def test_watchlist_add_remove_and_view(app):
    seller = User(username="seller", email="seller@example.com")
    seller.set_password("test-password")
    watcher = User(username="watcher", email="watcher@example.com")
    watcher.set_password("test-password")
    category = Category(name="Fashion")
    item = AuctionItem(
        title="Vintage jacket",
        description="A vintage jacket for auction.",
        starting_price=20,
        current_price=20,
        seller=seller,
        category=category,
    )
    db.session.add_all([seller, watcher, category, item])
    db.session.commit()

    client = app.test_client()
    _login(client, watcher)
    detail = client.get(f"/auctions/{item.id}")
    add = client.post(
        f"/auctions/{item.id}/watch",
        data={"csrf_token": _csrf_token(detail)},
        follow_redirects=True,
    )
    assert add.status_code == 200
    assert Watchlist.query.one().user_id == watcher.id
    assert b"Vintage jacket" in client.get("/watchlist").data

    watchlist_page = client.get("/watchlist")
    remove = client.post(
        f"/auctions/{item.id}/watch/remove",
        data={"csrf_token": _csrf_token(watchlist_page)},
        follow_redirects=True,
    )
    assert remove.status_code == 200
    assert Watchlist.query.count() == 0