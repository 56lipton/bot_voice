import telebot
import os
import requests
import speech_recognition as sr
from pydub import AudioSegment

BOT_TOKEN = '''токен'''
bot = telebot.TeleBot(BOT_TOKEN)

recognizer = sr.Recognizer()

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "Отправь голосовое — я переведу его в текст!")

@bot.message_handler(content_types=['voice'])
def voice_to_text(message):
    try:

        file_info = bot.get_file(message.voice.file_id)
        file_path = file_info.file_path
        file_url = f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_path}"
        ogg_data = requests.get(file_url).content

        with open("voice.ogg", "wb") as f:
            f.write(ogg_data)

        sound = AudioSegment.from_ogg("voice.ogg")
        sound.export("voice.wav", format="wav")

        with sr.AudioFile("voice.wav") as source:
            audio_data = recognizer.record(source)
            text = recognizer.recognize_google(audio_data, language="ru-RU")

        bot.reply_to(message, f"🗣 {text}")

    except sr.UnknownValueError:
        bot.reply_to(message, "Не удалось распознать речь.")
    except Exception as e:
        bot.reply_to(message, f"Ошибка: {e}")
    finally:
        for f in ["voice.ogg", "voice.wav"]:
            if os.path.exists(f):
                os.remove(f)

bot.polling(non_stop=True)