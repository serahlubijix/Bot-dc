import discord, random, time, json, os, requests, re
from discord.ext import commands, tasks
from discord import app_commands
from datetime import datetime, timedelta, date

TOKEN = os.getenv("DISCORD_TOKEN")
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

PREFIXES = {}
def get_prefix(bot, msg):
    if msg.guild:
        g = DB.get("guilds", {}).get(str(msg.guild.id), {})
        return g.get("prefix", "!")
    return "!"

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
        DB["users"][uid] = {"coin":0,"xp":0,"level":1,"started":False,"modes":[],"lang":"id","mode":"energetik","last_daily":0,"last_weekly":0,"last_wheel":0,"last_kerja":0,"last_slot":0,"last_steal":0,"potion_until":0,"voted":False,"last_msg":0,"partner":None,"streak":0,"last_streak_day":"","pet":None,"pet_hunger":100,"pet_happy":100,"dating_char":None,"dating_start":"","dating_aff":0,"dating_aff_today":0,"dating_aff_date":"","dating_done":False,"total_chat":0,"total_gacha_win":0,"total_meme":0,"warns":0}
    u = DB["users"][uid]
    defaults = {"coin":0,"xp":0,"level":1,"started":False,"modes":[],"lang":"id","mode":"energetik","last_daily":0,"last_weekly":0,"last_wheel":0,"last_kerja":0,"last_slot":0,"last_steal":0,"potion_until":0,"voted":False,"last_msg":0,"partner":None,"streak":0,"last_streak_day":"","pet":None,"pet_hunger":100,"pet_happy":100,"dating_char":None,"dating_start":"","dating_aff":0,"dating_aff_today":0,"dating_aff_date":"","dating_done":False,"total_chat":0,"total_gacha_win":0,"total_meme":0,"warns":0}
    for k,v in defaults.items():
        if k not in u:
            u[k] = v
    return u

def G(gid):
    gid = str(gid)
    if gid not in DB["guilds"]:
        DB["guilds"][gid] = {"level_off":False,"prefix":"!","audit_ch":None}
    if "audit_ch" not in DB["guilds"][gid]:
        DB["guilds"][gid]["audit_ch"] = None
    if "prefix" not in DB["guilds"][gid]:
        DB["guilds"][gid]["prefix"] = "!"
    return DB["guilds"][gid]

LANGS = {
"id": {
"need_start":"Kamu belum /mulai! Ketik /mulai dulu ya! ✨",
"start_title":"👋 SELAMAT DATANG DI BOT!",
"start_desc":"Pilih mau pake bot ini buat apa? Bisa pilih lebih dari 1!",
"started":"Kamu udah /mulai! Selamat bermain! 🎉",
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
"need_start":"You haven't /mulai yet! Type /mulai first! ✨",
"start_title":"👋 WELCOME TO THE BOT!",
"start_desc":"What do you want to use this bot for? You can pick more than 1!",
"started":"You already did /mulai! Have fun! 🎉",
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

# ===== FILTER PINTAR =====
BAD_WORDS = [
    "bodoh", "tolol", "goblok", "bego",
    "stupid", "dumb", "idiot",
]
def normalisasi_teks(teks):
    t = teks.lower()
    t = t.replace("0", "o").replace("1", "i").replace("3", "e").replace("4", "a").replace("5", "s").replace("@", "a").replace("$", "s")
    t = re.sub(r'(.)\1{2,}', r'\1', t)
    t = t.replace(" ", "").replace("_", "").replace("-", "")
    return t
def kena_filter(teks):
    normal = normalisasi_teks(teks)
    for w in BAD_WORDS:
        w_normal = normalisasi_teks(w)
        if w_normal and w_normal in normal:
            return True
    return False

async def send_audit(guild, text):
    try:
        g = G(guild.id)
        ch_id = g.get("audit_ch")
        if ch_id:
            ch = guild.get_channel(int(ch_id))
            if ch:
                await ch.send(f"📋 **AUDIT LOG** | {text}")
    except:
        pass
async def do_warn(member, guild, reason, by="Auto-Filter"):
    u = U(member.id)
    u["warns"] = u.get("warns",0) + 1
    save()
    warn_count = u["warns"]
    try:
        await member.send(f"⚠️ **Kamu kena WARN {warn_count}/5 di server {guild.name}!**\nAlasan: {reason}\nJangan diulangi lagi ya! Kalo sampe 5x, kamu bakal di-kick otomatis!")
    except:
        pass
    await send_audit(guild, f"⚠️ {member.mention} kena WARN {warn_count}/5 - Alasan: {reason} - Oleh: {by}")
    if warn_count >= 5:
        try:
            await member.kick(reason="Warn 5x - Auto Kick")
            await send_audit(guild, f"👢 {member.mention} AUTO-KICK karena udah WARN 5x!")
            u["warns"] = 0
            save()
        except:
            pass
    return warn_count

@tasks.loop(minutes=30)
async def presence_loop():
    msgs = ["🔥 BOT HADIR! GAS MAIN! /mulai buat mulai!","✨ HADIR HADIR! Ada yang mau main minigame?","💕 AKU HADIR! /meme /daily /dating GAS!","🎮 HADIR! Bot paling energetik se-Discord!","💰 /kerja /slot /duel GAS CUAN!"]
    try:
        await bot.change_presence(activity=discord.Game(random.choice(msgs)))
    except:
        pass

@bot.event
async def on_ready():
    print(f"LOGIN {bot.user}")
    for gid, gdata in DB.get("guilds", {}).items():
        if gdata.get("prefix"):
            PREFIXES[str(gid)] = gdata["prefix"]
    try:
        await bot.tree.sync()
        print("SYNC OK")
    except Exception as e:
        print(e)
    try:
        presence_loop.start()
    except:
        pass
    await bot.change_presence(activity=discord.Game("🔥 HADIR! Bot paling energetik! Ketik /mulai!"))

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
        kena = kena_filter(msg.content)
        if kena:
            try:
                await msg.delete()
            except:
                pass
            try:
                await msg.channel.send(f"⚠️ {msg.author.mention} Jangan ngomong kasar! Jangan diulangi lagi ya! (Warn +1)", delete_after=10)
            except:
                pass
            await do_warn(msg.author, msg.guild, "Ngomong kasar - auto filter", by="Auto-Filter")
            return
    except:
        pass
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
        u["lang"] = "id"
        u["mode"] = "energetik"
        save()
        await i.response.send_message(style(self.uid, T(self.uid,"started")), ephemeral=False)
        self.stop()

@bot.tree.command(name="mulai", description="Mulai bot Maintanan! Cuma sekali!")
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
    msg = f"✅ Bot SEHAT!\nPing: {int(bot.latency*1000)}ms\nTotal user: {total}\nTanggal: {today_str()}\nVersi: FINAL RESET"
    await i.response.send_message(msg, ephemeral=True)

@bot.tree.command(name="tanya", description="Tanya jawab bot! Jawab normal kayak bot biasa!")
async def tanya(i:discord.Interaction, pertanyaan: str):
    if not need_start_check(i.user.id):
        await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True)
        return
    await i.response.defer()
    q = pertanyaan.lower()
    if "siapa" in q and ("buat" in q or "bikin" in q or "pembuat" in q or "pencipta" in q or "creator" in q):
        ans = "Aku dibuat sama **welp_dodgeit**! Dia yang ngoding aku dari nol sampe jadi kayak gini. Keren kan?"
    elif "hobi" in q or "suka apa" in q:
        ans = "Hobi aku? Ngobrol sama kalian, main minigame, sama bagi-bagi meme! Kalo kamu hobinya apa?"
    elif "nama" in q and "kamu" in q:
        ans = "Namaku **Maintanan**! Panggil aja Maintanan. Nama kamu siapa?"
    elif "apa kabar" in q or "gimana kabar" in q:
        ans = "Aku baik-baik aja! Lagi semangat nih. Kamu gimana kabarnya?"
    elif "suka" in q and ("aku" in q or "saya" in q):
        ans = "Haha, kamu nanya gitu... Aku suka ngobrol sama kamu kok, makanya kamu sering-sering main ke sini ya!"
    elif "umur" in q or "usia" in q:
        ans = "Umurku baru beberapa hari, masih bayi bot! Tapi aku belajar cepet kok!"
    elif "pacar" in q or "jomblo" in q:
        ans = "Aku masih jomblo nih, fokus kerja dulu. Kalo mau, main /dating aja, ada Sari, Nina, sama Yuki!"
    elif "makan" in q or "lapar" in q:
        ans = "Aku ga bisa makan, aku kan bot. Tapi kalo kamu lapar, makan dulu gih, jangan telat makan!"
    elif "sayang" in q or "cinta" in q:
        ans = "Aduh... kamu bikin aku salting. Kita temenan deket dulu ya, pelan-pelan aja."
    elif "kenapa" in q or "mengapa" in q:
        ans = "Hmm, pertanyaan bagus. Menurutku sih karena semua hal ada alasannya, cuma kadang kita belum tau aja. Kamu mikir gimana?"
    elif "kapan" in q:
        ans = "Kapan ya... Kalo yang itu, coba aja dulu, jangan ditunda-tunda. Gas pelan-pelan aja!"
    elif "halo" in q or "hai" in q or "hello" in q:
        ans = "Halo! Ada yang bisa aku bantu? Coba tanya apa aja, atau main /meme, /dating, /minigame!"
    else:
        umum = [
            f"Menurutku, '{pertanyaan}' itu tergantung sih. Kalo dari sudut pandang aku, itu hal yang wajar kok.",
            f"Hmm, '{pertanyaan}'... Aku rasa itu ide yang bagus, asal kamu yakin dan udah mikirin baik-baik.",
            f"Jujur ya, soal '{pertanyaan}', aku sendiri masih belajar. Tapi kalo kamu mau, kita bisa bahas bareng!",
            f"'{pertanyaan}'? Itu pertanyaan yang dalem. Coba kamu ceritain dulu, kenapa kamu nanya itu?",
            f"Aku ngerti maksud kamu soal '{pertanyaan}'. Kadang emang bikin bingung ya. Santai aja, pelan-pelan.",
        ]
        ans = random.choice(umum)
    await i.followup.send(ans)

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
    e.add_field(name="⚠️ Warn", value=f"{u.get('warns',0)}/5", inline=True)
    e.add_field(name="💕 Dating", value=f"{u.get('dating_char') or '-'} Day {get_dating_day(i.user.id)}/10" if u.get("dating_char") else "Belum dating", inline=True)
    try:
        e.set_thumbnail(url=i.user.display_avatar.url if i.user.display_avatar else None)
    except:
        pass
    await i.response.send_message(embed=e)

@bot.tree.command(name="level", description="Cek level kamu!")
async def level_cmd(i:discord.Interaction):
    if not need_start_check(i.user.id):
        await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True)
        return
    u = U(i.user.id)
    e = discord.Embed(title=f"📊 {T(i.user.id,'level')}", description=f"**Lv {u['level']}**\nXP: {u['xp']}/{need_xp(u['level'])}\n💰 {u['coin']} koin\n🔥 Streak: {u.get('streak',0)} hari\n💕 Partner: {u.get('partner') or 'Belum ada'}\n⚠️ Warn: {u.get('warns',0)}/5", color=0x00ff88)
    await i.response.send_message(embed=e)

@bot.tree.command(name="balance", description="Cek koin!")
async def bal(i:discord.Interaction):
    if not need_start_check(i.user.id):
        await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True)
        return
    u = U(i.user.id)
    txt = f"💰 {T(i.user.id,'balance')}: **{u['coin']}** koin!"
    await i.response.send_message(style(i.user.id, txt))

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

@bot.tree.command(name="pet", description="Pelihara hewan!")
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
@bot.tree.command(name="meme", description="Meme random! Ga ada region lock!")
@app_commands.choices(kategori=[app_commands.Choice(name=x, value=x) for x in ["random","absurd","cringe","dark","wholesome","indonesia"]])
async def meme(i:discord.Interaction, kategori: str="random", jumlah: int=1):
    if not need_start_check(i.user.id):
        await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True)
        return
    await i.response.defer()
    jumlah = max(1,min(jumlah,5))
    MEME_ID = [
        ("Pas guru bilang 'yang ngobrol saya kasih nilai jelek' - langsung hening sekelas", "https://i.imgur.com/8Qm8J0L.jpeg"),
        ("Ketika emak bilang 'cuma bentar' tapi udah 3 jam di pasar", "https://i.imgur.com/3tG7r5e.jpeg"),
        ("Temen: pinjem 100k, besok ganti. Besoknya: pura-pura lupa", "https://i.imgur.com/5x6Q2Z9.jpeg"),
        ("Guru: siapa yang belum ngumpulin tugas? *seluruh kelas nunduk*", "https://i.imgur.com/9w2Kj1p.jpeg"),
        ("Pas lagi asik main HP, tiba-tiba lowbat 1% - panik!", "https://i.imgur.com/2v8X4nQ.jpeg"),
        ("Anak kos akhir bulan: makan mie + nasi + kerupuk = mewah", "https://i.imgur.com/6n2S8vB.jpeg"),
    ]
    out = []
    seen = set()
    if kategori == "indonesia":
        picks = random.sample(MEME_ID, min(jumlah, len(MEME_ID)))
        for idx,(title,url) in enumerate(picks):
            out.append(f"**{idx+1}. INDONESIA | {kategori.upper()}**\n{title}\n{url}")
    else:
        for _ in range(jumlah):
            if random.random() < 0.5:
                t,u2 = random.choice(MEME_ID)
                if u2 not in seen:
                    seen.add(u2)
                    out.append(f"**{len(out)+1}. INDONESIA | {kategori.upper()}**\n{t}\n{u2}")
                    continue
            url = None
            title = ""
            pool = MEME_CAT.get(kategori, MEME_CAT["random"])
            for coba in pool+["memes"]:
                try:
                    r = requests.get(f"https://meme-api.com/gimme/{coba}", timeout=10).json()
                    if r.get("url") and r.get("url") not in seen:
                        url = r.get("url")
                        title = r.get("title","")
                        seen.add(url)
                        break
                except: continue
            if url:
                out.append(f"**{len(out)+1}. GLOBAL | {kategori.upper()}**\n{title}\n{url}")
    U(i.user.id)["total_meme"] = U(i.user.id).get("total_meme",0)+jumlah
    save()
    await i.followup.send(f"😂 **MEME - {kategori.upper()} (NO REGION LOCK!)**\n\n"+"\n\n".join(out))

@bot.tree.command(name="search", description="Cari foto di Google! Pilih gaya fotonya!")
@app_commands.choices(gaya=[app_commands.Choice(name="📷 Real / Asli", value="real"), app_commands.Choice(name="🎌 Anime", value="anime"), app_commands.Choice(name="✨ Aesthetic", value="aesthetic"), app_commands.Choice(name="😂 Lucu", value="lucu"), app_commands.Choice(name="🌑 Dark / Gelap", value="dark"), app_commands.Choice(name="🧊 3D / Render", value="3d"), app_commands.Choice(name="🎨 Lukisan / Art", value="art")])
async def search_cmd(i:discord.Interaction, cari: str, gaya: str="real", jumlah: int=3):
    if not need_start_check(i.user.id):
        await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True)
        return
    await i.response.defer()
    jumlah = max(1,min(jumlah,5))
    gaya_map = {"real":cari,"anime":f"{cari} anime","aesthetic":f"{cari} aesthetic","lucu":f"{cari} funny cute","dark":f"{cari} dark moody","3d":f"{cari} 3d render","art":f"{cari} art painting"}
    query = gaya_map.get(gaya, cari)
    out = []
    seen = set()
    try:
        r = requests.get(f"https://api.openverse.org/v1/images/?q={query}&page_size={jumlah*2}", timeout=15).json()
        results = r.get("results", [])
        for item in results:
            img = item.get("url")
            title = item.get("title") or cari
            if img and img not in seen:
                seen.add(img)
                out.append(f"**{len(out)+1}. {query.upper()} | {gaya.upper()}**\n{str(title)[:80]}\n{img}")
            if len(out) >= jumlah:
                break
    except:
        pass
    if not out:
        for k in range(jumlah):
            out.append(f"**{k+1}. {query.upper()} | {gaya.upper()}**\nFoto {cari} - gaya {gaya}\nhttps://picsum.photos/seed/{query.replace(' ','')}{k}/800/600")
    await i.followup.send(f"🔍 **HASIL CARI: '{cari}' - Gaya: {gaya.upper()}**\n\n"+"\n\n".join(out))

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
    await i.response.send_message(f"Prefix diganti ke `{prefix}`! Slash tetep `/` ya! Prefix teks: `{prefix}ping`, `{prefix}daily`!")

@bot.tree.command(name="info", description="Info bot!")
async def info_cmd(i:discord.Interaction):
    rel = (datetime.now()-timedelta(days=1)).strftime("%d %B %Y")
    e = discord.Embed(title=T(i.user.id,"info_title"), description=f"**Release Date:** {rel}\n**Pembuat:** welp_dodgeit\n**Versi:** FINAL RESET - /mulai + Filter Pintar + Anti Lag\n**Mode:** Energetik / Tsundere / DereDere / Cool\n**Bahasa:** Indonesia + English\n**Fitur:** Level, Shop, Gacha, Roda, Minigame, Dating Sim Day 10 Di Kelas 0/200, Meme No Lock, Search Foto, Kerja, Slot, Duel, Pet, Trivia, Moderasi, Audit Log, dll!", color=0x7289da)
    await i.response.send_message(embed=e)

# ===== MODERASI COMMANDS =====
@bot.tree.command(name="setaudit", description="Admin: set channel audit log!")
async def setaudit(i:discord.Interaction, channel: discord.TextChannel):
    if not i.user.guild_permissions.administrator:
        await i.response.send_message("Cuma admin!", ephemeral=True)
        return
    G(i.guild.id)["audit_ch"] = str(channel.id)
    save()
    await i.response.send_message(f"✅ Audit log di-set ke {channel.mention}! Semua warn/kick/ban bakal ke-log di sana!")
    await send_audit(i.guild, f"Audit log di-set ke {channel.mention} oleh {i.user.mention}")

@bot.tree.command(name="warn", description="Admin: kasih warn! 5x auto-kick!")
async def warn_cmd(i:discord.Interaction, user: discord.Member, alasan: str="Melanggar rules"):
    if not i.user.guild_permissions.moderate_members:
        await i.response.send_message("Cuma moderator / admin!", ephemeral=True)
        return
    if user.id == i.user.id:
        await i.response.send_message("Ga bisa warn diri sendiri!", ephemeral=True)
        return
    count = await do_warn(user, i.guild, alasan, by=i.user.mention)
    await i.response.send_message(f"⚠️ {user.mention} kena WARN {count}/5! Alasan: {alasan}")

@bot.tree.command(name="warns", description="Cek berapa warn seseorang!")
async def warns_cmd(i:discord.Interaction, user: discord.Member):
    w = U(user.id).get("warns",0)
    await i.response.send_message(f"⚠️ {user.mention} punya **{w}/5** warn! {5-w} lagi menuju kick!")

@bot.tree.command(name="unwarn", description="Admin: hapus warn seseorang!")
async def unwarn_cmd(i:discord.Interaction, user: discord.Member):
    if not i.user.guild_permissions.moderate_members:
        await i.response.send_message("Cuma moderator / admin!", ephemeral=True)
        return
    U(user.id)["warns"] = 0
    save()
    await i.response.send_message(f"✅ Warn {user.mention} di-reset jadi 0!")
    await send_audit(i.guild, f"✅ Warn {user.mention} di-reset oleh {i.user.mention}")

@bot.tree.command(name="kick", description="Admin: kick member!")
async def kick_cmd(i:discord.Interaction, user: discord.Member, alasan: str="Melanggar rules"):
    if not i.user.guild_permissions.kick_members:
        await i.response.send_message("Cuma admin / yang bisa kick!", ephemeral=True)
        return
    try:
        await user.send(f"Kamu di-kick dari {i.guild.name}! Alasan: {alasan}")
    except:
        pass
    await user.kick(reason=alasan)
    await i.response.send_message(f"👢 {user.mention} di-kick! Alasan: {alasan}")
    await send_audit(i.guild, f"👢 {user.mention} di-KICK oleh {i.user.mention} - Alasan: {alasan}")

@bot.tree.command(name="ban", description="Admin: ban member!")
async def ban_cmd(i:discord.Interaction, user: discord.Member, alasan: str="Melanggar rules"):
    if not i.user.guild_permissions.ban_members:
        await i.response.send_message("Cuma admin / yang bisa ban!", ephemeral=True)
        return
    try:
        await user.send(f"Kamu di-ban dari {i.guild.name}! Alasan: {alasan}")
    except:
        pass
    await user.ban(reason=alasan)
    await i.response.send_message(f"🔨 {user.mention} di-BAN! Alasan: {alasan}")
    await send_audit(i.guild, f"🔨 {user.mention} di-BAN oleh {i.user.mention} - Alasan: {alasan}")

@bot.tree.command(name="unban", description="Admin: unban member!")
async def unban_cmd(i:discord.Interaction, user_id: str):
    if not i.user.guild_permissions.ban_members:
        await i.response.send_message("Cuma admin!", ephemeral=True)
        return
    try:
        user = await bot.fetch_user(int(user_id))
        await i.guild.unban(user)
        await i.response.send_message(f"✅ {user.mention} di-unban!")
        await send_audit(i.guild, f"✅ {user.mention} di-UNBAN oleh {i.user.mention}")
    except:
        await i.response.send_message("User ID ga ketemu / belum di-ban!", ephemeral=True)

@bot.tree.command(name="timeout", description="Admin: timeout member (menit)!")
async def timeout_cmd(i:discord.Interaction, user: discord.Member, menit: int=10, alasan: str="Timeout"):
    if not i.user.guild_permissions.moderate_members:
        await i.response.send_message("Cuma moderator / admin!", ephemeral=True)
        return
    try:
        await user.timeout(timedelta(minutes=menit), reason=alasan)
        await i.response.send_message(f"⏰ {user.mention} di-timeout {menit} menit! Alasan: {alasan}")
        await send_audit(i.guild, f"⏰ {user.mention} di-TIMEOUT {menit} menit oleh {i.user.mention} - {alasan}")
    except:
        await i.response.send_message("Gagal timeout! Cek role bot, harus di atas role member!", ephemeral=True)

@bot.tree.command(name="untimeout", description="Admin: lepas timeout!")
async def untimeout_cmd(i:discord.Interaction, user: discord.Member):
    if not i.user.guild_permissions.moderate_members:
        await i.response.send_message("Cuma moderator / admin!", ephemeral=True)
        return
    try:
        await user.timeout(None)
        await i.response.send_message(f"✅ Timeout {user.mention} dilepas!")
        await send_audit(i.guild, f"✅ Timeout {user.mention} dilepas oleh {i.user.mention}")
    except:
        await i.response.send_message("Gagal!", ephemeral=True)

@bot.tree.command(name="audit", description="Lihat audit log - everyone can see!")
async def audit_cmd(i:discord.Interaction):
    try:
        logs = []
        async for e in i.guild.audit_logs(limit=10):
            logs.append(f"- {e.user} -> {e.action} | {e.target} | {e.created_at.strftime('%d/%m %H:%M')}")
        txt = "\n".join(logs) or "Kosong!"
        await i.response.send_message(f"📋 **AUDIT LOG SERVER (10 terakhir):**\n{txt}\n\nKalo mau log warn/kick/ban bot, set dulu /setaudit #channel!")
    except:
        await i.response.send_message("Gagal ambil audit log Discord! Cek permission bot!")

# ===== DATING DDLC DAY 10 - DI KELAS - 0/200 - MAX +20/HARI =====
DATING_CHARS = {
"sari": {"name":"Sari","type":"☀️ Cheerful","color":0xff9ecb,"desc":"Ceria, suka kue","greet":"Halo halo!! Kamu dateng! Aku udah nungguin dari tadi lho! Ehehe~ 💕"},
"nina": {"name":"Nina","type":"😤 Tsundere","color":0xff6b6b,"desc":"Galak di luar, soft di dalam. Suka manga & cupcake.","greet":"H-hah?! K-kamu ngapain kesini?! ...Duduk gih, aku udah bikin cupcake kok. Bukan buat kamu ya! 😤🧁"},
"yuki": {"name":"Yuki","type":"📚 Bookish","color":0xa78bfa,"desc":"Tenang, suka buku & teh.","greet":"...Ah, kamu. Maaf, aku lagi baca... Tapi... boleh duduk di sebelahku? 📖🍵"},
}
DATING_STORY = {
1: "Hari pertama Di Kelas! Kamu masih malu-malu, dia juga. Kalian kenalan pelan-pelan, duduk sebangku.",
2: "Hari ke-2 Di Kelas. Dia mulai inget nama kamu! Dia senyum pas kamu dateng. Progress!",
3: "Hari ke-3 Di Kelas. Kalian mulai ngobrol lebih lama pas istirahat. Dia cerita tentang hobinya.",
4: "Hari ke-4 Di Kelas. PULANG BARENG! Kalian jalan bareng pulang sekolah, beli jajan di kantin!",
5: "Hari ke-5 Di Kelas. Dia mulai curhat masalah pribadinya ke kamu pas jam kosong. Dia percaya kamu!",
6: "Hari ke-6 Di Kelas. Ada cowok/cewek lain yang deketin dia. Dia keliatan risih, ngelirik kamu...",
7: "Hari ke-7 Di Kelas. Dia CEMBURU! Dia nanya 'Kamu deket sama siapa aja sih akhir-akhir ini?'",
8: "Hari ke-8 Di Kelas. Dia mulai kasih kode-kode. Sering banget nge-chat kamu malem-malem!",
9: "Hari ke-9 Di Kelas. BESOK PENSI! Dia gugup banget. Dia bilang ada yang mau dia omongin besok!",
10: "Hari ke-10 Di Kelas. PENSI SEKOLAH! Panggung, lampu, semua orang... Dan dia nungguin kamu di belakang kelas...",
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

def add_aff(uid, pts):
    u = U(uid)
    today = today_str()
    if u.get("dating_aff_date") != today:
        u["dating_aff_date"] = today
        u["dating_aff_today"] = 0
    sisa = 20 - u.get("dating_aff_today",0)
    if sisa <= 0:
        return 0, 0
    dapat = min(pts, sisa)
    u["dating_aff_today"] = u.get("dating_aff_today",0) + dapat
    u["dating_aff"] = min(200, u.get("dating_aff",0) + dapat)
    save()
    return dapat, sisa - dapat

def dating_embed(uid):
    u = U(uid)
    char_key = u.get("dating_char","sari")
    c = DATING_CHARS.get(char_key, DATING_CHARS["sari"])
    day = get_dating_day(uid)
    aff = u.get("dating_aff",0)
    today = today_str()
    if u.get("dating_aff_date") != today:
        today_aff = 0
    else:
        today_aff = u.get("dating_aff_today",0)
    story = DATING_STORY.get(day, "")
    e = discord.Embed(title=f"{c['name']} - Day {day}/10 - Di Kelas", description=f"{story}\n\n{c['greet'] if day==1 else 'Dia seneng kamu dateng lagi hari ini!'}\n\nMau ngapain hari ini? Besok baru bisa lanjut!", color=c["color"])
    e.add_field(name="💕 Affection", value=f"{aff}/200 {'❤️'*(aff//25)}", inline=False)
    e.add_field(name="📅 Day", value=f"{day}/10 - Real Time!", inline=True)
    e.add_field(name="✨ Hari Ini", value=f"+{today_aff}/20 (max 20/hari)", inline=True)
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
    async def send_aff_msg(self, i, title, desc, pts):
        dapat, sisa = add_aff(self.uid, pts)
        u = U(self.uid)
        char = u.get("dating_char","sari")
        if dapat == 0:
            await i.response.send_message(f"😭 Affection hari ini udah MAX +20! Besok lagi ya! Affection kamu sekarang **{u.get('dating_aff',0)}/200**", ephemeral=True)
            return
        e = discord.Embed(title=f"{DATING_CHARS[char]['name']} - {title}", description=f"{desc}\n\n**+{dapat} Affection!** (Hari ini +{u.get('dating_aff_today',0)}/20)\nSisa hari ini: +{sisa}", color=DATING_CHARS[char]["color"])
        e.add_field(name="💕 Affection", value=f"{u.get('dating_aff',0)}/200", inline=False)
        try:
            await i.response.edit_message(embed=e, view=self)
        except:
            await i.response.send_message(embed=e, ephemeral=True)
    @discord.ui.button(label="💬 Ngobrol", style=discord.ButtonStyle.primary)
    async def chat_btn(self, i, b):
        u = U(self.uid)
        char = u.get("dating_char","sari")
        chats = {
        "sari": [("Kamu suka kue apa?", 6, "Sari: 'Aku suka SEMUA kue! Apalagi kalo kamu yang beliin! Ehehe~ 🍰'"), ("Kamu kenapa suka senyum terus?", 5, "Sari: 'Karena kalo aku senyum, kamu ikut senyum kan? Hehe~'")],
        "nina": [("Cupcake kamu enak!", 7, "Nina: 'H-hah?! B-beneran?! ...M-makasih. Besok aku bikinin lagi deh! 😤'"), ("Kamu suka manga apa?", 6, "Nina: 'Kamu baca manga juga?! KITA JODOH! Eh- maksudnya... kita bisa tukeran manga...'")],
        "yuki": [("Buku yang kamu baca tentang apa?", 7, "Yuki: 'Tentang... perasaan yang susah diungkapin. Kayak... perasaan aku ke kamu... eh... 📖'"), ("Mau minum teh bareng?", 6, "Yuki: 'Boleh... Aku seduhin yang paling enak. Duduk sini, deket aku... 🍵'")],
        }
        q, pts, resp = random.choice(chats.get(char, chats["sari"]))
        await self.send_aff_msg(i, "Ngobrol Di Kelas", f"Kamu: '{q}'\n\n{resp}", pts)
    @discord.ui.button(label="🎁 Gift (20 koin)", style=discord.ButtonStyle.success)
    async def gift_btn(self, i, b):
        u = U(self.uid)
        char = u.get("dating_char","sari")
        if u["coin"] < 20:
            await i.response.send_message("Koin kurang! Butuh 20 koin! /daily dulu!", ephemeral=True)
            return
        u["coin"] -= 20
        save()
        gifts = {"sari": ("🍰 Kue", 8, "Sari: 'KYAAAA KUEEE! KAMU TAU AJA AKU LAPER! Kamu terbaik!! 💕💕'"),"nina": ("🧁 Cupcake", 8, "Nina: 'Hmp! Cupcake ini... lumayan lah. Tapi punyaku lebih enak! ...Makasih ya. 😤💕'"),"yuki": ("📖 Novel", 8, "Yuki: 'Novel ini... yang aku cari dari kemaren. Kamu... merhatiin aku ya... Makasih... 🥺📖'")}
        name, pts, resp = gifts.get(char, gifts["sari"])
        await self.send_aff_msg(i, "Kasih Hadiah", f"Kamu kasih {name}!\n\n{resp}\n\n-20 koin", pts)
    @discord.ui.button(label="✍️ Puisi", style=discord.ButtonStyle.secondary)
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
    @discord.ui.button(label="🥺 Curhat", style=discord.ButtonStyle.primary)
    async def curhat_btn(self, i, b):
        u = U(self.uid)
        char = u.get("dating_char","sari")
        curhats = {
        "sari": ("Kamu cerita kalo tadi dimarahin guru karena telat", "Sari: 'Ya ampun... sini sini, aku temenin. Kamu ga sendirian kok. Besok kita berangkat bareng ya biar ga telat lagi! 💕'"),
        "nina": ("Kamu cerita kalo lagi capek banget", "Nina: 'H-hah?! C-capek? ...Sini, sandar aja di bahu aku bentar. Jangan bilang siapa-siapa ya! 😤💕'"),
        "yuki": ("Kamu cerita kalo lagi overthinking", "Yuki: 'Aku juga sering gitu... Dengerin ya, kamu ga harus selalu kuat. Kalo capek, cerita aja ke aku... Aku dengerin... 📖'"),
        }
        q, resp = curhats.get(char, curhats["sari"])
        await self.send_aff_msg(i, "Curhat Di Kelas", f"Kamu: '{q}'\n\n{resp}", 7)
    @discord.ui.button(label="🚶 Jalan Bareng", style=discord.ButtonStyle.success)
    async def jalan_btn(self, i, b):
        u = U(self.uid)
        char = u.get("dating_char","sari")
        jalan = {
        "sari": "Kalian jalan ke kantin bareng! Dia beliin kamu es teh, terus kalian ketawa-ketawa sampe bel masuk!",
        "nina": "Kalian jalan ke toko manga bareng! Dia ngajak kamu debat manga favorit sampe lupa waktu pulang!",
        "yuki": "Kalian jalan ke perpus bareng! Dia nunjukin rak buku favoritnya, kalian duduk baca bareng sampe sore...",
        }
        await self.send_aff_msg(i, "Jalan Bareng", jalan.get(char, jalan["sari"]), 6)
    @discord.ui.button(label="📚 Belajar Bareng", style=discord.ButtonStyle.secondary)
    async def belajar_btn(self, i, b):
        u = U(self.uid)
        char = u.get("dating_char","sari")
        belajar = {
        "sari": "Sari ngajarin kamu MTK sambil nyemil kue. Nilai ulangan kamu naik! Dia bangga banget!",
        "nina": "Nina ngajarin kamu dengan galak tapi sabar. 'IH KAMU TUH! GINI LOH CARANYA!' - tapi dia senyum pas kamu bisa!",
        "yuki": "Yuki ngajarin kamu dengan tenang. Suaranya lembut, kamu jadi fokus banget. Kalian belajar sampe perpustakaan tutup!",
        }
        await self.send_aff_msg(i, "Belajar Bareng Di Kelas", belajar.get(char, belajar["sari"]), 6)
    @discord.ui.button(label="😂 Tebak-tebakan", style=discord.ButtonStyle.primary)
    async def tebak_btn(self, i, b):
        tebaks = [("Kenapa kucing takut sama air?", "Karena dia ga bisa berenang... eh, tapi dia bisa kok!"), ("Buah apa yang paling rajin?", "Buah-ya kerja keras!"), ("Kenapa buku selalu tenang?", "Karena dia banyak ilmu, jadi santai!")]
        q, a = random.choice(tebaks)
        await self.send_aff_msg(i, "Tebak-tebakan", f"Kamu: '{q}'\n\nDia ketawa ngakak: '{a}'\n\nKalian ketawa bareng sampe perut sakit!", 5)
    @discord.ui.button(label="📸 Foto Bareng", style=discord.ButtonStyle.secondary)
    async def foto_btn(self, i, b):
        u = U(self.uid)
        char = u.get("dating_char","sari")
        foto = {
        "sari": "Kalian selfie bareng! Sari pose peace ✌️, kamu pose konyol. Fotonya lucu banget, langsung dia jadiin wallpaper!",
        "nina": "Nina malu-malu pas diajak foto. 'I-ih ngapain sih foto-foto...' tapi dia tetep senyum kecil. Fotonya manis banget!",
        "yuki": "Yuki senyum tipis pas foto. 'Foto ini... boleh aku simpan? Buat kenang-kenangan...' - Duh, manis banget!",
        }
        await self.send_aff_msg(i, "Foto Bareng", foto.get(char, foto["sari"]), 5)
    @discord.ui.button(label="💍 CONFESS (Day 10)", style=discord.ButtonStyle.danger)
    async def ending_btn(self, i, b):
        u = U(self.uid)
        char = u.get("dating_char","sari")
        day = get_dating_day(self.uid)
        if day < 10:
            await i.response.send_message(f"Belum Day 10! Sekarang masih Day {day}/10. Balik lagi tiap hari ya! Besok = Day {day+1}!", ephemeral=True)
            return
        aff = u.get("dating_aff",0)
        c = DATING_CHARS[char]
        if aff >= 160:
            u["partner"] = c["name"]
            u["coin"] += 500
            u["dating_done"] = True
            save()
            ending = f"🎉 **TRUE GOOD ENDING - Day 10!**\n\nDi belakang kelas, pas PENSI...\n\n{c['name']}: 'Aku... udah nunggu 10 hari buat ngomong ini. Aku suka sama kamu. Bukan sebagai temen kelas, tapi... lebih. Mau... jadi pacarku? 🥺💕'\n\nKamu resmi JADIAN! +500 koin! Partner: {c['name']}!"
        elif aff >= 100:
            ending = f"💛 **NORMAL ENDING - Day 10!**\n\n{c['name']}: 'Makasih udah nemenin aku 10 hari Di Kelas. Kita... temenan deket ya? Aku seneng banget punya temen kayak kamu. Ehehe~'\n\nKamu dapet sahabat terbaik! Coba lagi dari awal buat Good Ending, main tiap hari!"
        else:
            ending = f"💔 **BAD ENDING - Day 10...**\n\n{c['name']}: 'Hmm... kayaknya kita kurang cocok ya. Tapi makasih udah mampir 10 hari...'\n\nCoba lagi! Main tiap hari, max +20/hari, total harus 160+ buat Good Ending!"
        await i.response.edit_message(embed=discord.Embed(title="📖 ENDING - Day 10 - Di Kelas", description=ending, color=0xff6b9d), view=None)
        self.stop()
    @discord.ui.button(label="🔄 Reset Dating", style=discord.ButtonStyle.secondary)
    async def reset_btn(self, i, b):
        u = U(self.uid)
        u["dating_char"] = None
        u["dating_start"] = ""
        u["dating_aff"] = 0
        u["dating_aff_today"] = 0
        u["dating_aff_date"] = ""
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
                    dapat, sisa = add_aff(self.uid, 6)
                    if dapat == 0:
                        await i.response.send_message("Affection hari ini udah MAX +20! Besok lagi ya!", ephemeral=True)
                    else:
                        await i.response.send_message(f"✍️ {DATING_CHARS[self.char]['name']} suka puisimu! **+{dapat} Affection!**", ephemeral=True)
                else:
                    await i.response.send_message(f"✍️ Hmm... kata '{b.label}' kurang dia suka. Coba lagi nanti!", ephemeral=True)
                self.stop()
            btn.callback = cb
            self.add_item(btn)

@bot.tree.command(name="dating", description="Dating Sim Day 10 Real-Time Di Kelas!")
async def dating_cmd(i: discord.Interaction):
    u = U(i.user.id)
    if not u["started"]:
        await i.response.send_message(T(i.user.id, "need_start"), ephemeral=True)
        return
    if "dating" not in u["modes"]:
        await i.response.send_message("Kamu ga pilih Dating Sim pas /mulai! 😭", ephemeral=True)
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
            u2["dating_aff"] = 0
            u2["dating_aff_today"] = 0
            u2["dating_aff_date"] = today_str()
            u2["dating_done"] = False
            save()
            e = dating_embed(inter.user.id)
            await inter.response.edit_message(embed=e, view=DatingView(inter.user.id))
        btn.callback = cb
        view.add_item(btn)
    e = discord.Embed(title="💕 DATING SIM - Di Kelas - DAY 10 REAL TIME!", description="Pilih siapa yang mau kamu deketin!\n\n☀️ **Sari** - Ceria, suka kue\n😤 **Nina** - Tsundere, suka manga\n📚 **Yuki** - Tenang, suka buku\n\n**ATURAN FINAL:**\n📅 Hari ini = Day 1, Besok = Day 2, sampe Day 10!\n💕 Affection 0/200, MAX +20/hari!\n💍 Day 10 + 160+ Affection = JADIAN!\n🎮 Opsi: Ngobrol, Gift, Puisi, Curhat, Jalan, Belajar, Tebak-tebakan, Foto!", color=0xff6b9d)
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

# ===== PREFIX TEXT COMMANDS =====
@bot.command(name="ping")
async def ping_text(ctx):
    await ctx.send(f"PONG! 🏓 Ping: **{int(bot.latency*1000)}ms**")
@bot.command(name="balance")
async def balance_text(ctx):
    if not need_start_check(ctx.author.id):
        await ctx.send(T(ctx.author.id,"need_start"))
        return
    u = U(ctx.author.id)
    await ctx.send(f"💰 Balance kamu: **{u['coin']}** koin!")
@bot.command(name="daily")
async def daily_text(ctx):
    u = U(ctx.author.id)
    now = time.time()
    if now - u["last_daily"] < 86400:
        h = int((86400 - (now - u["last_daily"])) // 3600)
        await ctx.send(f"Udah claim! Coba lagi dalam {h} jam!")
        return
    n = random.randint(5,30)
    u["coin"] += n
    u["last_daily"] = now
    save()
    await ctx.send(f"Daily claim! Kamu dapet {n} koin! 🎉")
@bot.command(name="level")
async def level_text(ctx):
    u = U(ctx.author.id)
    await ctx.send(f"📊 Lv {u['level']} | XP {u['xp']}/{need_xp(u['level'])} | 💰 {u['coin']} koin")
@bot.command(name="help")
async def help_text(ctx):
    await ctx.send("**HELP - Prefix:** `!ping` `!balance` `!daily` `!level`\n**Slash:** `/mulai /dating /meme /search /tanya /shop /gacha /roda /minigame /kerja /slot /duel /warn /kick /ban /audit` dll!\nPrefix bisa diganti pake `/setprefix`!")

bot.run(TOKEN)
