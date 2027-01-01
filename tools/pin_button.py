"""Отправляет в группу сообщение бота с кнопкой «Афиша» и закрепляет его. Запускается вручную."""
import json, os, sys, urllib.error, urllib.request

TOKEN = os.environ.get("BOT_TOKEN", "").strip()
GROUP = "Выходи"                       # слово из названия группы
APP = "https://t.me/vyhodi_danang_bot/afisha"
TEXT = "<b>Афиша Дананга</b>\nСобытия, места и аренда. Нажмите кнопку 👇"


def call(method, **data):
    req = urllib.request.Request(f"https://api.telegram.org/bot{TOKEN}/{method}",
                                 json.dumps(data).encode(), {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        return json.load(e)
    except urllib.error.URLError:
        sys.exit("Нет связи с Telegram. Запустите ещё раз.")


def stop(text):
    print("::error::" + text)
    sys.exit(1)


if not TOKEN:
    stop("Не найден секрет BOT_TOKEN. Добавьте его в Settings, Secrets and variables, Actions.")
if not call("getMe").get("ok"):
    stop("Telegram не принял ключ бота. Проверьте, что BOT_TOKEN скопирован целиком.")

updates = call("getUpdates", timeout=5, allowed_updates=["my_chat_member", "message"])
if not updates.get("ok"):
    stop("Не удалось получить события бота: " + updates.get("description", ""))
chat = None
for u in updates["result"]:
    m = u.get("my_chat_member")
    if m and GROUP in (m["chat"].get("title") or "") and m["new_chat_member"]["status"] == "administrator":
        chat = m["chat"]["id"]
if chat is None:
    stop("Бот не видит группу. Сделайте его администратором заново и запустите ещё раз в течение суток.")

message = dict(text=TEXT, parse_mode="HTML", link_preview_options={"is_disabled": True},
               reply_markup={"inline_keyboard": [[{"text": "Афиша", "url": APP}]]})
sent = call("sendMessage", chat_id=chat, **message)
if not sent.get("ok") and sent.get("parameters", {}).get("migrate_to_chat_id"):
    chat = sent["parameters"]["migrate_to_chat_id"]
    sent = call("sendMessage", chat_id=chat, **message)
if not sent.get("ok"):
    stop("Сообщение не отправлено: " + sent.get("description", ""))
pin = call("pinChatMessage", chat_id=chat, message_id=sent["result"]["message_id"], disable_notification=True)
if not pin.get("ok"):
    stop("Сообщение отправлено, но не закреплено: " + pin.get("description", ""))
print("Готово: кнопка «Афиша» закреплена в группе.")
