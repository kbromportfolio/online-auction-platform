from flask import Flask
from sqlalchemy import event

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
    with app.app_context():
        engine = db.engine
        if engine.dialect.name == "sqlite":
            @event.listens_for(engine, "connect")
            def enable_sqlite_foreign_keys(dbapi_connection, _):
                cursor = dbapi_connection.cursor()
                cursor.execute("PRAGMA foreign_keys=ON")
                cursor.close()

    migrate.init_app(app, db)
    app.register_blueprint(main)

    return app