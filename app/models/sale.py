from app.extensions import db


class Sale(db.Model):
    __tablename__ = "sales"
    __table_args__ = (
        db.CheckConstraint("final_price > 0", name="ck_sale_final_price_positive"),
    )

    id = db.Column(db.Integer, primary_key=True)
    auction_item_id = db.Column(
        db.Integer,
        db.ForeignKey("auction_items.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    buyer_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    final_price = db.Column(db.Numeric(10, 2), nullable=False)
    sold_at = db.Column(db.DateTime, nullable=False, default=db.func.now())

    auction_item = db.relationship("AuctionItem", back_populates="sale")
    buyer = db.relationship(
        "User",
        back_populates="purchases",
        foreign_keys=[buyer_id],
    )