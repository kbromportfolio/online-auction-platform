from flask import Flask

from app.extensions import db, migrate
from app.models import AuctionItem, Bid, Category, Sale, User, Watchlist
from app.routes.main import main

__all__ = [
    "AuctionItem",
    "Bid",
    "Category",
    "Sale",
    "User",
    "Watchlist",
    "create_app",
]


def create_app(config_object="config.config.Config"):
    app = Flask(__name__)
    app.config.from_object(config_object)

    db.init_app(app)
    migrate.init_app(app, db)
    app.register_blueprint(main)

    return app