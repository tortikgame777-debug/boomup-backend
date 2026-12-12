import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

# Токен берется из переменной окружения на Render
BOT_TOKEN = os.environ.get("BOT_TOKEN")

# Эндпоинт для проверки, чтобы cron-job видел зеленую галочку
@app.route('/health')
def health_check():
    return "OK", 200

@app.route("/create-invoice", methods=["POST"])
def create_invoice():
    data = request.json
    stars = data.get("stars", 100)
    
    # ВАЖНО: для Telegram Stars currency должна быть XTR, а provider_token пустой
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/createInvoiceLink"
    payload = {
        "title": f"Топка ({stars}) звёзд",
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

# НОВЫЙ ЭНДПОИНТ: Обработка вебхуков от Telegram (подтверждение оплаты)
@app.route('/telegram-webhook', methods=['POST'])
def telegram_webhook():
    update = request.get_json()
    
    # 1. Если пришел запрос на подтверждение оплаты (из-за его отсутствия и висела загрузка)
    if "pre_checkout_query" in update:
        query_id = update["pre_checkout_query"]["id"]
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/answerPreCheckoutQuery"
        payload = {"pre_checkout_query_id": query_id, "ok": True}
        try:
            requests.post(url, json=payload)
        except Exception as e:
            print(f"Ошибка при подтверждении: {e}")
            
    # 2. Если оплата прошла успешно (тут можно начислять баланс)
    elif "message" in update and "successful_payment" in update["message"]:
        print("Оплата прошла успешно!")
        # Здесь в будущем можно добавить код, который начисляет звезды пользователю в базу

    # Telegram всегда ждет ответ 200 OK
    return jsonify({"ok": True}), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)