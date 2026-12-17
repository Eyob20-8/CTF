import hashlib, hmac, os, secrets, time
from datetime import timedelta
from pathlib import Path
from flask import Flask, Response, abort, redirect, request, send_from_directory, session

ROOT = Path(__file__).resolve().parent
ON_VERCEL = bool(os.environ.get("VERCEL"))
USER = os.environ.get("APP_USER", "Daniel")
PASSWORD = os.environ.get("APP_PASSWORD") or (None if ON_VERCEL else "pqv80dbnlmkiedbc23@l.")
SECRET = os.environ.get("SECRET_KEY") or (None if ON_VERCEL else secrets.token_hex(32))
if not PASSWORD or not SECRET:
    raise RuntimeError("Set APP_PASSWORD and SECRET_KEY in the Vercel project settings")

IDLE = timedelta(minutes=30)      # logged out after 30 minutes without activity
MAX_AGE = 4 * 3600                # and never later than 4 hours after signing in
TOP = {"ethiopia", "html", "index.html"}
EXT = {".html", ".css", ".js", ".jpg", ".jpeg", ".png", ".svg", ".webp", ".ico"}
LOGOUT_BTN = ('<a href="/logout" style="position:fixed;top:12px;right:16px;z-index:9999;padding:6px 12px;'
              'border:1px solid #888;border-radius:8px;background:#0b1420;color:#f6b73c;'
              'font:13px ui-monospace,monospace;text-decoration:none">Log out</a>')

app = Flask(__name__, static_folder=None)
app.secret_key = SECRET
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
                  SESSION_COOKIE_SECURE=ON_VERCEL, PERMANENT_SESSION_LIFETIME=IDLE)


def ua_hash():
    return hashlib.sha256(request.headers.get("User-Agent", "").encode()).hexdigest()[:16]


def logged_in():
    t = session.get("t")
    if session.get("user") != USER or not isinstance(t, int):
        return False
    if time.time() - t > MAX_AGE or session.get("ua") != ua_hash():
        session.clear()
        return False
    return True


@app.before_request
def guard():
    if request.path in ("/login", "/logout") or request.path.startswith("/ethiopia/assets/"):
        return None
    if not logged_in():
        return redirect("/login")


@app.after_request
def headers(resp):
    resp.headers["Cache-Control"] = "no-store"
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Referrer-Policy"] = "no-referrer"
    return resp


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = request.form.get("username", "")
        p = request.form.get("password", "")
        ok = hmac.compare_digest(u.encode(), USER.encode()) & hmac.compare_digest(p.encode(), PASSWORD.encode())
        if ok:
            session.clear()
            session.permanent = True
            session.update(user=USER, t=int(time.time()), ua=ua_hash())
            return redirect("/")
        time.sleep(1)
        return redirect("/login?error=1")
    if logged_in():
        return redirect("/")
    return send_from_directory(ROOT, "login.html")


@app.route("/logout", methods=["GET", "POST"])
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
    if target.suffix.lower() == ".html":
        html = target.read_text(encoding="utf-8")
        if logged_in() and 'href="/logout"' not in html:
            html = html.replace("</body>", LOGOUT_BTN + "</body>", 1)
        return Response(html, mimetype="text/html")
    return send_from_directory(ROOT, rel.as_posix())


if __name__ == "__main__":
    app.run(host=os.environ.get("HOST", "127.0.0.1"), port=8080)
