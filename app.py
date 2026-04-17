from functools import wraps
from hmac import compare_digest
from http import HTTPStatus

from flask import Flask, abort, current_app, jsonify, redirect, render_template, request, session, url_for

from config import Config


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config())

    if test_config:
        app.config.update(test_config)

    configure_logging(app)
    register_routes(app)
    register_error_handlers(app)

    return app


def configure_logging(app):
    level_name = str(app.config.get("LOG_LEVEL", "INFO")).upper()
    app.logger.setLevel(level_name)


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if not session.get("authenticated"):
            return redirect(url_for("login"))

        return view(*args, **kwargs)

    return wrapped_view


def get_product_or_404(product_id):
    if product_id not in current_app.config["PRODUCT_IDS"]:
        abort(HTTPStatus.NOT_FOUND, description="Product not found.")

    return product_id


def render_order_form(product_id, error=None, status=HTTPStatus.OK):
    return (
        render_template("place_order.html", product_id=product_id, error=error),
        status,
    )


def register_routes(app):
    @app.route("/", methods=["GET", "POST"])
    def login():
        error = None

        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")

            if compare_digest(username, app.config["APP_USERNAME"]) and compare_digest(
                password, app.config["APP_PASSWORD"]
            ):
                session["authenticated"] = True
                app.logger.info("User authenticated successfully")
                return redirect(url_for("welcome"))

            error = "Invalid credentials. Please try again."
            app.logger.warning("Invalid login attempt for username '%s'", username)

        return render_template("login.html", error=error)

    @app.route("/logout", methods=["POST"])
    @login_required
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.route("/welcomepage")
    @login_required
    def welcome():
        return render_template("product.html")

    @app.route("/place_order")
    @login_required
    def place_order():
        product_id = get_product_or_404(request.args.get("product"))
        return render_order_form(product_id)

    @app.route("/submit_order", methods=["POST"])
    @login_required
    def submit_order():
        product_id = get_product_or_404(request.form.get("product_id"))
        name = request.form.get("name", "").strip()
        address = request.form.get("address", "").strip()
        quantity_raw = request.form.get("quantity", "").strip()

        if not name or not address:
            return render_order_form(
                product_id,
                error="Name and shipping address are required.",
                status=HTTPStatus.BAD_REQUEST,
            )

        try:
            quantity = int(quantity_raw)
        except ValueError:
            return render_order_form(
                product_id,
                error="Quantity must be a valid whole number.",
                status=HTTPStatus.BAD_REQUEST,
            )

        if quantity < 1:
            return render_order_form(
                product_id,
                error="Quantity must be at least 1.",
                status=HTTPStatus.BAD_REQUEST,
            )

        app.logger.info(
            "Order submitted for product_id=%s quantity=%s by name=%s",
            product_id,
            quantity,
            name,
        )

        return render_template(
            "order_confirmation.html",
            name=name,
            product_id=product_id,
            quantity=quantity,
            address=address,
        )

    @app.route("/external_service")
    @login_required
    def external_service():
        base_url = app.config["EXTERNAL_SERVICE_BASE_URL"].rstrip("/")
        return render_template(
            "external_service.html",
            external_service_base_url=base_url,
            external_service_getdata_url=f"{base_url}/getdata",
        )

    @app.route("/healthz")
    def healthz():
        return jsonify({"status": "ok"}), HTTPStatus.OK


def register_error_handlers(app):
    @app.errorhandler(HTTPStatus.BAD_REQUEST)
    def bad_request(error):
        message = getattr(error, "description", "The request is invalid.")
        return (
            render_template("error.html", title="Bad Request", message=message),
            HTTPStatus.BAD_REQUEST,
        )

    @app.errorhandler(HTTPStatus.NOT_FOUND)
    def not_found(error):
        message = getattr(error, "description", "The requested page was not found.")
        return (
            render_template("error.html", title="Not Found", message=message),
            HTTPStatus.NOT_FOUND,
        )

    @app.errorhandler(HTTPStatus.INTERNAL_SERVER_ERROR)
    def internal_server_error(error):
        app.logger.exception("Unhandled application error: %s", error)
        return (
            render_template(
                "error.html",
                title="Server Error",
                message="An unexpected error occurred. Please try again later.",
            ),
            HTTPStatus.INTERNAL_SERVER_ERROR,
        )


app = create_app()


if __name__ == "__main__":
    app.run(
        debug=app.config["DEBUG"],
        host="0.0.0.0",
        port=app.config["PORT"],
    )
