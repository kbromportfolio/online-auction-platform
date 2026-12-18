from flask import Flask
from sqlalchemy import event

from app.extensions import csrf, db, login_manager, migrate
from app.forms.logout_form import LogoutForm
from app.models import AuctionItem, Bid, Category, Sale, User, Watchlist
from app.routes.auth import auth
from app.routes.main import main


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

    migrate.init_app(app, db)
    csrf.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access that page."
    login_manager.login_message_category = "warning"
    login_manager.init_app(app)
    app.register_blueprint(main)
    app.register_blueprint(auth)

    @app.context_processor
    def provide_logout_form():
        return {"logout_form": LogoutForm()}

    return app