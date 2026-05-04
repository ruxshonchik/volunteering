import requests as http_requests
from django.conf import settings


def _send(chat_id: str, text: str) -> bool:
    token = settings.TELEGRAM_BOT_TOKEN
    if not token or not chat_id:
        return False
    try:
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        resp = http_requests.post(url, json={
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "HTML"
        }, timeout=5)
        return resp.status_code == 200
    except Exception:
        return False


def send_reset_code(user, kod: str) -> bool:
    text = (
        f"🔐 <b>VolunteerCare — Parolni tiklash</b>\n\n"
        f"Assalomu alaykum, <b>{user.ism}</b>!\n"
        f"Tasdiqlash kodingiz: <code>{kod}</code>\n\n"
        f"⏰ Kod 10 daqiqa amal qiladi."
    )
    if user.telegram:
        chat_id = user.telegram.lstrip('@')
        return _send(chat_id, text)
    return False


def notify_new_request(sorov) -> bool:
    tuman = sorov.tuman or "Noma'lum"
    text = (
        f"📢 <b>Yangi so'rov!</b>\n\n"
        f"👴 Qariya: {sorov.qariya.ism}\n"
        f"📋 Turi: {sorov.get_turi_display()}\n"
        f"📍 Manzil: {sorov.manzil}\n"
        f"🏘 Tuman: {tuman}\n\n"
        f"📝 {sorov.tavsif[:200]}"
    )
    admin_chat = getattr(settings, 'TELEGRAM_ADMIN_CHAT_ID', None)
    if admin_chat:
        return _send(admin_chat, text)
    return False


def notify_request_accepted(sorov) -> bool:
    if not sorov.qariya.telegram:
        return False
    text = (
        f"✅ <b>So'rovingiz qabul qilindi!</b>\n\n"
        f"👋 Voluntyor: <b>{sorov.voluntyor.ism}</b>\n"
        f"📞 Telefon: {sorov.voluntyor.telefon}\n"
        f"📋 So'rov turi: {sorov.get_turi_display()}\n"
        f"📍 Manzil: {sorov.manzil}"
    )
    chat_id = sorov.qariya.telegram.lstrip('@')
    return _send(chat_id, text)
