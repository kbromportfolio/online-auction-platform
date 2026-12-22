from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import AuctionItem, Watchlist


watchlist = Blueprint("watchlist", __name__)


@watchlist.route("/auctions/<int:item_id>/watch", methods=["POST"])
@watchlist.route("/watchlist/add/<int:item_id>", methods=["POST"])
@watchlist.route("/watchlist/<int:item_id>/add", methods=["POST"])
@login_required
def add_to_watchlist(item_id):
    item = db.session.get(AuctionItem, item_id)
    if item is None:
        abort(404)

    entry = Watchlist.query.filter_by(
        user_id=current_user.id,
        auction_item_id=item.id,
    ).first()
    if entry is None:
        db.session.add(Watchlist(
            user_id=current_user.id,
            auction_item_id=item.id,
        ))
        try:
            db.session.commit()
            flash("Auction added to your watchlist.", "success")
        except IntegrityError:
            db.session.rollback()
    else:
        flash("This auction is already in your watchlist.", "info")
    return redirect(url_for("auctions.detail", item_id=item.id))


@watchlist.route("/auctions/<int:item_id>/watch/remove", methods=["POST"])
@watchlist.route("/auctions/<int:item_id>/unwatch", methods=["POST"])
@watchlist.route("/watchlist/remove/<int:item_id>", methods=["POST"])
@watchlist.route("/watchlist/<int:item_id>/remove", methods=["POST"])
@login_required
def remove_from_watchlist(item_id):
    entry = Watchlist.query.filter_by(
        user_id=current_user.id,
        auction_item_id=item_id,
    ).first()
    if entry is not None:
        db.session.delete(entry)
        db.session.commit()
        flash("Auction removed from your watchlist.", "success")
    else:
        flash("This auction is not in your watchlist.", "info")
    return redirect(url_for("auctions.detail", item_id=item_id))


@watchlist.route("/watchlist")
@watchlist.route("/account/watchlist")
@login_required
def view_watchlist():
    entries = (
        Watchlist.query.filter_by(user_id=current_user.id)
        .order_by(Watchlist.created_at.desc())
        .all()
    )
    return render_template("watchlist/list.html", entries=entries)