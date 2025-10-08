from flask import Flask, Blueprint, request, render_template, make_response, url_for
import os
from markupsafe import escape
# We could also have used the html library, and use html.escape,
# but markupsafe prevents double escaping and is therefore the better choice

ipp = Flask(__name__)
ipp.config["APPLICATION_ROOT"] = "/prefixed"
url_prefix = os.environ.get("APP_PREFIX", "")
app = Blueprint(
    "prefixed",
    __name__,
    url_prefix=url_prefix,
    static_folder="static",
    static_url_path="/static",
)

# In-memory storage for persistent XSS demo
messages = []


@app.route("/")
def index():
    return render_template("base.html", title="XSS Demo", content="Home")


@app.route("/reflected")
def reflected():
    """Return the search parameter in the response."""
    user_input = request.args.get("search", "")
    return render_template("reflected.html", raw=user_input, title="Unsafe reflected")


@app.route("/reflected/safe")
def reflected_safe():
    user_input = request.args.get("search", "")
    return render_template(
        "reflected.html", output=escape(user_input), title="Safe reflected"
    )


@app.route("/persistent", methods=["GET", "POST"])
def persistent():
    """Store a message."""
    if request.method == "POST":
        message = request.form.get("message", "")
        messages.append(message)
    return render_template(
        "persistent.html", messages=messages, title="Unsafe persistent"
    )


@app.route("/persistent/safe", methods=["GET", "POST"])
def persistent_safe():
    if request.method == "POST":
        # Allow all characters: Store the message escaped for HTML and XML usage
        message = escape(request.form.get("message", ""))
        messages.append(message)
    return render_template("persistent_safe.html", messages=messages)


@app.route("/flush")
def flush():
    """Flush messages."""
    messages.clear()
    return "Yup, flushed", 302, {"Location": url_for("prefixed.index")}


@app.route("/dom")
def dom():
    #    user_input = request.args.get('data', '')
    return render_template("dom.html", title="Document Object Model XSS")


@app.route("/dom/safe/1")
def dom_safe_variable():
    response = make_response(render_template("dom_1.html"))
    return response


@app.route("/dom/safe/2")
def dom_safe_text():
    response = make_response(render_template("dom_2.html"))
    return response


@app.route("/dom/safe/3")
def dom_safe_csp():
    user_input = request.args.get("data", "")
    response = make_response(render_template("dom.html", data=escape(user_input)))
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; script-src 'sha256-Kr8fTEbm7Cg/ryTqtU8Lh/7aDeG21m9OPEHwoGypUzU=' 'unsafe-hashes'"
    )
    return response


@app.route("/dom/safe/4")
def dom_safe_incorrect_hash():
    user_input = request.args.get("data", "")
    response = make_response(render_template("dom_4.html", data=escape(user_input)))
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; script-src 'sha256-Y9HwjtfRVM9Th8EZZDNOzEMVufuExR3RIhXv65q0l/0=' 'unsafe-hashes'"
    )
    return response


@app.route("/csp", methods=["GET", "POST"])
def csp():
    """Test Content Security Policy headers."""
    default_csp = "default-src 'self'; script-src 'self'"

    # Get CSP from form submission
    if request.method == "POST":
        user_csp = request.form.get("csp_value", default_csp)
    else:
        user_csp = default_csp

    # Create response and set CSP header
    response = make_response(
        render_template(
            "csp.html", output=user_csp, title="Content Security Policy Tester"
        )
    )
    response.headers["Content-Security-Policy"] = user_csp
    return response


@app.after_request
def add_header(response):
    """Make sure to not cache anything."""
    if "Cache-Control" not in response.headers:
        response.headers["Cache-Control"] = (
            "no-store, no-cache, max-age=0, must-revalidate, proxy-revalidate"
        )
    return response


if __name__ == "__main__":
    ipp.register_blueprint(app)
    ipp.run(host="0.0.0.0", port=5000)
