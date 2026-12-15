import hmac, os, secrets, time
from pathlib import Path
from flask import Flask, abort, redirect, request, send_from_directory, session

ROOT = Path(__file__).resolve().parent
USER, PASSWORD = "Daniel", "pqv80dbnlmkiedbc23@l."
TOP = {"ethiopia", "html", "index.html"}                     # only these are served after login
EXT = {".html", ".css", ".js", ".jpg", ".jpeg", ".png", ".svg", ".webp", ".ico"}

app = Flask(__name__, static_folder=None)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")


@app.before_request
def guard():
    if request.path in ("/login", "/logout") or request.path.startswith("/ethiopia/assets/"):
        return None
    if not session.get("user"):
        return redirect("/login")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = request.form.get("username", "")
        p = request.form.get("password", "")
        ok = hmac.compare_digest(u.encode(), USER.encode()) & hmac.compare_digest(p.encode(), PASSWORD.encode())
        if ok:
            session.clear()
            session["user"] = USER
            return redirect("/")
        time.sleep(1)
        return redirect("/login?error=1")
    if session.get("user"):
        return redirect("/")
    return send_from_directory(ROOT, "login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def site(path):
    target = (ROOT / path).resolve()
    try:
        target.relative_to(ROOT)
    except ValueError:
        abort(404)
    if target.is_dir():
        if not request.path.endswith("/"):
            return redirect(request.path + "/")
        target = target / "index.html"
    rel = target.relative_to(ROOT)
    if (not target.is_file() or rel.parts[0] not in TOP or target.suffix.lower() not in EXT
            or any(x.startswith(".") for x in rel.parts)):
        abort(404)
    return send_from_directory(ROOT, rel.as_posix())


if __name__ == "__main__":
    app.run(host=os.environ.get("HOST", "127.0.0.1"), port=8080)
