from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import AuctionItem, Bid, Category, Sale, User, Watchlist


def test_database_schema_persists_all_models_and_relationships(app):
    expected_tables = {
        "users",
        "categories",
        "auction_items",
        "bids",
        "sales",
        "watchlists",
    }
    assert expected_tables.issubset(db.metadata.tables)

    seller = User(username="seller", email="seller@example.com")
    seller.set_password("seller-password")
    buyer = User(username="buyer", email="buyer@example.com")
    buyer.set_password("buyer-password")
    category = Category(name="Collectibles")
    item = AuctionItem(
        title="Vintage camera",
        description="A working vintage camera.",
        starting_price=Decimal("25.00"),
        current_price=Decimal("30.00"),
        seller=seller,
        category=category,
    )
    bid = Bid(amount=Decimal("30.00"), bidder=buyer, auction_item=item)
    watchlist_entry = Watchlist(user=buyer, auction_item=item)
    sale = Sale(
        buyer=buyer,
        auction_item=item,
        final_price=Decimal("30.00"),
    )
    db.session.add_all([seller, buyer, category, item, bid, watchlist_entry, sale])
    db.session.commit()

    loaded_item = db.session.get(AuctionItem, item.id)
    assert loaded_item.seller.username == "seller"
    assert loaded_item.category.name == "Collectibles"
    assert loaded_item.bids[0].bidder.username == "buyer"
    assert loaded_item.sale.buyer.username == "buyer"
    assert buyer.watchlist_entries[0].auction_item.title == "Vintage camera"
    assert seller.check_password("seller-password")
    assert not seller.check_password("incorrect-password")


def test_user_cannot_add_same_item_to_watchlist_twice(app):
    user = User(username="watcher", email="watcher@example.com")
    user.set_password("watcher-password")
    category = Category(name="Books")
    item = AuctionItem(
        title="Book",
        description="A book.",
        starting_price=Decimal("5.00"),
        current_price=Decimal("5.00"),
        seller=user,
        category=category,
    )
    db.session.add_all([user, category, item])
    db.session.flush()
    db.session.add_all(
        [
            Watchlist(user=user, auction_item=item),
            Watchlist(user=user, auction_item=item),
        ]
    )

    with pytest.raises(IntegrityError):
        db.session.commit()
    db.session.rollback()


def test_database_enforces_foreign_keys(app):
    item = AuctionItem(
        title="Unowned item",
        description="This item references records that do not exist.",
        starting_price=Decimal("5.00"),
        current_price=Decimal("5.00"),
        seller_id=999,
        category_id=999,
    )
    db.session.add(item)

    with pytest.raises(IntegrityError):
        db.session.commit()
    db.session.rollback()
