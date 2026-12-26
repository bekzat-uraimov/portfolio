import hashlib
import mimetypes
from functools import cache
from pathlib import Path

from flask import Flask, render_template, request, send_from_directory

import content

# some runtimes ship a mimetypes db without webp, which serves the hero
# screenshot as application/octet-stream
mimetypes.add_type("image/webp", ".webp")

app = Flask(__name__)

# the page is fully self-contained, so the only thing that changes is the assets
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 60 * 60 * 24


# mtime is only here as part of the cache key, so a file edited in dev gets a new hash
@cache
def file_hash(path: Path, mtime: int) -> str:
    return hashlib.sha1(path.read_bytes()).hexdigest()[:8]


@app.template_global()
def asset(url: str) -> str:
    # browsers keep static files for a day, so a changed file needs a new url
    path = Path(app.static_folder) / url.removeprefix("/static/")
    return f"{url}?v={file_hash(path, path.stat().st_mtime_ns)}"


@app.route("/")
def home():
    return render_template(
        "index.html",
        profile=content.PROFILE,
        hero_chips=content.HERO_CHIPS,
        tabs=content.PROJECT_TABS,
        projects=content.PROJECTS,
        small_projects=content.SMALL_PROJECTS,
        awards=content.AWARDS,
        timeline=content.TIMELINE,
        skills=content.SKILLS,
        contact_blurb=content.CONTACT_BLURB,
    )


@app.route("/robots.txt")
@app.route("/sitemap.xml")
def crawler_files():
    # crawlers expect these at the root, not under /static
    return send_from_directory(app.static_folder, request.path.lstrip("/"))


@app.errorhandler(404)
def not_found(_):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True, port=5050)
