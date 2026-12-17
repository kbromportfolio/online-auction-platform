from app.extensions import db


class Bid(db.Model):
    __tablename__ = "bids"
    __table_args__ = (
        db.CheckConstraint("amount > 0", name="ck_bid_amount_positive"),
    )

    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    bidder_id = db.Column(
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

    bidder = db.relationship(
        "User",
        back_populates="bids",
        foreign_keys=[bidder_id],
    )
    auction_item = db.relationship("AuctionItem", back_populates="bids")