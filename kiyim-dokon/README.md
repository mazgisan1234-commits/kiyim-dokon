# KIYIM.UZ — Onlayn kiyim doʻkoni

Flask asosida qurilgan onlayn kiyim doʻkoni: mahsulot katalogi, savat,
buyurtma rasmiylashtirish, oddiy admin panel va Click/Payme toʻlov
integratsiyasi uchun tayyor skelet.

## Lokal ishga tushirish

```bash
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
copy .env.example .env         # keyin .env faylini toʻldiring
python app.py
```

Brauzerda: http://localhost:5000

Admin panel: http://localhost:5000/admin (parol — `.env` dagi `ADMIN_PASSWORD`)

## Railway'ga joylashtirish

1. Bu papkani GitHub repo qilib yuklang (masalan `kiyim-dokon`).
2. Railway'da **New Project → Deploy from GitHub repo**.
3. Railway loyihasida **Variables** boʻlimiga `.env.example` dagi
   oʻzgaruvchilarni kiriting (`SECRET_KEY`, `ADMIN_PASSWORD`,
   `APP_BASE_URL` — bu Railway bergan domen boʻladi).
4. Deploy tugagach, `https://...up.railway.app` manzili ishlaydi.

## Click va Payme haqiqiy toʻlovni ulash

Hozircha `payments/click.py` va `payments/payme.py` — bu ikkala tizim
uchun **skelet**. Haqiqiy toʻlovni ishga tushirish uchun:

1. **Click**: https://merchant.click.uz da roʻyxatdan oʻting, do'kon
   qoʻshing, `CLICK_MERCHANT_ID` va `CLICK_SERVICE_ID`ni oling.
   Rasmiy hujjat: https://docs.click.uz
2. **Payme**: https://business.payme.uz da roʻyxatdan oʻting,
   `PAYME_MERCHANT_ID`ni oling.
   Rasmiy hujjat: https://developer.help.paycom.uz
3. Ikkala tizim ham sizning saytingizga **webhook** (PREPARE/COMPLETE
   — Click; CheckPerformTransaction/CreateTransaction/... — Payme)
   yuboradi. Bu soʻrovlar `app.py` dagi
   `/payments/click/callback` va `/payments/payme/callback`
   marshrutlariga tushadi — hozircha ular soddalashtirilgan javob
   qaytaradi. Ishga tushirishdan oldin bu qismni rasmiy hujjat
   boʻyicha toʻldirish (imzo/hash tekshirish, buyurtma statusini
   yangilash) **shart**.

Bu qadam texnik jihatdan eng nozik joy — tayyor boʻlganingda ayting,
callback logikasini birgalikda toʻldiramiz.

## Loyiha tuzilishi

```
kiyim-dokon/
├── app.py                 # Flask marshrutlari
├── payments/
│   ├── click.py            # Click integratsiyasi
│   └── payme.py            # Payme integratsiyasi
├── templates/               # HTML sahifalar
├── static/css/style.css     # Dizayn
├── store.db                 # SQLite baza (avtomatik yaratiladi)
├── requirements.txt
└── Procfile                 # Railway uchun ishga tushirish buyrugʻi
```
