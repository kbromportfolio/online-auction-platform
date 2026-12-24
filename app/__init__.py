from flask import Flask, render_template
from sqlalchemy import event
from sqlalchemy import inspect, text

from app.extensions import csrf, db, login_manager, migrate
from app.forms.logout_form import LogoutForm
from app.models import AuctionItem, Bid, Category, Sale, User, Watchlist
from app.routes.auth import auth
from app.routes.auctions import auctions
from app.routes.main import main
from app.routes.bids import bids, close_expired_auctions
from app.routes.watchlist import watchlist


@login_manager.user_loader
def load_user(user_id):
    if not user_id.isdecimal():
        return None
    return db.session.get(User, int(user_id))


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
    app = Flask(__name__, template_folder="../templates")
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
            if inspect(db.engine).has_table("auction_items"):
                columns = {column["name"] for column in inspect(db.engine).get_columns("auction_items")}
                if "image_filename" not in columns:
                    db.session.execute(text(
                        "ALTER TABLE auction_items ADD COLUMN image_filename VARCHAR(255)"
                    ))
                    db.session.commit()
                columns = {column["name"] for column in inspect(db.engine).get_columns("auction_items")}
                if "end_time" not in columns:
                    db.session.execute(text(
                        "ALTER TABLE auction_items ADD COLUMN end_time DATETIME"
                    ))
                    db.session.execute(text(
                        "UPDATE auction_items SET end_time = datetime(created_at, '+7 days') "
                        "WHERE end_time IS NULL"
                    ))
                    db.session.commit()

    migrate.init_app(app, db)
    csrf.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access that page."
    login_manager.login_message_category = "warning"
    login_manager.init_app(app)
    app.register_blueprint(main)
    app.register_blueprint(auth)
    app.register_blueprint(auctions)
    app.register_blueprint(bids)
    app.register_blueprint(watchlist)

    @app.before_request
    def close_expired_auctions_before_request():
        close_expired_auctions()

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def internal_server_error(_error):
        db.session.rollback()
        return render_template("500.html"), 500

    @app.after_request
    def add_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault(
            "Referrer-Policy",
            "strict-origin-when-cross-origin",
        )
        response.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' data:; "
            "style-src 'self'; script-src 'self'; frame-ancestors 'none'",
        )
        return response

    @app.context_processor
    def provide_logout_form():
        return {"logout_form": LogoutForm()}

    return app