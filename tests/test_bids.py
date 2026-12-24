import re
from datetime import datetime, timedelta
from decimal import Decimal

from app.extensions import db
from app.models import AuctionItem, Bid, Category, Sale, User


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


def _auction(seller, category, end_time=None):
    return AuctionItem(
        title="Test auction",
        description="An auction used for bidding tests.",
        starting_price=Decimal("10.00"),
        current_price=Decimal("10.00"),
        seller=seller,
        category=category,
        end_time=end_time or datetime.utcnow() + timedelta(days=1),
    )


def test_bid_submission_updates_price_and_history(app):
    seller = User(username="seller", email="seller@example.com")
    seller.set_password("test-password")
    bidder = User(username="bidder", email="bidder@example.com")
    bidder.set_password("test-password")
    category = Category(name="Books")
    item = _auction(seller, category)
    db.session.add_all([seller, bidder, category, item])
    db.session.commit()

    client = app.test_client()
    _login(client, bidder)
    detail = client.get(f"/auctions/{item.id}")
    response = client.post(
        f"/auctions/{item.id}/bid",
        data={"csrf_token": _csrf_token(detail), "amount": "15.50"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert db.session.get(AuctionItem, item.id).current_price == Decimal("15.50")
    assert Bid.query.one().amount == Decimal("15.50")


def test_bid_rejects_expired_self_and_low_bids(app):
    seller = User(username="seller", email="seller@example.com")
    seller.set_password("test-password")
    bidder = User(username="bidder", email="bidder@example.com")
    bidder.set_password("test-password")
    category = Category(name="Collectibles")
    active = _auction(seller, category)
    expired = _auction(seller, category, datetime.utcnow() - timedelta(minutes=1))
    expired.title = "Expired auction"
    db.session.add_all([seller, bidder, category, active, expired])
    db.session.commit()

    client = app.test_client()
    _login(client, bidder)
    active_detail = client.get(f"/auctions/{active.id}")
    low = client.post(
        f"/auctions/{active.id}/bid",
        data={"csrf_token": _csrf_token(active_detail), "amount": "10.00"},
        follow_redirects=True,
    )
    assert b"must be greater" in low.data

    expired_detail = client.get(f"/auctions/{expired.id}")
    expired_response = client.post(
        f"/auctions/{expired.id}/bid",
        data={"csrf_token": _csrf_token(expired_detail), "amount": "20.00"},
        follow_redirects=True,
    )
    assert b"expired" in expired_response.data
    assert Bid.query.count() == 0

    account = client.get("/account")
    client.post(
        "/logout",
        data={"csrf_token": _csrf_token(account)},
        follow_redirects=False,
    )
    _login(client, seller)
    seller_detail = client.get(f"/auctions/{active.id}")
    self_bid = client.post(
        f"/auctions/{active.id}/bid",
        data={"csrf_token": _csrf_token(seller_detail), "amount": "20.00"},
        follow_redirects=True,
    )
    assert b"own auction" in self_bid.data
    assert Bid.query.count() == 0


def test_closing_auction_creates_sale(app):
    seller = User(username="seller", email="seller@example.com")
    seller.set_password("test-password")
    bidder = User(username="bidder", email="bidder@example.com")
    bidder.set_password("test-password")
    category = Category(name="Art")
    item = _auction(seller, category)
    db.session.add_all([seller, bidder, category, item])
    db.session.flush()
    db.session.add(Bid(amount=Decimal("25.00"), bidder=bidder, auction_item=item))
    item.current_price = Decimal("25.00")
    db.session.commit()

    client = app.test_client()
    _login(client, seller)
    page = client.get(f"/auctions/{item.id}")
    response = client.post(
        f"/auctions/{item.id}/close",
        data={"csrf_token": _csrf_token(page)},
        follow_redirects=True,
    )

    assert response.status_code == 200
    sale = Sale.query.one()
    assert sale.buyer_id == bidder.id
    assert sale.final_price == Decimal("25.00")


def test_detail_page_shows_reason_or_bid_form(app):
    seller = User(username="seller", email="seller@example.com")
    seller.set_password("test-password")
    bidder = User(username="bidder", email="bidder@example.com")
    bidder.set_password("test-password")
    category = Category(name="Art")
    item = _auction(seller, category)
    db.session.add_all([seller, bidder, category, item])
    db.session.commit()

    client = app.test_client()
    seller_detail = client.get(f"/auctions/{item.id}")
    assert b"Log in" in seller_detail.data

    _login(client, seller)
    seller_detail = client.get(f"/auctions/{item.id}")
    assert b"You cannot bid on your own auction." in seller_detail.data
    assert b'name="amount"' not in seller_detail.data

    client.get("/logout", follow_redirects=False)
    account = client.get("/account")
    if account.status_code == 302:
        _login(client, bidder)
    else:
        client.post(
            "/logout",
            data={"csrf_token": _csrf_token(account)},
            follow_redirects=False,
        )
        _login(client, bidder)

    bidder_detail = client.get(f"/auctions/{item.id}")
    assert b'name="amount"' in bidder_detail.data
    assert b'min="10.01"' in bidder_detail.data


def test_expired_auction_is_closed_automatically(app):
    seller = User(username="seller", email="seller@example.com")
    seller.set_password("test-password")
    bidder = User(username="bidder", email="bidder@example.com")
    bidder.set_password("test-password")
    category = Category(name="Art")
    item = _auction(
        seller,
        category,
        datetime.utcnow() - timedelta(minutes=1),
    )
    db.session.add_all([seller, bidder, category, item])
    db.session.flush()
    db.session.add(Bid(amount=Decimal("25.00"), bidder=bidder, auction_item=item))
    item.current_price = Decimal("25.00")
    db.session.commit()

    response = app.test_client().get("/")

    assert response.status_code == 200
    sale = Sale.query.one()
    assert sale.buyer_id == bidder.id
    assert sale.final_price == Decimal("25.00")