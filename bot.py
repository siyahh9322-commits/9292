import os
import threading
from flask import Flask
import telebot

TOKEN = os.environ.get(
    "BOT_TOKEN", "9149163048:AAGxvcxGoXypl47NSQ7_FGv4wqQZ-Ja6fSc"
)
bot = telebot.TeleBot(TOKEN)

# Render'ın port taramasını geçmek için sahte web sunucusu
app = Flask(__name__)


@app.route("/")
def ana_sayfa():
  return "Bot aktif ve çalışıyor!"


def web_sunucusunu_baslat():
  port = int(os.environ.get("PORT", 10000))
  app.run(host="0.0.0.0", port=port)


# 1. Gruba yeni üye katıldığında "Hoş geldin" deme
@bot.message_handler(content_types=["new_chat_members"])
def hos_geldin(message):
  for yeni_uye in message.new_chat_members:
    if yeni_uye.id != bot.get_me().id:
      isim = yeni_uye.first_name
      bot.reply_to(message, f"Hoş geldin {isim}! Kurallara uymayı unutma. 👋")


# 2. /ban komutu ile gruptan atma
@bot.message_handler(commands=["ban"])
def uye_banla(message):
  if message.chat.type not in ["group", "supergroup"]:
    bot.reply_to(message, "Bu komut sadece gruplarda kullanılabilir.")
    return

  komut_yazan = bot.get_chat_member(message.chat.id, message.from_user.id)
  if komut_yazan.status not in ["administrator", "creator"]:
    bot.reply_to(message, "Bu komutu sadece grup yöneticileri kullanabilir!")
    return

  hedef_id = None
  hedef_isim = "Kullanıcı"

  if message.reply_to_message:
    hedef_id = message.reply_to_message.from_user.id
    hedef_isim = message.reply_to_message.from_user.first_name
  else:
    parcalar = message.text.split()
    if len(parcalar) < 2:
      bot.reply_to(
          message,
          "Kullanım: Atılacak kişinin mesajını yanıtlayıp `/ban` yazın veya"
          " `/ban 123456789` (ID) girin.",
          parse_mode="Markdown",
      )
      return

    hedef_arguman = parcalar[1]
    if hedef_arguman.isdigit():
      hedef_id = int(hedef_arguman)
    else:
      bot.reply_to(
          message,
          "Kullanıcıyı banlamak için **kişinin bir mesajını yanıtlayarak"
          " `/ban` yazmalısınız.**",
          parse_mode="Markdown",
      )
      return

  try:
    bot.ban_chat_member(message.chat.id, hedef_id)
    bot.reply_to(message, f"🚫 {hedef_isim} gruptan yasaklandı.")
  except Exception:
    bot.reply_to(
        message,
        "Kullanıcı atılamadı. Botun grupta **Yönetici (Admin)** olduğundan ve"
        " **Üye Yasaklama** yetkisi bulunduğundan emin olun.",
    )


if __name__ == "__main__":
  threading.Thread(target=web_sunucusunu_baslat, daemon=True).start()
  print("Bot ve web sunucusu başlatıldı...")
  bot.infinity_polling()
