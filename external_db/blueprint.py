
from flask import Blueprint, request, jsonify
from .db_client import bootstrap_schema, add_product, list_products, get_product, delete_product

db_bp = Blueprint("external_db_bp", __name__)

@db_bp.route("/db/bootstrap", methods=["POST"])
def bootstrap():
    bootstrap_schema()
    return jsonify({"ok": True})

@db_bp.route("/api/products", methods=["GET"])
def products_list():
    limit = int(request.args.get("limit", 100))
    items = list_products(limit=limit)
    return jsonify({"ok": True, "items": items})

@db_bp.route("/api/products", methods=["POST"])
def products_add():
    data = request.get_json(silent=True) or {}
    name = data.get("name")
    price = float(data.get("price", 0))
    image_url = data.get("image_url")
    if not name:
        return jsonify({"ok": False, "error": "name required"}), 400
    pid = add_product(name=name, price=price, image_url=image_url)
    return jsonify({"ok": True, "id": pid})
