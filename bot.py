import os
import telebot

# Token'ı Render Environment Variables kısmından veya doğrudan buradan alabilirsiniz
TOKEN = os.environ.get("BOT_TOKEN", "9149163048:AAGxvcxGoXypl47NSQ7_FGv4wqQZ-Ja6fSc")
bot = telebot.TeleBot(TOKEN)


# 1. Gruba yeni üye katıldığında "Hoş geldin" deme
@bot.message_handler(content_types=["new_chat_members"])
def hos_geldin(message):
  for yeni_uye in message.new_chat_members:
    # Eğer katılan kişi botun kendisi değilse mesaj at
    if yeni_uye.id != bot.get_me().id:
      isim = yeni_uye.first_name
      bot.reply_to(message, f"Hoş geldin {isim}! Kurallara uymayı unutma. 👋")


# 2. /ban komutu ile gruptan atma
@bot.message_handler(commands=["ban"])
def uye_banla(message):
  # Sadece gruplarda çalışsın
  if message.chat.type not in ["group", "supergroup"]:
    bot.reply_to(message, "Bu komut sadece gruplarda kullanılabilir.")
    return

  # Komutu yazan kişi yönetici mi kontrol et
  komut_yazan = bot.get_chat_member(message.chat.id, message.from_user.id)
  if komut_yazan.status not in ["administrator", "creator"]:
    bot.reply_to(message, "Bu komutu sadece grup yöneticileri kullanabilir!")
    return

  # Hedef kullanıcıyı belirleme (Mesajı yanıtlayarak veya @kullaniciadi yazarak)
  hedef_id = None
  hedef_isim = "Kullanıcı"

  # Yöntem A: Atılacak kişinin mesajını yanıtlayıp /ban yazıldıysa (En garantisi)
  if message.reply_to_message:
    hedef_id = message.reply_to_message.from_user.id
    hedef_isim = message.reply_to_message.from_user.first_name

  # Yöntem B: /ban @kullaniciadi veya /ban 123456789 şeklinde yazıldıysa
  else:
    parcalar = message.text.split()
    if len(parcalar) < 2:
      bot.reply_to(
          message,
          "Kullanım: Atılacak kişinin mesajını yanıtlayıp `/ban` yazın veya"
          " `/ban @kullaniciadi` şeklinde belirtin.",
          parse_mode="Markdown",
      )
      return

    hedef_arguman = parcalar[1]
    if hedef_arguman.isdigit():
      hedef_id = int(hedef_arguman)
    else:
      bot.reply_to(
          message,
          "Telegram kuralları gereği kullanıcı adıyla doğrudan ban atmak için"
          " **kişinin bir mesajını yanıtlayarak `/ban` yazmalısınız.**",
          parse_mode="Markdown",
      )
      return

  # Banlama işlemini gerçekleştir
  try:
    bot.ban_chat_member(message.chat.id, hedef_id)
    bot.reply_to(message, f"🚫 {hedef_isim} gruptan yasaklandı.")
  except Exception as e:
    bot.reply_to(
        message,
        "Kullanıcı atılamadı. Botun grupta **Yönetici (Admin)** olduğundan ve"
        " **Üye Yasaklama** yetkisi bulunduğundan emin olun.",
    )


# Botu başlatma bloğu
if __name__ == "__main__":
  print("Bot aktif edildi ve çalışıyor...")
  bot.infinity_polling()
