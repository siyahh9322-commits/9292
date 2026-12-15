import os
import threading
from flask import Flask
import telebot

TOKEN = "9149163048:AAHE0yoiWl3YsJMJhZGJ5ai39qj_JaLL3Bs"
bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)


@app.route("/")
def ana_sayfa():
  return "Bot aktif!"


# 1. Hoş geldin mesajı
@bot.message_handler(content_types=["new_chat_members"])
def hos_geldin(message):
  for yeni_uye in message.new_chat_members:
    if yeni_uye.id != bot.get_me().id:
      bot.reply_to(
          message,
          f"Hoş geldin {yeni_uye.first_name}! Kurallara uymayı unutma. 👋",
      )


# 2. /ban komutu
@bot.message_handler(commands=["ban"])
def uye_banla(message):
  if message.chat.type not in ["group", "supergroup"]:
    return

  komut_yazan = bot.get_chat_member(message.chat.id, message.from_user.id)
  if komut_yazan.status not in ["administrator", "creator"]:
    bot.reply_to(message, "Bu komutu sadece yöneticiler kullanabilir!")
    return

  hedef_id = None
  hedef_isim = "Kullanıcı"

  if message.reply_to_message:
    hedef_id = message.reply_to_message.from_user.id
    hedef_isim = message.reply_to_message.from_user.first_name
  else:
    parcalar = message.text.split()
    if len(parcalar) >= 2 and parcalar[1].isdigit():
      hedef_id = int(parcalar[1])
    else:
      bot.reply_to(
          message,
          "Banlamak için **kişinin mesajını yanıtlayıp `/ban` yazın.**",
          parse_mode="Markdown",
      )
      return

  try:
    bot.ban_chat_member(message.chat.id, hedef_id)
    bot.reply_to(message, f"🚫 {hedef_isim} gruptan yasaklandı.")
  except Exception:
    bot.reply_to(
        message, "Yetki hatası: Botun grupta Yönetici olduğundan emin olun."
    )


def botu_calistir():
  bot.infinity_polling(none_stop=True)


if __name__ == "__main__":
  # Önce botu arka planda başlat
  threading.Thread(target=botu_calistir, daemon=True).start()
  # Ana işlem olarak web sunucusunu hemen porta bağla
  port = int(os.environ.get("PORT", 10000))
  app.run(host="0.0.0.0", port=port)

# 3. /sil komutu ile mesaj silme
@bot.message_handler(commands=["sil"])
def mesaj_sil(message):
  if message.chat.type not in ["group", "supergroup"]:
    return

  # Komutu yazan kişi yönetici mi kontrol et
  komut_yazan = bot.get_chat_member(message.chat.id, message.from_user.id)
  if komut_yazan.status not in ["administrator", "creator"]:
    bot.reply_to(message, "Bu komutu sadece yöneticiler kullanabilir!")
    return

  # Yanıtlanan bir mesaj var mı kontrol et
  if not message.reply_to_message:
    bot.reply_to(
        message, "Silmek istediğiniz mesajı yanıtlayıp `/sil` yazın.", parse_mode="Markdown"
    )
    return

  try:
    # Önce yanıtlanan mesajı sil
    bot.delete_message(message.chat.id, message.reply_to_message.message_id)
    # Ardından yöneticinin yazdığı "/sil" komutunu da sil (sohbet temiz kalsın)
    bot.delete_message(message.chat.id, message.message_id)
  except Exception:
    bot.reply_to(
        message,
        "Mesaj silinemedi. Botun grupta **Mesajları Sil (Delete Messages)** yetkisi olduğundan emin olun.",
        parse_mode="Markdown",
    )
