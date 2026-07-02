"""
Click.uz toʻlov integratsiyasi.

Ishlashi uchun kerak boʻladigan narsalar (Click Merchant Cabinet'dan olinadi):
    CLICK_MERCHANT_ID
    CLICK_SERVICE_ID
    CLICK_SECRET_KEY

Ro'yxatdan o'tish: https://merchant.click.uz
Hujjat: https://docs.click.uz

Bu yerda soddalashtirilgan "toʻlov havolasi" generatsiya qilinadi.
Prod muhitda PREPARE/COMPLETE webhook'larini (app.py dagi
/payments/click/callback) Click hujjatiga muvofiq toʻliq amalga oshirish kerak
(imzo tekshirish, statusni yangilash va h.k.).
"""

import os
from urllib.parse import urlencode

CLICK_MERCHANT_ID = os.environ.get("CLICK_MERCHANT_ID", "")
CLICK_SERVICE_ID = os.environ.get("CLICK_SERVICE_ID", "")
RETURN_URL = os.environ.get("APP_BASE_URL", "http://localhost:5000")


def init_click_payment(order_id: str, amount: int) -> str:
    """Click toʻlov sahifasiga yoʻnaltiruvchi havola qaytaradi."""
    if not CLICK_MERCHANT_ID or not CLICK_SERVICE_ID:
        # Sozlanmagan bo'lsa - test rejimi uchun placeholder
        return None

    params = {
        "service_id": CLICK_SERVICE_ID,
        "merchant_id": CLICK_MERCHANT_ID,
        "amount": amount,
        "transaction_param": order_id,
        "return_url": f"{RETURN_URL}/",
    }
    return "https://my.click.uz/services/pay?" + urlencode(params)
