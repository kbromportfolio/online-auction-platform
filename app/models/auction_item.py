from datetime import datetime, timedelta, timezone
from decimal import Decimal

from app.extensions import db


class AuctionItem(db.Model):
    __tablename__ = "auction_items"
    __table_args__ = (
        db.CheckConstraint("starting_price > 0", name="ck_auction_starting_price_positive"),
        db.CheckConstraint("current_price >= starting_price", name="ck_auction_current_price"),
    )

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, nullable=False)
    starting_price = db.Column(db.Numeric(10, 2), nullable=False)
    current_price = db.Column(db.Numeric(10, 2), nullable=False)
    seller_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    category_id = db.Column(
        db.Integer,
        db.ForeignKey("categories.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    image_filename = db.Column(db.String(255))
    end_time = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.utcnow() + timedelta(days=7),
    )
    created_at = db.Column(db.DateTime, nullable=False, default=db.func.now())

    seller = db.relationship(
        "User",
        back_populates="selling_items",
        foreign_keys=[seller_id],
    )
    category = db.relationship("Category", back_populates="auction_items")
    bids = db.relationship(
        "Bid",
        back_populates="auction_item",
        cascade="all, delete-orphan",
    )
    sale = db.relationship(
        "Sale",
        back_populates="auction_item",
        cascade="all, delete-orphan",
        uselist=False,
    )
    watchlist_entries = db.relationship(
        "Watchlist",
        back_populates="auction_item",
        cascade="all, delete-orphan",
    )

    @property
    def end_date(self):
        return self.end_time

    @end_date.setter
    def end_date(self, value):
        self.end_time = value

    @property
    def expires_at(self):
        return self.end_time

    @expires_at.setter
    def expires_at(self, value):
        self.end_time = value

    @property
    def is_expired(self):
        if self.end_time is None:
            return False
        if self.end_time.tzinfo is not None:
            return datetime.now(timezone.utc) >= self.end_time
        return datetime.utcnow() >= self.end_time

    @property
    def minimum_bid(self):
        return (self.current_price or Decimal("0.00")) + Decimal("0.01")