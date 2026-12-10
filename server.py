import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

BOT_TOKEN = os.environ.get("9029192527:AAF8njtkSB1HJzGCRqVFT9G6dy9yKjP0z-0", "9029192527:AAFtWnUufqMfd5pH5LRo1Y8bF2YjwQ-C5AI")

@app.route("/create-invoice", methods=["POST"])
def create_invoice():
    data = request.json
    stars = data.get("stars", 100)
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/createInvoiceLink"
    payload = {
        "title": f"Топука ({stars}) звёзд",
        "description": "Пополнение баланса Boom UP",
        "payload": "topup_success",
        "provider_token": "",
        "currency": "XTR",
        "prices": [{"label": "Stars", "amount": stars}]
    }
    try:
        res = requests.post(url, json=payload)
        return jsonify(res.json())
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)