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