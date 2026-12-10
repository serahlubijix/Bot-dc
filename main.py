import discord, random, time, json, os, requests, asyncio
from discord.ext import commands, tasks
from discord import app_commands
from datetime import datetime, timedelta, date

TOKEN = os.getenv("DISCORD_TOKEN")
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

PREFIXES = {}
def get_prefix(bot, msg):
    return PREFIXES.get(str(msg.guild.id) if msg.guild else "dm", "!")

bot = commands.Bot(command_prefix=get_prefix, intents=intents, help_command=None)
DB_FILE = "db.json"
try:
    DB = json.load(open(DB_FILE))
except:
    DB = {"users": {}, "guilds": {}}
def save():
    try:
        json.dump(DB, open(DB_FILE, "w"))
    except:
        pass

def U(uid):
    uid = str(uid)
    if uid not in DB["users"]:
        DB["users"][uid] = {"coin":0,"xp":0,"level":1,"started":False,"modes":[],"lang":"id","mode":"energetik","last_daily":0,"last_weekly":0,"last_wheel":0,"last_kerja":0,"last_slot":0,"last_steal":0,"potion_until":0,"voted":False,"last_msg":0,"partner":None,"streak":0,"last_streak_day":"","pet":None,"pet_hunger":100,"pet_happy":100,"dating_char":None,"dating_start":"","dating_aff":20,"dating_last_day":0,"dating_done":False,"total_chat":0,"total_gacha_win":0,"total_meme":0}
    u = DB["users"][uid]
    for k,v in {"coin":0,"xp":0,"level":1,"started":False,"modes":[],"lang":"id","mode":"energetik","last_daily":0,"last_weekly":0,"last_wheel":0,"last_kerja":0,"last_slot":0,"last_steal":0,"potion_until":0,"voted":False,"last_msg":0,"partner":None,"streak":0,"last_streak_day":"","pet":None,"pet_hunger":100,"pet_happy":100,"dating_char":None,"dating_start":"","dating_aff":20,"dating_last_day":0,"dating_done":False,"total_chat":0,"total_gacha_win":0,"total_meme":0}.items():
        if k not in u:
            u[k] = v
    return u

def G(gid):
    gid = str(gid)
    if gid not in DB["guilds"]:
        DB["guilds"][gid] = {"level_off":False,"prefix":"!"}
    return DB["guilds"][gid]

LANGS = {
"id": {
"need_start":"Kamu belum /start! Ketik /start dulu ya! ✨",
"start_title":"👋 SELAMAT DATANG DI BOT!",
"start_desc":"Pilih mau pake bot ini buat apa? Bisa pilih lebih dari 1!",
"started":"Kamu udah /start! Selamat bermain! 🎉",
"balance":"💰 BALANCE","coin":"Koin","level":"Level","xp":"XP","rank":"🏆 RANK",
"daily_ok":"Daily claim! Kamu dapet {n} koin! 🎉 Streak {s} hari! Bonus +{b}!","daily_wait":"Udah claim! Coba lagi dalam {h} jam!",
"weekly_ok":"Weekly! +50 koin! 🔥","weekly_wait":"Udah claim weekly! Coba lagi dalam {d} hari!",
"shop_title":"🛒 EPIC SHOP","shop_desc":"Belanja pake koin! Potion butuh VOTE dulu!",
"buy_ok":"Berhasil beli {item}! 🎉","buy_fail":"Koin kurang! Punya {c}, butuh {p}",
"vote_need":"Potion butuh VOTE dulu! Vote di top.gg ya!",
"gacha_lose":"Gacha... ZONK! -{n} koin 😭 (80%)","gacha_back":"Gacha... Uang balik! {n} koin (19%)","gacha_win":"GACHA JACKPOT! DOUBLE! +{n} koin!! 🤯 (1%)",
"wheel_win":"JACKPOT RODA! Kamu dapet CUSTOM ROLE! 👑 (3%)","wheel_lose":"Roda berhenti di {n} koin!","wheel_cd":"Roda cooldown! Coba lagi besok!",
"levelup":"LEVEL UP! 🎉 Kamu naik ke Level {l}! Butuh {need} XP lagi!",
"meme_title":"😂 MEME","info_title":"ℹ️ INFO BOT","mode_set":"Mode diganti ke {m}!",
"lang_set":"Bahasa diganti ke Indonesia!","lang_set_en":"Language changed to English!",
"toggle_off":"Level di server ini DIMATIKAN!","toggle_on":"Level di server ini DINYALAKAN!",
"dating_title":"💕 DATING SIM","minigame_title":"🎮 MINIGAME",
},
"en": {
"need_start":"You haven't /start yet! Type /start first! ✨",
"start_title":"👋 WELCOME TO THE BOT!",
"start_desc":"What do you want to use this bot for? You can pick more than 1!",
"started":"You already did /start! Have fun! 🎉",
"balance":"💰 BALANCE","coin":"Coins","level":"Level","xp":"XP","rank":"🏆 RANK",
"daily_ok":"Daily claimed! You got {n} coins! 🎉 Streak {s} days! Bonus +{b}!","daily_wait":"Already claimed! Try again in {h} hours!",
"weekly_ok":"Weekly! +50 coins! 🔥","weekly_wait":"Already claimed weekly! Try again in {d} days!",
"shop_title":"🛒 EPIC SHOP","shop_desc":"Shop with coins! Potion needs VOTE first!",
"buy_ok":"Bought {item}! 🎉","buy_fail":"Not enough coins! You have {c}, need {p}",
"vote_need":"Potion needs VOTE first! Vote on top.gg!",
"gacha_lose":"Gacha... LOSE! -{n} coins 😭 (80%)","gacha_back":"Gacha... Money back! {n} coins (19%)","gacha_win":"GACHA JACKPOT! DOUBLE! +{n} coins!! 🤯 (1%)",
"wheel_win":"WHEEL JACKPOT! You got CUSTOM ROLE! 👑 (3%)","wheel_lose":"Wheel landed on {n} coins!","wheel_cd":"Wheel on cooldown! Try again tomorrow!",
"levelup":"LEVEL UP! 🎉 You reached Level {l}! Need {need} more XP!",
"meme_title":"😂 MEME","info_title":"ℹ️ BOT INFO","mode_set":"Mode changed to {m}!",
"lang_set":"Bahasa diganti ke Indonesia!","lang_set_en":"Language changed to English!",
"toggle_off":"Level in this server is OFF!","toggle_on":"Level in this server is ON!",
"dating_title":"💕 DATING SIM","minigame_title":"🎮 MINIGAME",
}
}
def T(uid, key, **kw):
    u = U(uid)
    lang = u.get("lang","id")
    txt = LANGS.get(lang, LANGS["id"]).get(key, key)
    try:
        return txt.format(**kw) if kw else txt
    except:
        return txt

MODES = {
"energetik": {"id":"WOOO! GASSS! 🔥🔥 ","en":"WOOO! LET'S GO! 🔥🔥 "},
"tsundere": {"id":"H-hmph! Bukan karena aku peduli ya! 😤 ","en":"H-hmph! It's not like I care! 😤 "},
"deredere": {"id":"Ehehe~ Seneng banget ketemu kamu! 💕 ","en":"Ehehe~ So happy to see you! 💕 "},
"cool": {"id":"...Hm. Oke. 😎 ","en":"...Hm. Okay. 😎 "},
}
def style(uid, txt):
    u = U(uid)
    m = u.get("mode","energetik")
    lang = u.get("lang","id")
    pre = MODES.get(m, MODES["energetik"]).get(lang,"")
    return pre + str(txt)

def need_xp(level):
    return 100 + (level-1)*80
def add_xp(uid, amount):
    u = U(uid)
    now = time.time()
    mult = 1.2 if now < u.get("potion_until",0) else 1.0
    u["xp"] += int(amount*mult)
    leveled = False
    while u["xp"] >= need_xp(u["level"]):
        u["xp"] -= need_xp(u["level"])
        u["level"] += 1
        leveled = True
    save()
    return leveled, u["level"]

def today_str():
    return date.today().isoformat()

@tasks.loop(minutes=5)
async def presence_loop():
    msgs = ["🔥 BOT HADIR! GAS MAIN! /start buat mulai!","✨ HADIR HADIR! Ada yang mau main minigame?","💕 AKU HADIR! /meme /daily /dating GAS!","🎮 HADIR! Bot paling energetik se-Discord!","💰 /kerja /slot /duel GAS CUAN!"]
    try:
        await bot.change_presence(activity=discord.Game(random.choice(msgs)))
    except:
        pass

@bot.event
async def on_ready():
    print(f"LOGIN {bot.user}")
    try:
        await bot.tree.sync()
        print("SYNC OK")
    except Exception as e:
        print(e)
    try:
        presence_loop.start()
    except:
        pass
    await bot.change_presence(activity=discord.Game("🔥 HADIR! Bot paling energetik! Ketik /start!"))

@bot.event
async def on_app_command_error(i, error):
    try:
        msg = f"❌ Oops error! Coba lagi ya! `{str(error)[:100]}`"
        if i.response.is_done():
            await i.followup.send(msg, ephemeral=True)
        else:
            await i.response.send_message(msg, ephemeral=True)
    except:
        pass

@bot.event
async def on_message(msg):
    if msg.author.bot or not msg.guild:
        return
    try:
        u = U(msg.author.id)
        if not u["started"]:
            return
        g = G(msg.guild.id)
        if g["level_off"]:
            return
        u["total_chat"] = u.get("total_chat",0)+1
        if time.time() - u.get("last_msg",0) > 10:
            u["last_msg"] = time.time()
            leveled, lvl = add_xp(msg.author.id, random.randint(5,15))
            if leveled:
                txt = T(msg.author.id,"levelup",l=lvl,need=need_xp(lvl))
                await msg.channel.send(style(msg.author.id, txt))
        save()
    except:
        pass
    await bot.process_commands(msg)

def need_start_check(uid):
    return U(uid)["started"]

class StartView(discord.ui.View):
    def __init__(self, uid):
        super().__init__(timeout=120)
        self.uid = uid
        self.picks = set()
    @discord.ui.button(label="💕 Dating Sim", style=discord.ButtonStyle.danger)
    async def b1(self, i:discord.Interaction, b:discord.ui.Button):
        self.picks.add("dating")
        await i.response.send_message("💕 Dating Sim dipilih! Bisa tambah lagi!", ephemeral=True)
    @discord.ui.button(label="❓ Tanya Jawab", style=discord.ButtonStyle.primary)
    async def b2(self, i:discord.Interaction, b:discord.ui.Button):
        self.picks.add("tanya")
        await i.response.send_message("❓ Tanya Jawab dipilih!", ephemeral=True)
    @discord.ui.button(label="🎮 Minigame", style=discord.ButtonStyle.success)
    async def b3(self, i:discord.Interaction, b:discord.ui.Button):
        self.picks.add("minigame")
        await i.response.send_message("🎮 Minigame dipilih!", ephemeral=True)
    @discord.ui.button(label="✅ SELESAI", style=discord.ButtonStyle.secondary)
    async def done(self, i:discord.Interaction, b:discord.ui.Button):
        if not self.picks:
            await i.response.send_message("Pilih minimal 1 dulu!", ephemeral=True)
            return
        u = U(self.uid)
        u["started"] = True
        u["modes"] = list(self.picks)
        save()
        await i.response.send_message(style(self.uid, T(self.uid,"started")), ephemeral=False)
        self.stop()

@bot.tree.command(name="start", description="Mulai bot! Cuma sekali!")
async def start_cmd(i:discord.Interaction):
    u = U(i.user.id)
    if u["started"]:
        await i.response.send_message(T(i.user.id,"started"), ephemeral=True)
        return
    e = discord.Embed(title=T(i.user.id,"start_title"), description=T(i.user.id,"start_desc")+"\n\n💕 Dating Sim\n❓ Tanya Jawab\n🎮 Minigame\n\nBisa pilih lebih dari 1!", color=0xff6b9d)
    await i.response.send_message(embed=e, view=StartView(i.user.id), ephemeral=True)

@bot.tree.command(name="ping", description="Cek ping kamu!")
async def ping(i:discord.Interaction):
    await i.response.defer()
    ms = int(bot.latency*1000)
    await i.followup.send(style(i.user.id, f"PONG! 🏓 Ping: **{ms}ms**"))

@bot.tree.command(name="debug", description="Cek bot sehat apa engga!")
async def debug_cmd(i:discord.Interaction):
    total = len(DB["users"])
    msg = f"✅ Bot SEHAT!\nPing: {int(bot.latency*1000)}ms\nTotal user: {total}\nTanggal: {today_str()}\nVersi: V2 Day-10"
    await i.response.send_message(msg, ephemeral=True)

@bot.tree.command(name="tanya", description="Tanya jawab AI!")
async def tanya(i:discord.Interaction, pertanyaan: str):
    if not need_start_check(i.user.id):
        await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True)
        return
    await i.response.defer()
    ans = [f"Menurut aku, '{pertanyaan}' itu... GAS AJA! 🔥", f"Hmm '{pertanyaan}'? Jawabannya: IYA, GAS!", f"'{pertanyaan}'? Aku setuju 1000%! 💕", f"'{pertanyaan}'? Coba tanya hati kamu, jawabannya udah ada di sana! ✨"]
    await i.followup.send(style(i.user.id, random.choice(ans)))

@bot.tree.command(name="8ball", description="Tanya Magic 8 Ball!")
async def eightball(i:discord.Interaction, pertanyaan: str):
    if not need_start_check(i.user.id):
        await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True)
        return
    ans = ["🎱 PASTI IYA!", "🎱 Hmm... 50:50 sih", "🎱 JANGAN, BAHAYA!", "🎱 GAS AJA, YOLO!", "🎱 Tanya lagi besok!", "🎱 1000% IYA!", "🎱 Mending jangan dulu...", "🎱 Semesta bilang IYA!"]
    await i.response.send_message(style(i.user.id, f"Pertanyaan: *{pertanyaan}*\nJawaban: **{random.choice(ans)}**"))

@bot.tree.command(name="quotes", description="Quotes random!")
async def quotes_cmd(i:discord.Interaction):
    q = ["Gagal itu wajar, yang ga wajar tuh nyerah! 🔥","Capek? Istirahat, bukan berhenti! 💪","Kamu lebih kuat dari yang kamu kira! ✨","Jangan bandingin Day 1 kamu sama Day 100 orang lain!","Dikit-dikit lama-lama jadi bukit! Koin juga gitu! 💰"]
    await i.response.send_message(f"💬 **Quotes Hari Ini:**\n*{random.choice(q)}*")

@bot.tree.command(name="profil", description="Lihat profil lengkap kamu!")
async def profil(i:discord.Interaction):
    if not need_start_check(i.user.id):
        await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True)
        return
    u = U(i.user.id)
    e = discord.Embed(title=f"👤 PROFIL {i.user.name}", color=0xff6b9d)
    e.add_field(name="💰 Koin", value=str(u["coin"]), inline=True)
    e.add_field(name="📊 Level", value=f"Lv {u['level']} ({u['xp']}/{need_xp(u['level'])} XP)", inline=True)
    e.add_field(name="🔥 Streak", value=f"{u.get('streak',0)} hari", inline=True)
    e.add_field(name="💕 Partner", value=u.get("partner") or "Belum ada", inline=True)
    e.add_field(name="🐾 Pet", value=u.get("pet") or "Belum punya", inline=True)
    e.add_field(name="💬 Total Chat", value=str(u.get("total_chat",0)), inline=True)
    e.add_field(name="🎮 Mode", value=u.get("mode","energetik"), inline=True)
    e.add_field(name="🌐 Bahasa", value=u.get("lang","id"), inline=True)
    e.add_field(name="💕 Dating", value=f"{u.get('dating_char') or '-'} Day {get_dating_day(i.user.id)}/10" if u.get("dating_char") else "Belum dating", inline=True)
    e.set_thumbnail(url=i.user.display_avatar.url if i.user.display_avatar else None)
    await i.response.send_message(embed=e)

@bot.tree.command(name="level", description="Cek level kamu!")
async def level_cmd(i:discord.Interaction):
    if not need_start_check(i.user.id):
        await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True)
        return
    u = U(i.user.id)
    e = discord.Embed(title=f"📊 {T(i.user.id,'level')}", description=f"**Lv {u['level']}**\nXP: {u['xp']}/{need_xp(u['level'])}\n💰 {u['coin']} koin\n🔥 Streak: {u.get('streak',0)} hari\n💕 Partner: {u.get('partner') or 'Belum ada'}", color=0x00ff88)
    await i.response.send_message(embed=e)

@bot.tree.command(name="balance", description="Cek koin!")
async def bal(i:discord.Interaction):
    if not need_start_check(i.user.id):
        await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True)
        return
    u = U(i.user.id)
    await i.response.send_message(style(i.user.id, f"💰 {T(i.user.id,'balance')}: **{u['coin']}** koin!"))

@bot.tree.command(name="rank", description="Rank kamu!")
async def rank_cmd(i:discord.Interaction):
    if not need_start_check(i.user.id):
        await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True)
        return
    sorted_users = sorted(DB["users"].items(), key=lambda x: (x[1]["level"], x[1]["xp"]), reverse=True)
    rank = next((idx+1 for idx,(k,v) in enumerate(sorted_users) if k==str(i.user.id)), 999)
    u = U(i.user.id)
    await i.response.send_message(f"🏆 Kamu Rank **#{rank}**! Lv {u['level']} | {u['xp']} XP | {u['coin']} koin")

@bot.tree.command(name="leaderboard", description="Top 10!")
async def lb(i:discord.Interaction):
    top = sorted(DB["users"].items(), key=lambda x: (x[1]["level"], x[1]["xp"]), reverse=True)[:10]
    txt = "\n".join([f"{idx+1}. <@{k}> - Lv {v['level']} | {v['coin']} koin" for idx,(k,v) in enumerate(top)]) or "Kosong!"
    await i.response.send_message(f"🏆 **LEADERBOARD**\n\n{txt}")

@bot.tree.command(name="daily", description="Claim daily + streak!")
async def daily(i:discord.Interaction):
    if not need_start_check(i.user.id):
        await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True)
        return
    u = U(i.user.id)
    now = time.time()
    if now - u["last_daily"] < 86400:
        h = int((86400 - (now - u["last_daily"])) // 3600)
        msg = T(i.user.id,"daily_wait",h=h)
        await i.response.send_message(msg, ephemeral=True)
        return
    today = today_str()
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    if u.get("last_streak_day") == yesterday:
        u["streak"] = u.get("streak",0) + 1
    elif u.get("last_streak_day") == today:
        pass
    else:
        u["streak"] = 1
    u["last_streak_day"] = today
    bonus = min(u["streak"]*5, 50)
    n = random.randint(5,30)
    total = n + bonus
    u["coin"] += total
    u["last_daily"] = now
    save()
    msg = T(i.user.id,"daily_ok",n=n,s=u["streak"],b=bonus)
    await i.response.send_message(style(i.user.id, msg))

@bot.tree.command(name="weekly", description="Claim weekly 50 koin!")
async def weekly(i:discord.Interaction):
    if not need_start_check(i.user.id):
        await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True)
        return
    u = U(i.user.id)
    now = time.time()
    if now - u["last_weekly"] < 604800:
        msg = T(i.user.id,"weekly_wait",d=7)
        await i.response.send_message(msg, ephemeral=True)
        return
    u["coin"] += 50
    u["last_weekly"] = now
    save()
    await i.response.send_message(style(i.user.id, T(i.user.id,"weekly_ok")))

@bot.tree.command(name="kerja", description="Kerja dapet koin! Cooldown 1 jam!")
async def kerja(i:discord.Interaction):
    if not need_start_check(i.user.id):
        await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True)
        return
    u = U(i.user.id)
    now = time.time()
    if now - u.get("last_kerja",0) < 3600:
        sisa = int((3600 - (now - u["last_kerja"])) // 60)
        await i.response.send_message(f"Capek! Istirahat {sisa} menit lagi! 😮‍💨", ephemeral=True)
        return
    jobs = [("Barista ☕", 25, 50), ("Kurir 📦", 20, 45), ("Programmer 💻", 30, 60), ("Koki 🍳", 22, 48), ("Streamer 🎮", 28, 65)]
    job, lo, hi = random.choice(jobs)
    dapet = random.randint(lo, hi)
    u["coin"] += dapet
    u["last_kerja"] = now
    save()
    await i.response.send_message(style(i.user.id, f"Kamu kerja jadi **{job}**! +{dapet} koin! 💰"))

@bot.tree.command(name="transfer", description="Kirim koin ke temen!")
async def transfer(i:discord.Interaction, user: discord.Member, jumlah: int):
    if not need_start_check(i.user.id):
        await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True)
        return
    if jumlah <= 0:
        await i.response.send_message("Jumlah harus lebih dari 0!", ephemeral=True)
        return
    if user.id == i.user.id:
        await i.response.send_message("Ga bisa transfer ke diri sendiri!", ephemeral=True)
        return
    u = U(i.user.id)
    if u["coin"] < jumlah:
        await i.response.send_message(f"Koin kurang! Punya {u['coin']}", ephemeral=True)
        return
    u["coin"] -= jumlah
    U(user.id)["coin"] += jumlah
    save()
    await i.response.send_message(f"✅ Berhasil transfer **{jumlah} koin** ke {user.mention}! 💸")

@bot.tree.command(name="duel", description="Duel lawan temen! Menang dapet koin lawan!")
async def duel(i:discord.Interaction, lawan: discord.Member, taruhan: int):
    if not need_start_check(i.user.id):
        await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True)
        return
    if lawan.id == i.user.id:
        await i.response.send_message("Ga bisa duel diri sendiri!", ephemeral=True)
        return
    if taruhan <= 0:
        await i.response.send_message("Taruhan harus > 0!", ephemeral=True)
        return
    u = U(i.user.id)
    v = U(lawan.id)
    if u["coin"] < taruhan or v["coin"] < taruhan:
        await i.response.send_message("Salah satu koin kurang!", ephemeral=True)
        return
    my = random.randint(1,100)
    enemy = random.randint(1,100)
    if my == enemy:
        await i.response.send_message(f"🤝 SERI! Kamu {my} vs {lawan.mention} {enemy}. Koin balik!")
        return
    if my > enemy:
        u["coin"] += taruhan
        v["coin"] -= taruhan
        hasil = f"🏆 KAMU MENANG! Kamu {my} vs {enemy}. +{taruhan} koin!"
    else:
        u["coin"] -= taruhan
        v["coin"] += taruhan
        hasil = f"😭 KAMU KALAH! Kamu {my} vs {enemy}. -{taruhan} koin!"
    save()
    await i.response.send_message(hasil)

@bot.tree.command(name="slot", description="Mesin slot! 3 buah sama = JACKPOT!")
async def slot(i:discord.Interaction, taruhan: int):
    if not need_start_check(i.user.id):
        await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True)
        return
    u = U(i.user.id)
    if taruhan <= 0:
        await i.response.send_message("Taruhan harus > 0!", ephemeral=True)
        return
    if u["coin"] < taruhan:
        await i.response.send_message("Koin kurang!", ephemeral=True)
        return
    symbols = ["🍒","🍋","🔔","💎","7️⃣","⭐"]
    a = random.choice(symbols)
    b = random.choice(symbols)
    c = random.choice(symbols)
    txt = f"🎰 | {a} | {b} | {c} | 🎰\n"
    if a == b == c:
        win = taruhan * 5
        u["coin"] += win
        txt += f"JACKPOT!!! +{win} koin!! 🤯"
    elif a == b or b == c or a == c:
        win = taruhan
        u["coin"] += win
        txt += f"Lumayan! 2 sama! +{win} koin!"
    else:
        u["coin"] -= taruhan
        txt += f"Zonk! -{taruhan} koin 😭"
    save()
    await i.response.send_message(style(i.user.id, txt))

@bot.tree.command(name="tebak", description="Tebak angka 1-100! Bener dapet 100 koin!")
async def tebak(i:discord.Interaction, angka: int):
    if not need_start_check(i.user.id):
        await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True)
        return
    if angka < 1 or angka > 100:
        await i.response.send_message("Angka harus 1-100!", ephemeral=True)
        return
    target = random.randint(1,100)
    u = U(i.user.id)
    if angka == target:
        u["coin"] += 100
        save()
        await i.response.send_message(f"🤯 GILA BENER! Angkanya emang {target}! +100 koin!")
    elif abs(angka-target) <= 5:
        u["coin"] += 20
        save()
        await i.response.send_message(f"Deket banget! Angkanya {target}, tebakanmu {angka}. +20 koin!")
    else:
        await i.response.send_message(f"Salah! Angkanya {target}, tebakanmu {angka}. Coba lagi!")

@bot.tree.command(name="trivia", description="Kuis! Jawab bener dapet koin + XP!")
async def trivia(i:discord.Interaction):
    if not need_start_check(i.user.id):
        await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True)
        return
    soal = [
        ("Ibukota Indonesia?", "jakarta", ["jakarta","bandung","surabaya"]),
        ("2 + 2 x 3 = ?", "8", ["6","8","12"]),
        ("Planet terdekat matahari?", "merkurius", ["venus","merkurius","mars"]),
        ("Warna langit siang?", "biru", ["biru","hijau","merah"]),
    ]
    q, ans, opts = random.choice(soal)
    view = discord.ui.View(timeout=30)
    for o in opts:
        btn = discord.ui.Button(label=o, style=discord.ButtonStyle.primary)
        async def cb(inter, b=btn, correct=ans):
            if inter.user.id != i.user.id:
                await inter.response.send_message("Bukan kuis kamu!", ephemeral=True)
                return
            if b.label.lower() == correct.lower():
                u = U(i.user.id)
                u["coin"] += 30
                save()
                leveled,_ = add_xp(i.user.id, 20)
                await inter.response.send_message(f"✅ BENER! +30 koin +20 XP!", ephemeral=True)
            else:
                await inter.response.send_message(f"❌ Salah! Jawabannya **{correct}**!", ephemeral=True)
            view.stop()
        btn.callback = cb
        view.add_item(btn)
    await i.response.send_message(f"🧠 **TRIVIA:** {q}", view=view, ephemeral=True)

@bot.tree.command(name="pet", description="Pelihara hewan! /pet adopsi /pet kasih_makan")
@app_commands.choices(aksi=[app_commands.Choice(name="Adopsi", value="adopsi"), app_commands.Choice(name="Kasih Makan (10 koin)", value="makan"), app_commands.Choice(name="Cek Pet", value="cek")])
async def pet_cmd(i:discord.Interaction, aksi: str):
    if not need_start_check(i.user.id):
        await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True)
        return
    u = U(i.user.id)
    if aksi == "adopsi":
        if u.get("pet"):
            await i.response.send_message(f"Kamu udah punya {u['pet']}!", ephemeral=True)
            return
        pets = ["🐱 Kucing", "🐶 Anjing", "🐰 Kelinci", "🦊 Rubah", "🐉 Naga Mini"]
        u["pet"] = random.choice(pets)
        u["pet_hunger"] = 100
        u["pet_happy"] = 100
        save()
        await i.response.send_message(f"🎉 Kamu adopsi **{u['pet']}**! Rawat dia ya!")
    elif aksi == "makan":
        if not u.get("pet"):
            await i.response.send_message("Kamu belum punya pet! /pet adopsi dulu!", ephemeral=True)
            return
        if u["coin"] < 10:
            await i.response.send_message("Koin kurang! Butuh 10!", ephemeral=True)
            return
        u["coin"] -= 10
        u["pet_hunger"] = 100
        u["pet_happy"] = min(100, u.get("pet_happy",100)+20)
        bonus = random.randint(5,20)
        u["coin"] += bonus
        save()
        await i.response.send_message(f"{u['pet']} kenyang! +{bonus} koin karena dia seneng! 🐾")
    else:
        if not u.get("pet"):
            await i.response.send_message("Belum punya pet!", ephemeral=True)
            return
        await i.response.send_message(f"🐾 **{u['pet']}**\n🍖 Lapar: {u.get('pet_hunger',100)}/100\n😊 Seneng: {u.get('pet_happy',100)}/100")

SHOP = {"bronze":{"price":50,"name":"🥉 Bronze Role"},"silver":{"price":150,"name":"🥈 Silver Role"},"diamond":{"price":400,"name":"💎 Diamond Role"},"legend":{"price":800,"name":"👑 LEGEND Role"},"potion":{"price":100,"name":"⚡ XP Potion 1.2x (1 jam)"}}
class ShopView(discord.ui.View):
    def __init__(self, uid):
        super().__init__(timeout=120)
        self.uid = uid
    @discord.ui.button(label="🥉 Bronze 50", style=discord.ButtonStyle.secondary)
    async def a(self, i, b): await self.buy(i,"bronze")
    @discord.ui.button(label="🥈 Silver 150", style=discord.ButtonStyle.secondary)
    async def b(self, i, b): await self.buy(i,"silver")
    @discord.ui.button(label="💎 Diamond 400", style=discord.ButtonStyle.primary)
    async def c(self, i, b): await self.buy(i,"diamond")
    @discord.ui.button(label="👑 LEGEND 800", style=discord.ButtonStyle.danger)
    async def d(self, i, b): await self.buy(i,"legend")
    @discord.ui.button(label="⚡ Potion 100 (VOTE)", style=discord.ButtonStyle.success)
    async def e(self, i, b): await self.buy(i,"potion")
    async def buy(self, i, key):
        if i.user.id != self.uid:
            await i.response.send_message("Bukan shop kamu!", ephemeral=True)
            return
        u = U(i.user.id)
        item = SHOP[key]
        if key == "potion" and not u.get("voted"):
            await i.response.send_message(T(i.user.id,"vote_need"), ephemeral=True)
            return
        if u["coin"] < item["price"]:
            await i.response.send_message(T(i.user.id,"buy_fail",c=u["coin"],p=item["price"]), ephemeral=True)
            return
        u["coin"] -= item["price"]
        if key == "potion":
            u["potion_until"] = time.time()+3600
        else:
            try:
                role = discord.utils.get(i.guild.roles, name=item["name"].split(" ",1)[1] if " " in item["name"] else item["name"])
                if role:
                    await i.user.add_roles(role)
            except:
                pass
        save()
        await i.response.send_message(style(i.user.id, T(i.user.id,"buy_ok",item=item["name"])), ephemeral=True)

@bot.tree.command(name="shop", description="Buka shop!")
async def shop_cmd(i:discord.Interaction):
    if not need_start_check(i.user.id):
        await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True)
        return
    e = discord.Embed(title=T(i.user.id,"shop_title"), description=T(i.user.id,"shop_desc")+"\n\n🥉 Bronze - 50\n🥈 Silver - 150\n💎 Diamond - 400\n👑 LEGEND - 800\n⚡ Potion 1.2x 1 jam - 100 (butuh VOTE)", color=0xffd700)
    await i.response.send_message(embed=e, view=ShopView(i.user.id))

@bot.tree.command(name="gacha", description="Gacha! 80% lose, 19% balik, 1% double!")
async def gacha(i:discord.Interaction, taruhan: int):
    if not need_start_check(i.user.id):
        await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True)
        return
    u = U(i.user.id)
    if taruhan <= 0:
        await i.response.send_message("Taruhan harus > 0!", ephemeral=True)
        return
    if u["coin"] < taruhan:
        await i.response.send_message("Koin kurang!", ephemeral=True)
        return
    r = random.random()
    if r < 0.80:
        u["coin"] -= taruhan
        msg = T(i.user.id,"gacha_lose",n=taruhan)
    elif r < 0.99:
        msg = T(i.user.id,"gacha_back",n=taruhan)
    else:
        u["coin"] += taruhan
        u["total_gacha_win"] = u.get("total_gacha_win",0)+1
        msg = T(i.user.id,"gacha_win",n=taruhan)
    save()
    await i.response.send_message(style(i.user.id, msg))

@bot.tree.command(name="roda", description="Roda Keberuntungan! 3% custom role, cooldown 1 hari!")
async def roda(i:discord.Interaction):
    if not need_start_check(i.user.id):
        await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True)
        return
    u = U(i.user.id)
    now = time.time()
    if now - u["last_wheel"] < 86400:
        await i.response.send_message(T(i.user.id,"wheel_cd"), ephemeral=True)
        return
    u["last_wheel"] = now
    if random.random() < 0.03:
        try:
            role = await i.guild.create_role(name=f"👑 Lucky {i.user.name}", colour=discord.Colour.gold())
            await i.user.add_roles(role)
        except: pass
        await i.response.send_message(style(i.user.id, T(i.user.id,"wheel_win")))
        save()
        return
    n = random.choice([5,10,15,20,30])
    u["coin"] += n
    save()
    await i.response.send_message(style(i.user.id, T(i.user.id,"wheel_lose",n=n)))

@bot.tree.command(name="minigame", description="Pilih minigame!")
@app_commands.choices(game=[app_commands.Choice(name="🦟 Tepok Nyamuk (RNG)", value="nyamuk"), app_commands.Choice(name="🧟 Kill Zombie", value="zombie"), app_commands.Choice(name="💀 Kill Skeleton", value="skeleton"), app_commands.Choice(name="🕷️ Kill Spider", value="spider"), app_commands.Choice(name="👹 Miniboss", value="miniboss")])
async def minigame(i:discord.Interaction, game: str):
    if not need_start_check(i.user.id):
        await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True)
        return
    u = U(i.user.id)
    if game == "nyamuk":
        jumlah = random.randint(3,15)
        dapet = jumlah*random.randint(2,5)
        u["coin"] += dapet
        save()
        await i.response.send_message(style(i.user.id, f"🦟 PLAK PLAK! Kamu nepok **{jumlah} nyamuk** (RNG)! +{dapet} koin!"))
    elif game == "miniboss":
        dmg = random.randint(50,150)
        loot = random.randint(30,100)
        u["coin"] += loot
        save()
        await i.response.send_message(style(i.user.id, f"👹 MINIBOSS KALAH! Damage {dmg}! Loot +{loot} koin +50 XP!"))
        add_xp(i.user.id, 50)
    else:
        nama = {"zombie":"🧟 Zombie","skeleton":"💀 Skeleton","spider":"🕷️ Spider"}[game]
        loot = random.randint(10,40)
        u["coin"] += loot
        save()
        await i.response.send_message(style(i.user.id, f"{nama} TERBUNUH! +{loot} koin!"))

MEME_SUBS = {"indonesia":["memes","dankmemes"],"jepang":["Animemes","animememes"],"amerika":["memes","dankmemes","funny"],"korea":["memes","dankmemes"],"inggris":["BritishMemes","memes"],"global":["memes","dankmemes"]}
MEME_CAT = {"absurd":["dankmemes","absurd"],"cringe":["cringetopia","memes"],"dark":["darkmemes","memes"],"random":["memes","dankmemes"],"wholesome":["wholesomememes"]}
@bot.tree.command(name="meme", description="Meme! Pilih region, kategori, jumlah!")
@app_commands.choices(region=[app_commands.Choice(name=x, value=x) for x in ["indonesia","jepang","amerika","korea","inggris","global"]], kategori=[app_commands.Choice(name=x, value=x) for x in ["random","absurd","cringe","dark","wholesome"]])
async def meme(i:discord.Interaction, region: str="indonesia", kategori: str="random", jumlah: int=1):
    if not need_start_check(i.user.id):
        await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True)
        return
    await i.response.defer()
    jumlah = max(1,min(jumlah,5))
    out = []
    pool = MEME_CAT.get(kategori, MEME_CAT["random"]) if kategori != "random" else MEME_SUBS.get(region, MEME_SUBS["global"])
    for k in range(jumlah):
        url = None
        title = ""
        for coba in pool+["memes"]:
            try:
                r = requests.get(f"https://meme-api.com/gimme/{coba}", timeout=10).json()
                if r.get("url"):
                    url = r.get("url")
                    title = r.get("title","")
                    break
            except: continue
        out.append(f"**{k+1}. {region.upper()} | {kategori.upper()}**\n{title}\n{url or 'Gagal load, coba lagi!'}")
    U(i.user.id)["total_meme"] = U(i.user.id).get("total_meme",0)+jumlah
    save()
    await i.followup.send(f"😂 **{T(i.user.id,'meme_title')} {region.upper()} - {kategori.upper()}**\n\n"+"\n\n".join(out))

@bot.tree.command(name="bahasa", description="Ganti bahasa / Change language")
@app_commands.choices(bahasa=[app_commands.Choice(name="🇮🇩 Indonesia", value="id"), app_commands.Choice(name="🇺🇸 English", value="en")])
async def bahasa_cmd(i:discord.Interaction, bahasa: str):
    U(i.user.id)["lang"] = bahasa
    save()
    await i.response.send_message(T(i.user.id,"lang_set_en") if bahasa=="en" else T(i.user.id,"lang_set"), ephemeral=True)

@bot.tree.command(name="mode", description="Ganti mode bot!")
@app_commands.choices(mode=[app_commands.Choice(name=x, value=x) for x in ["energetik","tsundere","deredere","cool"]])
async def mode_cmd(i:discord.Interaction, mode: str):
    U(i.user.id)["mode"] = mode
    save()
    await i.response.send_message(T(i.user.id,"mode_set",m=mode))

@bot.tree.command(name="togglelevel", description="Matikan/nyalakan level di server ini!")
async def toggle_cmd(i:discord.Interaction):
    if not i.user.guild_permissions.administrator:
        await i.response.send_message("Cuma admin!", ephemeral=True)
        return
    g = G(i.guild.id)
    g["level_off"] = not g["level_off"]
    save()
    await i.response.send_message(T(i.user.id,"toggle_off") if g["level_off"] else T(i.user.id,"toggle_on"))

@bot.tree.command(name="setprefix", description="Ganti prefix command teks! (slash tetep /)")
async def setprefix(i:discord.Interaction, prefix: str):
    if not i.user.guild_permissions.administrator:
        await i.response.send_message("Cuma admin!", ephemeral=True)
        return
    G(i.guild.id)["prefix"] = prefix
    PREFIXES[str(i.guild.id)] = prefix
    save()
    await i.response.send_message(f"Prefix diganti ke `{prefix}`! Slash tetep `/` ya!")

@bot.tree.command(name="info", description="Info bot!")
async def info_cmd(i:discord.Interaction):
    rel = (datetime.now()-timedelta(days=1)).strftime("%d %B %Y")
    e = discord.Embed(title=T(i.user.id,"info_title"), description=f"**Release Date:** {rel}\n**Pembuat:** welp_dodgeit\n**Versi:** V2 - Day 10 Dating Real-Time\n**Mode:** Energetik / Tsundere / DereDere / Cool\n**Bahasa:** Indonesia + English\n**Fitur:** Level, Shop, Gacha, Roda, Minigame, Dating Sim DDLC Day 10, Meme, Kerja, Slot, Duel, Pet, Trivia, dll!", color=0x7289da)
    await i.response.send_message(embed=e)

# ===== DATING DDLC DAY 10 REAL TIME =====
DATING_CHARS = {
"sari": {"name":"Sari","type":"☀️ Cheerful","color":0xff9ecb,"desc":"Ceria, suka kue","greet":"Halo halo!! Kamu dateng! Aku udah nungguin dari tadi lho! Ehehe~ 💕"},
"nina": {"name":"Nina","type":"😤 Tsundere","color":0xff6b6b,"desc":"Galak di luar, soft di dalam. Suka manga & cupcake.","greet":"H-hah?! K-kamu ngapain kesini?! ...Duduk gih, aku udah bikin cupcake kok. Bukan buat kamu ya! 😤🧁"},
"yuki": {"name":"Yuki","type":"📚 Bookish","color":0xa78bfa,"desc":"Tenang, suka buku & teh.","greet":"...Ah, kamu. Maaf, aku lagi baca... Tapi... boleh duduk di sebelahku? 📖🍵"},
}
DATING_STORY = {
1: "Hari pertama di Literature Club! Kamu masih malu-malu, dia juga. Kalian kenalan pelan-pelan.",
2: "Hari ke-2. Dia mulai inget nama kamu! Dia senyum pas kamu dateng. Progress!",
3: "Hari ke-3. Kalian mulai ngobrol lebih lama. Dia cerita tentang hobinya.",
4: "Hari ke-4. KENCAN PERTAMA! Kalian jalan bareng pulang sekolah, beli jajan!",
5: "Hari ke-5. Dia mulai curhat masalah pribadinya ke kamu. Dia percaya kamu!",
6: "Hari ke-6. Ada cowok/cewek lain yang deketin dia. Dia keliatan risih, ngelirik kamu...",
7: "Hari ke-7. Dia CEMBURU! Dia nanya 'Kamu deket sama siapa aja sih akhir-akhir ini?'",
8: "Hari ke-8. Dia mulai kasih kode-kode. Sering banget nge-chat kamu malem-malem!",
9: "Hari ke-9. BESOK FESTIVAL! Dia gugup banget. Dia bilang ada yang mau dia omongin besok!",
10: "Hari ke-10. FESTIVAL SEKOLAH! Panggung, lampu, semua orang... Dan dia nungguin kamu di atap sekolah...",
}
def get_dating_day(uid):
    u = U(uid)
    start = u.get("dating_start","")
    if not start:
        return 1
    try:
        d0 = date.fromisoformat(start)
        diff = (date.today() - d0).days + 1
        if diff < 1:
            diff = 1
        if diff > 10:
            diff = 10
        return diff
    except:
        return 1

def dating_embed(uid):
    u = U(uid)
    char_key = u.get("dating_char","sari")
    c = DATING_CHARS.get(char_key, DATING_CHARS["sari"])
    day = get_dating_day(uid)
    aff = u.get("dating_aff",20)
    story = DATING_STORY.get(day, "")
    e = discord.Embed(title=f"{c['name']} - Day {day}/10 - Literature Club", description=f"{story}\n\n{c['greet'] if day==1 else 'Dia seneng kamu dateng lagi hari ini!'}\n\nMau ngapain hari ini? (Besok baru bisa lanjut ke Day berikutnya!)", color=c["color"])
    e.add_field(name="💕 Affection", value=f"{aff}/100 {'❤️'*(aff//20)}", inline=False)
    e.add_field(name="📅 Day", value=f"{day}/10 - Real Time! Hari ini = Day {day}", inline=True)
    e.add_field(name="📆 Mulai", value=u.get("dating_start","-"), inline=True)
    e.set_footer(text=f"{c['type']} | Cuma kamu yang bisa klik! | Besok balik lagi ya!")
    return e

class DatingView(discord.ui.View):
    def __init__(self, uid):
        super().__init__(timeout=180)
        self.uid = uid
    async def interaction_check(self, i: discord.Interaction):
        if i.user.id != self.uid:
            await i.response.send_message("❌ Ini dating orang lain! Ketik /dating buat dating kamu sendiri!", ephemeral=True)
            return False
        return True
    @discord.ui.button(label="💬 Ngobrol", style=discord.ButtonStyle.primary)
    async def chat_btn(self, i, b):
        u = U(self.uid)
        char = u.get("dating_char","sari")
        chats = {
        "sari": [("Kamu suka kue apa?", 8, "Sari: 'Aku suka SEMUA kue! Apalagi kalo kamu yang beliin! Ehehe~ 🍰'"), ("Kamu kenapa suka senyum terus?", 6, "Sari: 'Karena kalo aku senyum, kamu ikut senyum kan? Hehe~'"), ("Besok festival, kamu deg-degan ga?", 10, "Sari: 'DEG-DEGAN BANGET! Tapi kalo ada kamu, aku berani! 💕'")],
        "nina": [("Cupcake kamu enak!", 10, "Nina: 'H-hah?! B-beneran?! ...M-makasih. Besok aku bikinin lagi deh. JANGAN BILANG SIAPA-SIAPA! 😤'"), ("Kamu suka manga apa?", 8, "Nina: 'Kamu baca manga juga?! KITA JODOH! Eh- maksudnya... kita bisa tukeran manga...'"), ("Kamu cemburu ya kemarin?", 12, "Nina: 'A-APA?! C-CEMBURU?! E-enggak! Cuma... aku ga suka kamu deket-deket sama yang lain aja... 😤💕'")],
        "yuki": [("Buku yang kamu baca tentang apa?", 10, "Yuki: 'Tentang... perasaan yang susah diungkapin. Kayak... perasaan aku ke kamu... eh... 📖'"), ("Mau minum teh bareng?", 8, "Yuki: 'Boleh... Aku seduhin yang paling enak. Duduk sini, deket aku... 🍵'"), ("Kamu nungguin aku ya?", 12, "Yuki: '...Iya. Tiap hari aku nungguin kamu dateng ke club. Kamu... jangan berhenti dateng ya... 🥺'")],
        }
        q, pts, resp = random.choice(chats.get(char, chats["sari"]))
        u["dating_aff"] = min(100, u.get("dating_aff",20)+pts)
        save()
        day = get_dating_day(self.uid)
        e = discord.Embed(title=f"{DATING_CHARS[char]['name']} - Day {day}/10", description=f"Kamu: '{q}'\n\n{resp}\n\n**+{pts} Affection!**\n\nBalik lagi besok buat Day {min(10,day+1)}!", color=DATING_CHARS[char]["color"])
        e.add_field(name="💕 Affection", value=f"{u['dating_aff']}/100", inline=False)
        await i.response.edit_message(embed=e, view=self)
    @discord.ui.button(label="🎁 Kasih Hadiah (20 koin)", style=discord.ButtonStyle.success)
    async def gift_btn(self, i, b):
        u = U(self.uid)
        char = u.get("dating_char","sari")
        if u["coin"] < 20:
            await i.response.send_message("Koin kurang! Butuh 20 koin! /daily dulu!", ephemeral=True)
            return
        u["coin"] -= 20
        gifts = {"sari": ("🍰 Kue", 12, "Sari: 'KYAAAA KUEEE! KAMU TAU AJA AKU LAPER! Kamu terbaik!! 💕💕'"),"nina": ("🧁 Cupcake", 12, "Nina: 'Hmp! Cupcake ini... lumayan lah. Tapi punyaku lebih enak! ...Makasih ya. 😤💕'"),"yuki": ("📖 Novel", 12, "Yuki: 'Novel ini... yang aku cari dari kemaren. Kamu... merhatiin aku ya... Makasih... 🥺📖'")}
        name, pts, resp = gifts.get(char, gifts["sari"])
        u["dating_aff"] = min(100, u.get("dating_aff",20)+pts)
        save()
        day = get_dating_day(self.uid)
        e = discord.Embed(title=f"{DATING_CHARS[char]['name']} - Day {day}/10", description=f"Kamu kasih {name}!\n\n{resp}\n\n**+{pts} Affection! -20 koin**", color=DATING_CHARS[char]["color"])
        e.add_field(name="💕 Affection", value=f"{u['dating_aff']}/100", inline=False)
        await i.response.edit_message(embed=e, view=self)
    @discord.ui.button(label="✍️ Tulis Puisi", style=discord.ButtonStyle.secondary)
    async def poem_btn(self, i, b):
        u = U(self.uid)
        char = u.get("dating_char","sari")
        words = {"sari": ["senyum","matahari","kue","pelangi"],"nina": ["manga","cupcake","imut","galak"],"yuki": ["hujan","buku","teh","sunyi"]}
        good = random.choice(words.get(char, words["sari"]))
        bad = random.choice(["darah","hantu","hutang","macet"])
        opts = [good, bad]
        random.shuffle(opts)
        view = PoemView(self.uid, char, good, opts)
        await i.response.send_message(f"✍️ **Tulis Puisi!** Pilih kata yang {DATING_CHARS[char]['name']} suka!", view=view, ephemeral=True)
    @discord.ui.button(label="💍 CONFESS / LIHAT ENDING (Day 10)", style=discord.ButtonStyle.danger)
    async def ending_btn(self, i, b):
        u = U(self.uid)
        char = u.get("dating_char","sari")
        day = get_dating_day(self.uid)
        if day < 10:
            await i.response.send_message(f"Belum Day 10! Sekarang masih Day {day}/10. Balik lagi tiap hari ya! Besok = Day {day+1}!", ephemeral=True)
            return
        aff = u.get("dating_aff",20)
        c = DATING_CHARS[char]
        if aff >= 80:
            u["partner"] = c["name"]
            u["coin"] += 500
            u["dating_done"] = True
            save()
            ending = f"🎉 **TRUE GOOD ENDING - Day 10!**\n\nDi atap sekolah, di bawah kembang api festival...\n\n{c['name']}: 'Aku... udah nunggu 10 hari buat ngomong ini. Aku suka sama kamu. Bukan sebagai temen club, tapi... lebih. Mau... jadi pacarku? 🥺💕'\n\nKamu resmi JADIAN! +500 koin! Partner: {c['name']}!"
        elif aff >= 50:
            ending = f"💛 **NORMAL ENDING - Day 10!**\n\n{c['name']}: 'Makasih udah nemenin aku 10 hari di club. Kita... temenan deket ya? Aku seneng banget punya temen kayak kamu. Ehehe~'\n\nKamu dapet sahabat terbaik! Coba lagi dari awal buat Good Ending, kasih hadiah tiap hari!"
        else:
            ending = f"💔 **BAD ENDING - Day 10...**\n\n{c['name']}: 'Hmm... kayaknya kita kurang cocok ya. Tapi makasih udah mampir 10 hari...'\n\nCoba lagi! Ngobrol + Hadiah tiap hari biar Affection naik!"
        await i.response.edit_message(embed=discord.Embed(title="📖 ENDING - Day 10 - Literature Club", description=ending, color=0xff6b9d), view=None)
        self.stop()
    @discord.ui.button(label="🔄 Reset Dating", style=discord.ButtonStyle.secondary)
    async def reset_btn(self, i, b):
        u = U(self.uid)
        u["dating_char"] = None
        u["dating_start"] = ""
        u["dating_aff"] = 20
        u["dating_done"] = False
        save()
        await i.response.send_message("Dating di-reset! Ketik /dating lagi buat mulai dari Day 1!", ephemeral=True)
        self.stop()

class PoemView(discord.ui.View):
    def __init__(self, uid, char, good, opts):
        super().__init__(timeout=60)
        self.uid = uid
        self.char = char
        self.good = good
        for o in opts:
            btn = discord.ui.Button(label=o, style=discord.ButtonStyle.primary)
            async def cb(i, b=btn):
                if i.user.id != self.uid:
                    await i.response.send_message("Bukan puisimu!", ephemeral=True)
                    return
                if b.label == self.good:
                    u = U(self.uid)
                    u["dating_aff"] = min(100, u.get("dating_aff",20)+10)
                    save()
                    await i.response.send_message(f"✍️ {DATING_CHARS[self.char]['name']} suka puisimu! **+10 Affection!**", ephemeral=True)
                else:
                    await i.response.send_message(f"✍️ Hmm... kata '{b.label}' kurang dia suka. Coba lagi nanti!", ephemeral=True)
                self.stop()
            btn.callback = cb
            self.add_item(btn)

@bot.tree.command(name="dating", description="Dating Sim DDLC Day 10 Real-Time!")
async def dating_cmd(i: discord.Interaction):
    u = U(i.user.id)
    if not u["started"]:
        await i.response.send_message(T(i.user.id, "need_start"), ephemeral=True)
        return
    if "dating" not in u["modes"]:
        await i.response.send_message("Kamu ga pilih Dating Sim pas /start! 😭", ephemeral=True)
        return
    if u.get("dating_char"):
        e = dating_embed(i.user.id)
        await i.response.send_message(embed=e, view=DatingView(i.user.id), ephemeral=True)
        return
    view = discord.ui.View(timeout=120)
    for key, c in DATING_CHARS.items():
        btn = discord.ui.Button(label=f"{c['name']} - {c['type']}", style=discord.ButtonStyle.secondary)
        async def cb(inter, b=btn, k=key):
            if inter.user.id != i.user.id:
                await inter.response.send_message("Bukan pilihanmu!", ephemeral=True)
                return
            u2 = U(inter.user.id)
            u2["dating_char"] = k
            u2["dating_start"] = today_str()
            u2["dating_aff"] = 20
            u2["dating_done"] = False
            save()
            e = dating_embed(inter.user.id)
            await inter.response.edit_message(embed=e, view=DatingView(inter.user.id))
        btn.callback = cb
        view.add_item(btn)
    e = discord.Embed(title="💕 DATING SIM - Literature Club - DAY 10 REAL TIME!", description="Pilih siapa yang mau kamu deketin!\n\n☀️ **Sari** - Ceria, suka kue\n😤 **Nina** - Tsundere, suka manga\n📚 **Yuki** - Tenang, suka buku\n\n**ATURAN BARU:**\n📅 Hari ini di dunia nyata = Day 1 di bot\n📅 Besok = Day 2, dst sampe Day 10!\n💍 Day 10 baru bisa Confess!\n💕 Kasih hadiah + ngobrol tiap hari biar Affection naik!", color=0xff6b9d)
    await i.response.send_message(embed=e, view=view, ephemeral=True)

@bot.tree.command(name="vote", description="Vote bot di top.gg buat potion!")
async def vote_cmd(i:discord.Interaction):
    await i.response.send_message("Vote bot di top.gg biar bisa beli Potion! Linknya nanti gw kasih (top.gg/bot/ID_BOT) - buat sekarang, admin bisa pake /givevote", ephemeral=True)

@bot.tree.command(name="givevote", description="Admin: kasih vote (buat test)")
async def givevote(i:discord.Interaction, user: discord.Member):
    if not i.user.guild_permissions.administrator:
        return
    U(user.id)["voted"] = True
    save()
    await i.response.send_message(f"{user.mention} udah vote! Bisa beli potion!", ephemeral=True)

bot.run(TOKEN)
