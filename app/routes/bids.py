from datetime import datetime
from decimal import Decimal, InvalidOperation

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.models import AuctionItem, Bid, Sale


bids = Blueprint("bids", __name__)


def _parse_amount(value):
    try:
        amount = Decimal(str(value).strip())
    except (InvalidOperation, AttributeError, ValueError):
        return None
    if not amount.is_finite():
        return None
    try:
        return amount.quantize(Decimal("0.01"))
    except InvalidOperation:
        return None


def close_expired_auctions():
    expired_items = (
        AuctionItem.query
        .filter(AuctionItem.end_time <= datetime.utcnow())
        .filter(
            ~AuctionItem.id.in_(
                db.session.query(Sale.auction_item_id)
            )
        )
        .all()
    )

    for item in expired_items:
        highest_bid = (
            Bid.query.filter_by(auction_item_id=item.id)
            .order_by(Bid.amount.desc(), Bid.created_at.asc())
            .first()
        )
        if highest_bid is not None:
            db.session.add(Sale(
                auction_item_id=item.id,
                buyer_id=highest_bid.bidder_id,
                final_price=highest_bid.amount,
            ))

    if expired_items:
        db.session.commit()


@bids.route("/auctions/<int:item_id>/bid", methods=["POST"])
@bids.route("/auctions/<int:item_id>/bids", methods=["POST"])
@bids.route("/bid/<int:item_id>", methods=["POST"])
@bids.route("/bids/place/<int:item_id>", methods=["POST"])
@bids.route("/auctions/<int:item_id>/bids/place", methods=["POST"])
@bids.route("/bids/<int:item_id>/place", methods=["POST"])
@login_required
def place_bid(item_id):
    item = db.session.get(AuctionItem, item_id)
    if item is None:
        abort(404)
    if item.sale is not None:
        flash("This auction has already ended.", "warning")
        return redirect(url_for("auctions.detail", item_id=item.id))
    if item.is_expired:
        flash("You cannot bid on an expired auction.", "warning")
        return redirect(url_for("auctions.detail", item_id=item.id))
    if item.seller_id == current_user.id:
        flash("You cannot bid on your own auction.", "danger")
        return redirect(url_for("auctions.detail", item_id=item.id))

    amount = _parse_amount(request.form.get("amount"))
    if amount is None or amount <= 0:
        flash("Enter a valid positive bid amount.", "danger")
        return redirect(url_for("auctions.detail", item_id=item.id))
    if amount <= item.current_price:
        flash(
            f"Bid must be greater than the current price of {item.current_price:.2f}.",
            "danger",
        )
        return redirect(url_for("auctions.detail", item_id=item.id))

    bid = Bid(amount=amount, bidder_id=current_user.id, auction_item_id=item.id)
    item.current_price = amount
    db.session.add(bid)
    db.session.commit()
    flash("Your bid was submitted successfully.", "success")
    return redirect(url_for("auctions.detail", item_id=item.id))


@bids.route("/auctions/<int:item_id>/bids")
@bids.route("/auctions/<int:item_id>/bid-history")
@bids.route("/bids/<int:item_id>/history")
@bids.route("/bids/auction/<int:item_id>")
@bids.route("/bids/history")
@bids.route("/account/bids")
@bids.route("/bid/history")
@login_required
def bid_history(item_id=None):
    if item_id is not None:
        item = db.session.get(AuctionItem, item_id)
        if item is None:
            abort(404)
        history = (
            Bid.query.filter_by(auction_item_id=item.id)
            .order_by(Bid.created_at.desc(), Bid.id.desc())
            .all()
        )
        return render_template("auctions/bids.html", auction=item, bids=history)

    history = (
        Bid.query.filter_by(bidder_id=current_user.id)
        .order_by(Bid.created_at.desc(), Bid.id.desc())
        .all()
    )
    return render_template("bids/history.html", bids=history)


@bids.route("/auctions/<int:item_id>/close", methods=["POST"])
@login_required
def close_auction(item_id):
    item = db.session.get(AuctionItem, item_id)
    if item is None:
        abort(404)
    if item.seller_id != current_user.id:
        abort(403)
    if item.sale is not None:
        flash("This auction has already been closed.", "warning")
        return redirect(url_for("auctions.detail", item_id=item.id))

    highest_bid = (
        Bid.query.filter_by(auction_item_id=item.id)
        .order_by(Bid.amount.desc(), Bid.created_at.asc())
        .first()
    )
    if highest_bid is None:
        flash("No bid was placed, so no sale was created.", "warning")
    else:
        db.session.add(Sale(
            auction_item_id=item.id,
            buyer_id=highest_bid.bidder_id,
            final_price=highest_bid.amount,
        ))
        db.session.commit()
        flash("The auction was closed and the winning sale was recorded.", "success")
    return redirect(url_for("auctions.detail", item_id=item.id))


@bids.route("/sales")
@bids.route("/account/sales")
@bids.route("/purchases")
@bids.route("/account/purchases")
@login_required
def sales():
    selling_sales = (
        Sale.query.join(AuctionItem)
        .filter(AuctionItem.seller_id == current_user.id)
        .order_by(Sale.sold_at.desc())
        .all()
    )
    purchases = (
        Sale.query.filter_by(buyer_id=current_user.id)
        .order_by(Sale.sold_at.desc())
        .all()
    )
    return render_template(
        "bids/sales.html",
        selling_sales=selling_sales,
        purchases=purchases,
    )