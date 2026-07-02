"""
Payme (Paycom) toʻlov integratsiyasi.

Kerakli maʼlumotlar (Payme Business Cabinet'dan):
    PAYME_MERCHANT_ID
    PAYME_KEY (test yoki prod)

Ro'yxatdan o'tish: https://business.payme.uz
Hujjat: https://developer.help.paycom.uz

Bu yerda soddalashtirilgan "toʻlov havolasi" generatsiya qilinadi.
Prod muhitda /payments/payme/callback JSON-RPC metodlarini
(CheckPerformTransaction, CreateTransaction, PerformTransaction,
CancelTransaction, CheckTransaction) Payme hujjatiga muvofiq toʻliq
amalga oshirish kerak.
"""

import os
import base64

PAYME_MERCHANT_ID = os.environ.get("PAYME_MERCHANT_ID", "")


def init_payme_payment(order_id: str, amount: int) -> str:
    """Payme toʻlov sahifasiga yoʻnaltiruvchi havola qaytaradi."""
    if not PAYME_MERCHANT_ID:
        return None

    # Payme checkout havolasi base64 qilingan parametrlardan tuziladi
    amount_tiyin = amount * 100  # Payme summani tiyinda kutadi
    raw = f"m={PAYME_MERCHANT_ID};ac.order_id={order_id};a={amount_tiyin}"
    encoded = base64.b64encode(raw.encode()).decode()
    return f"https://checkout.paycom.uz/{encoded}"
