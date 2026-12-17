from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=db.func.now())

    selling_items = db.relationship(
        "AuctionItem",
        back_populates="seller",
        foreign_keys="AuctionItem.seller_id",
        cascade="all, delete-orphan",
    )
    bids = db.relationship(
        "Bid",
        back_populates="bidder",
        foreign_keys="Bid.bidder_id",
        cascade="all, delete-orphan",
    )
    purchases = db.relationship(
        "Sale",
        back_populates="buyer",
        foreign_keys="Sale.buyer_id",
        cascade="all, delete-orphan",
    )
    watchlist_entries = db.relationship(
        "Watchlist",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)