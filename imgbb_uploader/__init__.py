
import os, base64, requests
from flask import Blueprint, request, jsonify

IMGBB_ENDPOINT = "https://api.imgbb.com/1/upload"
imgbb_bp = Blueprint("imgbb_uploader", __name__)

ALLOWED = {"jpg","jpeg","png","webp","gif"}
MAX_MB = float(os.getenv("IMGBB_MAX_MB","10"))
MAX_BYTES = int(MAX_MB*1024*1024)

@imgbb_bp.route("/upload", methods=["POST"])
def upload():
    api_key = os.getenv("IMGBB_API_KEY")
    if not api_key:
        return jsonify({"ok": False, "error": "IMGBB_API_KEY missing"}), 500
    if "file" not in request.files:
        return jsonify({"ok": False, "error": "no file"}), 400
    f = request.files["file"]
    if f.filename == "":
        return jsonify({"ok": False, "error": "empty filename"}), 400
    ext = f.filename.rsplit(".",1)[-1].lower() if "." in f.filename else ""
    if ext not in ALLOWED:
        return jsonify({"ok": False, "error": "type not allowed"}), 400
    data = f.read()
    if len(data) > MAX_BYTES:
        return jsonify({"ok": False, "error": f"file too large > {MAX_MB}MB"}), 400

    payload = {"key": api_key, "name": f.filename.rsplit(".",1)[0], "image": base64.b64encode(data)}
    try:
        r = requests.post(IMGBB_ENDPOINT, data=payload, timeout=20)
        r.raise_for_status()
        j = r.json()
        if not j.get("success"):
            return jsonify({"ok": False, "error": j}), 502
        return jsonify({"ok": True, "url": j["data"]["url"], "display_url": j["data"]["display_url"]})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 502
