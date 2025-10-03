
import os
from flask import Flask, render_template, jsonify
from external_db import db_bp
from external_db.db_client import bootstrap_schema
from imgbb_uploader import imgbb_bp

app = Flask(__name__)
app.register_blueprint(imgbb_bp, url_prefix="")
app.register_blueprint(db_bp, url_prefix="")

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/health")
def health():
    return jsonify({"ok": True})

@app.before_first_request
def _boot():
    try:
        bootstrap_schema()
    except Exception as e:
        app.logger.warning(f"bootstrap skip: {e}")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT","8080")), debug=False)
