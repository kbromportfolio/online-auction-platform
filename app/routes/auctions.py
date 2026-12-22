import os
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation
from uuid import uuid4

from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import or_
from werkzeug.utils import secure_filename

from app.extensions import db
from app.forms.auction_form import AuctionForm
from app.models import AuctionItem, Category


auctions = Blueprint("auctions", __name__)

ALLOWED_IMAGE_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "webp"}


def _category_choices():
    return [(category.id, category.name) for category in Category.query.order_by(Category.name).all()]


# Public helper kept for templates and application integrations.
category_choices = _category_choices


def _ensure_categories():
    if Category.query.count() == 0:
        for name in ("Antiques", "Art", "Books", "Collectibles", "Electronics", "Fashion", "Home", "Sports"):
            db.session.add(Category(name=name))
        db.session.commit()


def _allowed_image(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_IMAGE_EXTENSIONS


def _parse_end_time(value):
    if value:
        try:
            parsed = datetime.strptime(str(value).strip(), "%Y-%m-%dT%H:%M")
        except ValueError:
            try:
                parsed = datetime.fromisoformat(str(value).strip().replace("Z", "+00:00"))
            except ValueError:
                parsed = None
        if parsed is not None:
            if parsed.tzinfo is not None:
                parsed = parsed.replace(tzinfo=None)
            return parsed
    return datetime.utcnow() + timedelta(days=7)


def _save_image(image):
    if image is None or not getattr(image, "filename", ""):
        return None
    if not _allowed_image(image.filename):
        raise ValueError("Only JPG, JPEG, PNG, GIF, and WebP images are allowed.")
    image.stream.seek(0, os.SEEK_END)
    size = image.stream.tell()
    image.stream.seek(0)
    max_size = current_app.config.get("MAX_CONTENT_LENGTH") or 5 * 1024 * 1024
    if size > max_size:
        raise ValueError("The image must be 5 MB or smaller.")

    upload_folder = current_app.config.get("UPLOAD_FOLDER") or os.path.join(
        current_app.static_folder,
        "uploads",
    )
    os.makedirs(upload_folder, exist_ok=True)
    extension = secure_filename(image.filename).rsplit(".", 1)[-1].lower()
    filename = f"{uuid4().hex}.{extension}"
    image.save(os.path.join(upload_folder, filename))
    return filename


def _delete_image(filename):
    if not filename:
        return
    upload_folder = current_app.config.get("UPLOAD_FOLDER") or os.path.join(
        current_app.static_folder,
        "uploads",
    )
    path = os.path.join(upload_folder, filename)
    if os.path.isfile(path):
        os.remove(path)


@auctions.route("/auctions")
@auctions.route("/auctions/")
def list_auctions():
    query = AuctionItem.query
    category_id = request.args.get("category", type=int)
    search = request.args.get("q", "").strip()
    min_price = (request.args.get("min_price") or request.args.get("price_min") or "").strip()
    max_price = (request.args.get("max_price") or request.args.get("price_max") or "").strip()
    page = request.args.get("page", 1, type=int)
    if page is None or page < 1:
        page = 1

    if category_id:
        query = query.filter(AuctionItem.category_id == category_id)
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            or_(AuctionItem.title.ilike(pattern), AuctionItem.description.ilike(pattern))
        )
    try:
        if min_price:
            parsed_min = Decimal(min_price)
            if parsed_min.is_finite():
                query = query.filter(AuctionItem.current_price >= parsed_min)
            else:
                min_price = ""
    except (InvalidOperation, ValueError):
        min_price = ""
    try:
        if max_price:
            parsed_max = Decimal(max_price)
            if parsed_max.is_finite():
                query = query.filter(AuctionItem.current_price <= parsed_max)
            else:
                max_price = ""
    except (InvalidOperation, ValueError):
        max_price = ""

    pagination = (
        query.order_by(AuctionItem.created_at.desc(), AuctionItem.id.desc())
        .paginate(page=page, per_page=10, error_out=False)
    )
    return render_template(
        "auctions/list.html",
        items=pagination.items,
        pagination=pagination,
        categories=_category_choices(),
        selected_category=category_id,
        search=search,
        min_price=min_price,
        max_price=max_price,
    )


@auctions.route("/auctions/manage")
@login_required
def manage_auctions():
    items = (
        AuctionItem.query.filter_by(seller_id=current_user.id)
        .order_by(AuctionItem.created_at.desc())
        .all()
    )
    return render_template("auctions/manage.html", items=items)


@auctions.route("/auctions/create", methods=["GET", "POST"])
@auctions.route("/auctions/new", methods=["GET", "POST"])
@login_required
def create_auction():
    _ensure_categories()
    form = AuctionForm()
    if not request.form.get("category_id") and request.form.get("category"):
        form.category_id.data = int(request.form["category"])
    form.category_id.choices = _category_choices()

    if form.validate_on_submit():
        try:
            image_file = form.image.data or request.files.get("image_file")
            image_filename = _save_image(image_file)
        except ValueError as error:
            form.image.errors.append(str(error))
            return render_template("auctions/form.html", form=form, auction=None)

        end_time = _parse_end_time(
            request.form.get("end_time") or request.form.get("end_date") or request.form.get("expires_at")
        )
        item = AuctionItem(
            title=form.title.data.strip(),
            description=form.description.data.strip(),
            starting_price=Decimal(str(form.starting_price.data)),
            current_price=Decimal(str(form.starting_price.data)),
            category_id=form.category_id.data,
            seller_id=current_user.id,
            image_filename=image_filename,
            end_time=end_time,
        )
        db.session.add(item)
        db.session.commit()
        flash("Auction created successfully.", "success")
        return redirect(url_for("auctions.detail", item_id=item.id))

    return render_template("auctions/form.html", form=form, auction=None)


@auctions.route("/auctions/<int:item_id>")
@auctions.route("/auction/<int:item_id>")
def detail(item_id):
    item = db.session.get(AuctionItem, item_id)
    if item is None:
        abort(404)
    return render_template("auctions/detail.html", auction=item)


@auctions.route("/auctions/<int:item_id>/edit", methods=["GET", "POST"])
@login_required
def edit_auction(item_id):
    item = db.session.get(AuctionItem, item_id)
    if item is None:
        abort(404)
    if item.seller_id != current_user.id:
        abort(403)

    form = AuctionForm(obj=item)
    if request.method == "POST":
        if not request.form.get("category_id") and request.form.get("category"):
            form.category_id.data = int(request.form["category"])
    form.category_id.choices = _category_choices()
    form.submit.label.text = "Save changes"

    if form.validate_on_submit():
        item.title = form.title.data.strip()
        item.description = form.description.data.strip()
        item.category_id = form.category_id.data
        end_time_value = (
            request.form.get("end_time")
            or request.form.get("end_date")
            or request.form.get("expires_at")
        )
        if end_time_value:
            item.end_time = _parse_end_time(end_time_value)

        new_price = Decimal(str(form.starting_price.data))
        if not item.bids:
            item.starting_price = new_price
            item.current_price = new_price

        try:
            image_file = form.image.data or request.files.get("image_file")
            if getattr(image_file, "filename", ""):
                image_filename = _save_image(image_file)
                _delete_image(item.image_filename)
                item.image_filename = image_filename
        except ValueError as error:
            form.image.errors.append(str(error))
            return render_template("auctions/form.html", form=form, auction=item)

        db.session.commit()
        flash("Auction updated successfully.", "success")
        return redirect(url_for("auctions.detail", item_id=item.id))

    if request.method == "GET":
        form.category_id.data = item.category_id
        form.starting_price.data = item.starting_price
        form.end_time.data = item.end_time.strftime("%Y-%m-%dT%H:%M") if item.end_time else ""
    return render_template("auctions/form.html", form=form, auction=item)


@auctions.route("/auctions/<int:item_id>/delete", methods=["POST"])
@login_required
def delete_auction(item_id):
    item = db.session.get(AuctionItem, item_id)
    if item is None:
        abort(404)
    if item.seller_id != current_user.id:
        abort(403)

    _delete_image(item.image_filename)
    db.session.delete(item)
    db.session.commit()
    flash("Auction deleted successfully.", "success")
    return redirect(url_for("auctions.manage_auctions"))