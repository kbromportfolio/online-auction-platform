from app.extensions import db


class Watchlist(db.Model):
    __tablename__ = "watchlists"
    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "auction_item_id",
            name="uq_watchlist_user_auction_item",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    auction_item_id = db.Column(
        db.Integer,
        db.ForeignKey("auction_items.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    created_at = db.Column(db.DateTime, nullable=False, default=db.func.now())

    user = db.relationship("User", back_populates="watchlist_entries")
    auction_item = db.relationship("AuctionItem", back_populates="watchlist_entries")