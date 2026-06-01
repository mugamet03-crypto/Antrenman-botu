import discord
from discord.ext import commands
import asyncio
import json
import os
import time
from flask import Flask
from threading import Thread

# 🌐 7/24 Aktif Kalma Web Sunucusu
app = Flask('')

@app.route('/')
def home():
    return "Bot 7/24 Aktif Kanka!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# 🤖 Bot Ayarları
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

DATA_FILE = "antrenman_verileri.json"
antrenman_sayilari = {}
antrenman_bitis_zamanlari = {}

def verileri_yukle():
    global antrenman_sayilari, antrenman_bitis_zamanlari
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                yuklenen_sayaclar = data.get("sayaclar", {})
                antrenman_sayilari = {int(k): v for k, v in yuklenen_sayaclar.items()}
                yuklenen_zamanlar = data.get("bitis_zamanlari", {})
                antrenman_bitis_zamanlari = {int(k): v for k, v in yuklenen_zamanlar.items()}
                print("✅ Veriler 7/24 sunucusuna yüklendi!")
        except Exception as e:
            print(f"Yükleme hatası: {e}")

def verileri_kaydet():
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            data = {"sayaclar": antrenman_sayilari, "bitis_zamanlari": antrenman_bitis_zamanlari}
            json.dump(data, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"Kaydetme hatası: {e}")

def kalan_sure_hesapla(oyuncu_id):
    if oyuncu_id in antrenman_bitis_zamanlari:
        kalan = antrenman_bitis_zamanlari[oyuncu_id] - time.time()
        if kalan > 0:
            return int(kalan / 60)
    return 0

@bot.event
async def on_ready():
    verileri_yukle()
    print(f"{bot.user.name} 7/24 sunucusunda aktif kanka!")

@bot.command()
async def antrenman(ctx):
    oyuncu_id = ctx.author.id
    oyuncu_isim = ctx.author.display_name
    guild = ctx.guild

    kalan_dakika = kalan_sure_hesapla(oyuncu_id)
    if kalan_dakika > 0:
        await ctx.send(f"🛑 **{oyuncu_isim}**, dinleniyorsun! Sahaya inmek için **{kalan_dakika} dakika** beklemelisin.")
        return

    if oyuncu_id not in antrenman_sayilari:
        antrenman_sayilari[oyuncu_id] = 0

    antrenman_sayilari[oyuncu_id] += 1
    mevcut_seri = antrenman_sayilari[oyuncu_id]
    antrenman_bitis_zamanlari[oyuncu_id] = time.time() + 1800
    verileri_kaydet()

    await ctx.send(f"🏃‍♂️ **{oyuncu_isim}** sahaya indi! **[{mevcut_seri}/10]** antrenmanına başladı. 30 dakika sıkı çalış! 🔥")
    await asyncio.sleep(1800)

    if kalan_sure_hesapla(oyuncu_id) == 0:
        await ctx.send(f"✅ **{oyuncu_isim}** antrenmanını ve dinlenmesini tamamladı! ⚽")

    if mevcut_seri == 10:
        antrenman_sayilari[oyuncu_id] = 0
        verileri_kaydet()
        await ctx.send(f"🔥 **HAYDAAA! {oyuncu_isim}** 10 antrenman serisini tamamladı! Sayacın sıfırlandı.")
        try:
            admin = guild.owner
            if admin: await admin.send(f"📢 **Antrenman Raporu**\n\nSunucundaki **{oyuncu_isim}** 10. antrenmanını tamamladı kanka!")
        except: pass

@bot.command()
async def durum(ctx, uye: discord.Member = None):
    if uye is None: uye = ctx.author
    oyuncu_id = uye.id
    sayac = antrenman_sayilari.get(oyuncu_id, 0)
    kalan_dakika = kalan_sure_hesapla(oyuncu_id)

    durum_mesaji = f"📊 **{uye.display_name} Antrenman Durumu**\n"
    durum_mesaji += f"───────────────────────\n"
    durum_mesaji += f"🔄 **Mevcut Antrenman Sayısı:** {sayac}/10\n"
    if kalan_dakika > 0:
        durum_mesaji += f"⏳ **Dinlenme Durumu:** {kalan_dakika} dakika sonra tekrar antrenman yapabilir."
    else:
        durum_mesaji += f"✅ **Dinlenme Durumu:** Sahaya inebilir!"
    await ctx.send(durum_mesaji)

# Web sunucusunu başlat ve botu ateşle
keep_alive()
bot.run('YOUR_BOT_TOKEN_HERE')
