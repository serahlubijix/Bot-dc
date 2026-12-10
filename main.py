import discord, random, time, json, os, asyncio, requests
from discord.ext import commands, tasks
from discord import app_commands
from datetime import datetime, timedelta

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
except: DB = {"users": {}, "guilds": {}}
def save(): json.dump(DB, open(DB_FILE, "w"))
def U(uid):
    uid=str(uid)
    if uid not in DB["users"]:
        DB["users"][uid] = {"coin":0,"xp":0,"level":1,"started":False,"modes":[],"lang":"id","mode":"energetik","last_daily":0,"last_weekly":0,"last_wheel":0,"potion_until":0,"voted":False,"dating":None,"last_msg":0,"partner":None}
    return DB["users"][uid]
def G(gid):
    gid=str(gid)
    if gid not in DB["guilds"]: DB["guilds"][gid]={"level_off":False,"prefix":"!"}
    return DB["guilds"][gid]

LANGS = {
"id": {
"need_start":"Kamu belum /start! Ketik /start dulu ya! ✨",
"start_title":"👋 SELAMAT DATANG DI BOT!",
"start_desc":"Pilih mau pake bot ini buat apa? Bisa pilih lebih dari 1!",
"started":"Kamu udah /start! Selamat bermain! 🎉",
"balance":"💰 BALANCE","coin":"Koin","level":"Level","xp":"XP","rank":"🏆 RANK",
"daily_ok":"Daily claim! Kamu dapet {n} koin! 🎉 (RNG 5-30)","daily_wait":"Udah claim! Coba lagi dalam {h} jam!",
"weekly_ok":"Weekly! +50 koin! 🔥","weekly_wait":"Udah claim weekly! Coba lagi dalam {d} hari!",
"shop_title":"🛒 EPIC SHOP","shop_desc":"Belanja pake koin! Potion butuh VOTE dulu!",
"buy_ok":"Berhasil beli {item}! 🎉","buy_fail":"Koin kurang! Punya {c}, butuh {p}",
"vote_need":"Potion butuh VOTE dulu! Vote di top.gg ya! (nanti gw kasih linknya)",
"gacha_lose":"Gacha... ZONK! -{n} koin 😭 (80%)","gacha_back":"Gacha... Uang balik! {n} koin (19%)","gacha_win":"GACHA JACKPOT! DOUBLE! +{n} koin!! 🤯 (1%)",
"wheel_win":"JACKPOT RODA! Kamu dapet CUSTOM ROLE! 👑 (3%)","wheel_lose":"Roda berhenti di {n} koin!","wheel_cd":"Roda cooldown! Coba lagi besok!",
"levelup":"LEVEL UP! 🎉 Kamu naik ke Level {l}! Makin susah ya! Butuh {need} XP lagi!",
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
"daily_ok":"Daily claimed! You got {n} coins! 🎉 (RNG 5-30)","daily_wait":"Already claimed! Try again in {h} hours!",
"weekly_ok":"Weekly! +50 coins! 🔥","weekly_wait":"Already claimed weekly! Try again in {d} days!",
"shop_title":"🛒 EPIC SHOP","shop_desc":"Shop with coins! Potion needs VOTE first!",
"buy_ok":"Bought {item}! 🎉","buy_fail":"Not enough coins! You have {c}, need {p}",
"vote_need":"Potion needs VOTE first! Vote on top.gg! (I'll give link later)",
"gacha_lose":"Gacha... LOSE! -{n} coins 😭 (80%)","gacha_back":"Gacha... Money back! {n} coins (19%)","gacha_win":"GACHA JACKPOT! DOUBLE! +{n} coins!! 🤯 (1%)",
"wheel_win":"WHEEL JACKPOT! You got CUSTOM ROLE! 👑 (3%)","wheel_lose":"Wheel landed on {n} coins!","wheel_cd":"Wheel on cooldown! Try again tomorrow!",
"levelup":"LEVEL UP! 🎉 You reached Level {l}! Harder now! Need {need} more XP!",
"meme_title":"😂 MEME","info_title":"ℹ️ BOT INFO","mode_set":"Mode changed to {m}!",
"lang_set":"Bahasa diganti ke Indonesia!","lang_set_en":"Language changed to English!",
"toggle_off":"Level in this server is OFF!","toggle_on":"Level in this server is ON!",
"dating_title":"💕 DATING SIM","minigame_title":"🎮 MINIGAME",
}
}
def T(uid, key, **kw):
    u=U(uid); lang=u.get("lang","id")
    txt=LANGS.get(lang, LANGS["id"]).get(key, key)
    return txt.format(**kw) if kw else txt

MODES = {
"energetik": {"id":"WOOO! GASSS! 🔥🔥 ", "en":"WOOO! LET'S GO! 🔥🔥 "},
"tsundere": {"id":"H-hmph! Bukan karena aku peduli ya! 😤 ", "en":"H-hmph! It's not like I care! 😤 "},
"deredere": {"id":"Ehehe~ Seneng banget ketemu kamu! 💕 ", "en":"Ehehe~ So happy to see you! 💕 "},
"cool": {"id":"...Hm. Oke. 😎 ", "en":"...Hm. Okay. 😎 "},
}
def style(uid, txt):
    u=U(uid); m=u.get("mode","energetik"); lang=u.get("lang","id")
    return MODES.get(m, MODES["energetik"]).get(lang,"")+txt

def need_xp(level): return 100 + (level-1)*80
def add_xp(uid, amount):
    u=U(uid); now=time.time()
    mult=1.2 if now < u.get("potion_until",0) else 1.0
    u["xp"]+=int(amount*mult)
    leveled=False
    while u["xp"]>=need_xp(u["level"]):
        u["xp"]-=need_xp(u["level"]); u["level"]+=1; leveled=True
    save(); return leveled, u["level"]

@tasks.loop(minutes=5)
async def presence_loop():
    msgs=["🔥 BOT HADIR! GAS MAIN! /start buat mulai!","✨ HADIR HADIR! Ada yang mau main minigame?","💕 AKU HADIR! /meme /daily /gacha GAS!","🎮 HADIR! Bot paling energetik se-Discord!"]
    await bot.change_presence(activity=discord.Game(random.choice(msgs)))
@bot.event
async def on_ready():
    print(f"LOGIN {bot.user}")
    try: await bot.tree.sync(); print("SYNC OK")
    except Exception as e: print(e)
    presence_loop.start()
    await bot.change_presence(activity=discord.Game("🔥 HADIR! Bot paling energetik! Ketik /start!"))

@bot.event
async def on_message(msg):
    if msg.author.bot or not msg.guild: return
    u=U(msg.author.id)
    if not u["started"]: return
    g=G(msg.guild.id)
    if g["level_off"]: return
    if time.time()-u.get("last_msg",0)>10:
        u["last_msg"]=time.time()
        leveled, lvl = add_xp(msg.author.id, random.randint(5,15))
        if leveled:
            await msg.channel.send(style(msg.author.id, T(msg.author.id,"levelup",l=lvl,need=need_xp(lvl))))
    await bot.process_commands(msg)

def need_start_check(uid): return U(uid)["started"]

class StartView(discord.ui.View):
    def __init__(self, uid): super().__init__(timeout=120); self.uid=uid; self.picks=set()
    @discord.ui.button(label="💕 Dating Sim", style=discord.ButtonStyle.danger)
    async def b1(self, i:discord.Interaction, b:discord.ui.Button):
        self.picks.add("dating"); await i.response.send_message("💕 Dating Sim dipilih! Bisa tambah lagi!", ephemeral=True)
    @discord.ui.button(label="❓ Tanya Jawab", style=discord.ButtonStyle.primary)
    async def b2(self, i:discord.Interaction, b:discord.ui.Button):
        self.picks.add("tanya"); await i.response.send_message("❓ Tanya Jawab dipilih!", ephemeral=True)
    @discord.ui.button(label="🎮 Minigame", style=discord.ButtonStyle.success)
    async def b3(self, i:discord.Interaction, b:discord.ui.Button):
        self.picks.add("minigame"); await i.response.send_message("🎮 Minigame dipilih!", ephemeral=True)
    @discord.ui.button(label="✅ SELESAI", style=discord.ButtonStyle.secondary)
    async def done(self, i:discord.Interaction, b:discord.ui.Button):
        if not self.picks: await i.response.send_message("Pilih minimal 1 dulu!", ephemeral=True); return
        u=U(self.uid); u["started"]=True; u["modes"]=list(self.picks); save()
        await i.response.send_message(style(self.uid, T(self.uid,"started")), ephemeral=False)
        self.stop()

@bot.tree.command(name="start", description="Mulai bot! Cuma sekali!")
async def start_cmd(i:discord.Interaction):
    u=U(i.user.id)
    if u["started"]: await i.response.send_message(T(i.user.id,"started"), ephemeral=True); return
    e=discord.Embed(title=T(i.user.id,"start_title"), description=T(i.user.id,"start_desc")+"\n\n💕 Dating Sim\n❓ Tanya Jawab\n🎮 Minigame\n\nBisa pilih lebih dari 1!", color=0xff6b9d)
    await i.response.send_message(embed=e, view=StartView(i.user.id), ephemeral=True)

@bot.tree.command(name="ping", description="Cek ping kamu!")
async def ping(i:discord.Interaction):
    start=time.time(); await i.response.defer(); ms=int((time.time()-start)*1000 + bot.latency*1000)
    await i.followup.send(style(i.user.id, f"PONG! 🏓 Ping kamu: **{ms}ms** | Bot latency: **{int(bot.latency*1000)}ms**"))

@bot.tree.command(name="tanya", description="Tanya jawab AI!")
async def tanya(i:discord.Interaction, pertanyaan: str):
    if not need_start_check(i.user.id): await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True); return
    await i.response.defer()
    ans=[f"Menurut aku, '{pertanyaan}' itu... GAS AJA! 🔥", f"Hmm '{pertanyaan}'? Jawabannya: IYA, GAS!", f"'{pertanyaan}'? Aku setuju 1000%! 💕"]
    await i.followup.send(style(i.user.id, random.choice(ans)))

@bot.tree.command(name="level", description="Cek level kamu!")
async def level_cmd(i:discord.Interaction):
    if not need_start_check(i.user.id): await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True); return
    u=U(i.user.id); e=discord.Embed(title=f"📊 {T(i.user.id,'level')}", description=f"**Lv {u['level']}**\nXP: {u['xp']}/{need_xp(u['level'])}\n💰 {u['coin']} koin\n💕 Partner: {u.get('partner') or 'Belum ada'}", color=0x00ff88)
    await i.response.send_message(embed=e)
@bot.tree.command(name="balance", description="Cek koin!")
async def bal(i:discord.Interaction):
    if not need_start_check(i.user.id): await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True); return
    u=U(i.user.id); await i.response.send_message(style(i.user.id, f"💰 {T(i.user.id,'balance')}: **{u['coin']}** koin!"))
@bot.tree.command(name="rank", description="Rank kamu!")
async def rank_cmd(i:discord.Interaction):
    if not need_start_check(i.user.id): await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True); return
    sorted_users=sorted(DB["users"].items(), key=lambda x: (x[1]["level"], x[1]["xp"]), reverse=True)
    rank=next((idx+1 for idx,(k,v) in enumerate(sorted_users) if k==str(i.user.id)), 999)
    u=U(i.user.id); await i.response.send_message(f"🏆 Kamu Rank **#{rank}**! Lv {u['level']} | {u['xp']} XP | {u['coin']} koin")
@bot.tree.command(name="leaderboard", description="Top 10!")
async def lb(i:discord.Interaction):
    top=sorted(DB["users"].items(), key=lambda x: (x[1]["level"], x[1]["xp"]), reverse=True)[:10]
    txt="\n".join([f"{idx+1}. <@{k}> - Lv {v['level']} | {v['coin']} koin" for idx,(k,v) in enumerate(top)]) or "Kosong!"
    await i.response.send_message(f"🏆 **LEADERBOARD**\n\n{txt}")

@bot.tree.command(name="daily", description="Claim daily 5-30 koin RNG!")
async def daily(i:discord.Interaction):
    if not need_start_check(i.user.id): await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True); return
    u=U(i.user.id); now=time.time()
    if now-u["last_daily"]<86400: await i.response.send_message(T(i.user.id,"daily_wait",h=int((86400-(now-u['last_daily']))//3600)), ephemeral=True); return
    n=random.randint(5,30); u["coin"]+=n; u["last_daily"]=now; save()
    await i.response.send_message(style(i.user.id, T(i.user.id,"daily_ok",n=n)))
@bot.tree.command(name="weekly", description="Claim weekly 50 koin!")
async def weekly(i:discord.Interaction):
    if not need_start_check(i.user.id): await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True); return
    u=U(i.user.id); now=time.time()
    if now-u["last_weekly"]<604800: await i.response.send_message(T(i.user.id,"weekly_wait",d=7)), ephemeral=True); return
    u["coin"]+=50; u["last_weekly"]=now; save()
    await i.response.send_message(style(i.user.id, T(i.user.id,"weekly_ok")))

SHOP={"bronze":{"price":50,"name":"🥉 Bronze Role"},"silver":{"price":150,"name":"🥈 Silver Role"},"diamond":{"price":400,"name":"💎 Diamond Role"},"legend":{"price":800,"name":"👑 LEGEND Role"},"potion":{"price":100,"name":"⚡ XP Potion 1.2x (1 jam)"}}
class ShopView(discord.ui.View):
    def __init__(self, uid): super().__init__(timeout=120); self.uid=uid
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
        if i.user.id!=self.uid: await i.response.send_message("Bukan shop kamu!", ephemeral=True); return
        u=U(i.user.id); item=SHOP[key]
        if key=="potion" and not u.get("voted"): await i.response.send_message(T(i.user.id,"vote_need"), ephemeral=True); return
        if u["coin"]<item["price"]: await i.response.send_message(T(i.user.id,"buy_fail",c=u["coin"],p=item["price"]), ephemeral=True); return
        u["coin"]-=item["price"]
        if key=="potion": u["potion_until"]=time.time()+3600
        else:
            role=discord.utils.get(i.guild.roles, name=item["name"].split(" ",1)[1] if " " in item["name"] else item["name"])
            if role:
                try: await i.user.add_roles(role)
                except: pass
        save(); await i.response.send_message(style(i.user.id, T(i.user.id,"buy_ok",item=item["name"])), ephemeral=True)

@bot.tree.command(name="shop", description="Buka shop!")
async def shop_cmd(i:discord.Interaction):
    if not need_start_check(i.user.id): await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True); return
    e=discord.Embed(title=T(i.user.id,"shop_title"), description=T(i.user.id,"shop_desc")+"\n\n🥉 Bronze - 50\n🥈 Silver - 150\n💎 Diamond - 400\n👑 LEGEND - 800\n⚡ Potion 1.2x 1 jam - 100 (butuh VOTE)", color=0xffd700)
    await i.response.send_message(embed=e, view=ShopView(i.user.id))

@bot.tree.command(name="gacha", description="Gacha! 80% lose, 19% balik, 1% double!")
async def gacha(i:discord.Interaction, taruhan: int):
    if not need_start_check(i.user.id): await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True); return
    u=U(i.user.id)
    if u["coin"]<taruhan: await i.response.send_message("Koin kurang!", ephemeral=True); return
    r=random.random()
    if r<0.80: u["coin"]-=taruhan; msg=T(i.user.id,"gacha_lose",n=taruhan)
    elif r<0.99: msg=T(i.user.id,"gacha_back",n=taruhan)
    else: u["coin"]+=taruhan; msg=T(i.user.id,"gacha_win",n=taruhan)
    save(); await i.response.send_message(style(i.user.id, msg))
@bot.tree.command(name="roda", description="Roda Keberuntungan! 3% custom role, cooldown 1 hari!")
async def roda(i:discord.Interaction):
    if not need_start_check(i.user.id): await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True); return
    u=U(i.user.id); now=time.time()
    if now-u["last_wheel"]<86400: await i.response.send_message(T(i.user.id,"wheel_cd"), ephemeral=True); return
    u["last_wheel"]=now
    if random.random()<0.03:
        try:
            role=await i.guild.create_role(name=f"👑 Lucky {i.user.name}", colour=discord.Colour.gold())
            await i.user.add_roles(role)
        except: pass
        await i.response.send_message(style(i.user.id, T(i.user.id,"wheel_win"))); save(); return
    n=random.choice([5,10,15,20,30]); u["coin"]+=n; save()
    await i.response.send_message(style(i.user.id, T(i.user.id,"wheel_lose",n=n)))

@bot.tree.command(name="minigame", description="Pilih minigame!")
@app_commands.choices(game=[app_commands.Choice(name="🦟 Tepok Nyamuk (RNG)", value="nyamuk"), app_commands.Choice(name="🧟 Kill Zombie", value="zombie"), app_commands.Choice(name="💀 Kill Skeleton", value="skeleton"), app_commands.Choice(name="🕷️ Kill Spider", value="spider"), app_commands.Choice(name="👹 Miniboss", value="miniboss")])
async def minigame(i:discord.Interaction, game: str):
    if not need_start_check(i.user.id): await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True); return
    u=U(i.user.id)
    if game=="nyamuk":
        jumlah=random.randint(3,15); dapet=jumlah*random.randint(2,5); u["coin"]+=dapet; save()
        await i.response.send_message(style(i.user.id, f"🦟 PLAK PLAK! Kamu nepok **{jumlah} nyamuk** (RNG)! +{dapet} koin!"))
    elif game=="miniboss":
        dmg=random.randint(50,150); loot=random.randint(30,100); u["coin"]+=loot; leveled,_=add_xp(i.user.id, 50)
        await i.response.send_message(style(i.user.id, f"👹 MINIBOSS KALAH! Damage {dmg}! Loot +{loot} koin +50 XP!"))
    else:
        nama={"zombie":"🧟 Zombie","skeleton":"💀 Skeleton","spider":"🕷️ Spider"}[game]
        loot=random.randint(10,40); u["coin"]+=loot; save()
        await i.response.send_message(style(i.user.id, f"{nama} TERBUNUH! +{loot} koin!"))
    save()

MEME_SUBS={"indonesia":["memes","dankmemes"],"jepang":["Animemes","animememes"],"amerika":["memes","dankmemes","funny"],"korea":["memes","dankmemes"],"inggris":["BritishMemes","memes"],"global":["memes","dankmemes"]}
MEME_CAT={"absurd":["dankmemes","absurd"],"cringe":["cringetopia","memes"],"dark":["darkmemes","memes"],"random":["memes","dankmemes"],"wholesome":["wholesomememes"]}
@bot.tree.command(name="meme", description="Meme! Pilih region, kategori, jumlah!")
@app_commands.choices(region=[app_commands.Choice(name=x, value=x) for x in ["indonesia","jepang","amerika","korea","inggris","global"]], kategori=[app_commands.Choice(name=x, value=x) for x in ["random","absurd","cringe","dark","wholesome"]])
async def meme(i:discord.Interaction, region: str="indonesia", kategori: str="random", jumlah: int=1):
    if not need_start_check(i.user.id): await i.response.send_message(T(i.user.id,"need_start"), ephemeral=True); return
    await i.response.defer()
    jumlah=max(1,min(jumlah,5)); out=[]
    pool=MEME_CAT.get(kategori, MEME_CAT["random"]) if kategori!="random" else MEME_SUBS.get(region, MEME_SUBS["global"])
    for k in range(jumlah):
        url=None; title=""
        for coba in pool+["memes"]:
            try:
                r=requests.get(f"https://meme-api.com/gimme/{coba}", timeout=10).json()
                if r.get("url"): url=r.get("url"); title=r.get("title",""); break
            except: continue
        out.append(f"**{k+1}. {region.upper()} | {kategori.upper()}**\n{title}\n{url or 'Gagal load, coba lagi!'}")
    await i.followup.send(f"😂 **{T(i.user.id,'meme_title')} {region.upper()} - {kategori.upper()}**\n\n"+"\n\n".join(out))

@bot.tree.command(name="bahasa", description="Ganti bahasa / Change language")
@app_commands.choices(bahasa=[app_commands.Choice(name="🇮🇩 Indonesia", value="id"), app_commands.Choice(name="🇺🇸 English", value="en")])
async def bahasa_cmd(i:discord.Interaction, bahasa: str):
    U(i.user.id)["lang"]=bahasa; save()
    await i.response.send_message(T(i.user.id,"lang_set_en") if bahasa=="en" else T(i.user.id,"lang_set"), ephemeral=True)
@bot.tree.command(name="mode", description="Ganti mode bot!")
@app_commands.choices(mode=[app_commands.Choice(name=x, value=x) for x in ["energetik","tsundere","deredere","cool"]])
async def mode_cmd(i:discord.Interaction, mode: str):
    U(i.user.id)["mode"]=mode; save(); await i.response.send_message(T(i.user.id,"mode_set",m=mode))
@bot.tree.command(name="togglelevel", description="Matikan/nyalakan level di server ini!")
async def toggle_cmd(i:discord.Interaction):
    if not i.user.guild_permissions.administrator: await i.response.send_message("Cuma admin!", ephemeral=True); return
    g=G(i.guild.id); g["level_off"]=not g["level_off"]; save()
    await i.response.send_message(T(i.user.id,"toggle_off") if g["level_off"] else T(i.user.id,"toggle_on"))
@bot.tree.command(name="setprefix", description="Ganti prefix command teks! (slash tetep /)")
async def setprefix(i:discord.Interaction, prefix: str):
    if not i.user.guild_permissions.administrator: await i.response.send_message("Cuma admin!", ephemeral=True); return
    G(i.guild.id)["prefix"]=prefix; PREFIXES[str(i.guild.id)]=prefix; save()
    await i.response.send_message(f"Prefix diganti ke `{prefix}`! Slash tetep `/` ya!")
@bot.tree.command(name="info", description="Info bot!")
async def info_cmd(i:discord.Interaction):
    rel=(datetime.now()-timedelta(days=1)).strftime("%d %B %Y")
    e=discord.Embed(title=T(i.user.id,"info_title"), description=f"**Release Date:** {rel}\n**Pembuat:** welp_dodgeit\n**Mode:** Energetik / Tsundere / DereDere / Cool\n**Bahasa:** Indonesia + English (Kamus Lengkap)\n**Fitur:** Level, Shop, Gacha, Roda, Minigame, Dating Sim DDLC, Meme, dll!", color=0x7289da)
    await i.response.send_message(embed=e)

# --- DATING SIM DDLC EFFORT + ANTI BUG ---
DATING_CHARS = {
    "sari": {"name": "Sari", "type": "☀️ Cheerful", "color": 0xff9ecb, "desc": "Ceria, suka kue", "greet": "Halo halo!! Kamu dateng! Aku udah nungguin dari tadi lho! Ehehe~ 💕"},
    "nina": {"name": "Nina", "type": "😤 Tsundere", "color": 0xff6b6b, "desc": "Galak di luar, soft di dalam. Suka manga & cupcake.", "greet": "H-hah?! K-kamu ngapain kesini?! ...Duduk gih, aku udah bikin cupcake kok. Bukan buat kamu ya! 😤🧁"},
    "yuki": {"name": "Yuki", "type": "📚 Bookish", "color": 0xa78bfa, "desc": "Tenang, suka buku & teh.", "greet": "...Ah, kamu. Maaf, aku lagi baca... Tapi... boleh duduk di sebelahku? 📖🍵"},
}
DATING_LOCK = set()
class DatingGame(discord.ui.View):
    def __init__(self, uid, char_key):
        super().__init__(timeout=180); self.uid=uid; self.char=char_key; self.aff=20; self.day=1
    async def interaction_check(self, i: discord.Interaction):
        if i.user.id != self.uid:
            await i.response.send_message("❌ Ini dating orang lain! Ketik /dating buat dating kamu sendiri!", ephemeral=True); return False
        return True
    async def on_timeout(self): DATING_LOCK.discard(self.uid)
    def embed_for(self, title, desc):
        c=DATING_CHARS[self.char]
        e=discord.Embed(title=f"{c['name']} - {title}", description=desc, color=c["color"])
        e.add_field(name="💕 Affection", value=f"{self.aff}/100 {'❤️'*(self.aff//20)}", inline=False)
        e.add_field(name="📅 Day", value=f"{self.day}/3 - Literature Club", inline=True)
        e.set_footer(text=f"{c['type']} | Cuma kamu yang bisa klik!")
        return e
    async def next_day(self, i, extra_text=""):
        self.day+=1
        if self.day>3:
            DATING_LOCK.discard(self.uid)
            u=U(self.uid)
            if self.aff>=80:
                u["partner"]=DATING_CHARS[self.char]["name"]; u["coin"]+=200; save()
                ending=f"🎉 **GOOD ENDING!**\n\n{DATING_CHARS[self.char]['name']}: 'Aku... suka sama kamu. Mau... jadi yang spesial buatku? 🥺💕'\n\nKamu resmi jadian! +200 koin! Partner tersimpan di /level!"
            elif self.aff>=50:
                ending=f"💛 **NORMAL ENDING!**\n\n{DATING_CHARS[self.char]['name']}: 'Makasih udah nemenin aku di club. Kita... temenan deket ya? Ehehe~'"
            else:
                ending=f"💔 **BAD ENDING...**\n\n{DATING_CHARS[self.char]['name']}: 'Hmm... kayaknya kita kurang cocok ya. Tapi makasih udah mampir...'\n\nCoba lagi, pilih jawaban yang dia suka!"
            await i.response.edit_message(embed=discord.Embed(title="📖 ENDING - Literature Club", description=ending, color=0xff6b9d), view=None); self.stop(); return
        texts={2:"Hari ke-2 di Literature Club. Dia keliatan seneng kamu dateng lagi...",3:"Hari ke-3. Festival sekolah besok! Dia keliatan gugup mau ngomong sesuatu..."}
        await i.response.edit_message(embed=self.embed_for(f"Day {self.day}", f"{extra_text}\n\n{texts[self.day]}\n\nMau ngapain?"), view=self)
    @discord.ui.button(label="💬 Ngobrol", style=discord.ButtonStyle.primary)
    async def chat_btn(self, i, b):
        chats={
            "sari": [("Kamu suka kue apa?", 10, "Sari: 'Aku suka SEMUA kue! Apalagi kalo kamu yang beliin! Ehehe~ 🍰'"), ("Kamu kenapa suka senyum terus?", 8, "Sari: 'Karena kalo aku senyum, kamu ikut senyum kan? Hehe~'")],
            "nina": [("Cupcake kamu enak!", 12, "Nina: 'H-hah?! B-beneran?! ...M-makasih. Besok aku bikinin lagi deh. JANGAN BILANG SIAPA-SIAPA! 😤'"), ("Kamu suka manga apa?", 10, "Nina: 'Kamu baca manga juga?! KITA JODOH! Eh- maksudnya... kita bisa tukeran manga...'")],
            "yuki": [("Buku yang kamu baca tentang apa?", 12, "Yuki: 'Tentang... perasaan yang susah diungkapin. Kayak... perasaan aku ke kamu... eh... 📖'"), ("Mau minum teh bareng?", 10, "Yuki: 'Boleh... Aku seduhin yang paling enak. Duduk sini, deket aku... 🍵'")],
        }
        q, pts, resp = random.choice(chats[self.char]); self.aff=min(100, self.aff+pts)
        await i.response.edit_message(embed=self.embed_for("Ngobrol", f"Kamu: '{q}'\n\n{resp}\n\n**+{pts} Affection!**"), view=self)
    @discord.ui.button(label="🎁 Kasih Hadiah (20 koin)", style=discord.ButtonStyle.success)
    async def gift_btn(self, i, b):
        u=U(self.uid)
        if u["coin"]<20: await i.response.send_message("Koin kurang! Butuh 20 koin! /daily dulu!", ephemeral=True); return
        u["coin"]-=20
        gifts={"sari": ("🍰 Kue", 15, "Sari: 'KYAAAA KUEEE! KAMU TAU AJA AKU LAPER! Kamu terbaik!! 💕💕'"),"nina": ("🧁 Cupcake", 15, "Nina: 'Hmp! Cupcake ini... lumayan lah. Tapi punyaku lebih enak! ...Makasih ya. 😤💕'"),"yuki": ("📖 Novel", 15, "Yuki: 'Novel ini... yang aku cari dari kemaren. Kamu... merhatiin aku ya... Makasih... 🥺📖'")}
        name, pts, resp = gifts[self.char]; self.aff=min(100, self.aff+pts); save()
        await i.response.edit_message(embed=self.embed_for("Kasih Hadiah", f"Kamu kasih {name}!\n\n{resp}\n\n**+{pts} Affection! -20 koin**"), view=self)
    @discord.ui.button(label="✍️ Tulis Puisi", style=discord.ButtonStyle.secondary)
    async def poem_btn(self, i, b):
        words={"sari": ["senyum", "matahari", "kue", "pelangi"],"nina": ["manga", "cupcake", "imut", "galak"],"yuki": ["hujan", "buku", "teh", "sunyi"]}
        good=random.choice(words[self.char]); bad=random.choice(["darah", "hantu", "hutang", "macet"]); opts=[good, bad]; random.shuffle(opts)
        view=PoemView(self, good, opts)
        await i.response.send_message(f"✍️ **Tulis Puisi!** Pilih kata yang {DATING_CHARS[self.char]['name']} suka!", view=view, ephemeral=True)
    @discord.ui.button(label="➡️ Lanjut Hari Berikutnya", style=discord.ButtonStyle.danger)
    async def next_btn(self, i, b): await self.next_day(i, "Kamu lanjut ke hari berikutnya...")
class PoemView(discord.ui.View):
    def __init__(self, parent, good, opts):
        super().__init__(timeout=60); self.parent=parent; self.good=good
        for o in opts:
            btn=discord.ui.Button(label=o, style=discord.ButtonStyle.primary)
            async def cb(i, b=btn):
                if i.user.id!=self.parent.uid: await i.response.send_message("Bukan puisimu!", ephemeral=True); return
                if b.label==self.good:
                    self.parent.aff=min(100, self.parent.aff+12); await i.response.send_message(f"✍️ {DATING_CHARS[self.parent.char]['name']} suka puisimu! **+12 Affection!**", ephemeral=True)
                else: await i.response.send_message(f"✍️ Hmm... kata '{b.label}' kurang dia suka. Coba lagi nanti!", ephemeral=True)
                self.stop()
            btn.callback=cb; self.add_item(btn)
@bot.tree.command(name="dating", description="Dating Sim ala DDLC! Pilih karakter, 3 hari, ada ending!")
async def dating_cmd(i: discord.Interaction):
    u=U(i.user.id)
    if not u["started"]: await i.response.send_message(T(i.user.id, "need_start"), ephemeral=True); return
    if "dating" not in u["modes"]: await i.response.send_message("Kamu ga pilih Dating Sim pas /start! 😭", ephemeral=True); return
    if i.user.id in DATING_LOCK: await i.response.send_message("Kamu lagi dating! Selesaiin dulu yang itu!", ephemeral=True); return
    view=discord.ui.View(timeout=120)
    for key, c in DATING_CHARS.items():
        btn=discord.ui.Button(label=f"{c['name']} - {c['type']}", style=discord.ButtonStyle.secondary)
        async def cb(inter, b=btn, k=key):
            if inter.user.id!=i.user.id: await inter.response.send_message("Bukan pilihanmu!", ephemeral=True); return
            DATING_LOCK.add(inter.user.id); game=DatingGame(inter.user.id, k)
            e=game.embed_for("Day 1 - Literature Club", f"Kamu masuk ke Literature Club...\n\n{DATING_CHARS[k]['greet']}\n\nMau ngapain dulu?")
            await inter.response.edit_message(embed=e, view=game)
        btn.callback=cb; view.add_item(btn)
    e=discord.Embed(title="💕 DATING SIM - Literature Club", description="Pilih siapa yang mau kamu deketin!\n\n☀️ **Sari** - Ceria, suka kue\n😤 **Nina** - Tsundere, suka manga\n📚 **Yuki** - Tenang, suka buku\n\n3 hari, ada Good / Normal / Bad Ending!", color=0xff6b9d)
    await i.response.send_message(embed=e, view=view, ephemeral=True)

@bot.tree.command(name="vote", description="Vote bot di top.gg buat potion!")
async def vote_cmd(i:discord.Interaction):
    await i.response.send_message("Vote bot di top.gg biar bisa beli Potion! Linknya nanti gw kasih (top.gg/bot/ID_BOT) - buat sekarang, admin bisa pake /givevote", ephemeral=True)
@bot.tree.command(name="givevote", description="Admin: kasih vote (buat test)")
async def givevote(i:discord.Interaction, user: discord.Member):
    if not i.user.guild_permissions.administrator: return
    U(user.id)["voted"]=True; save(); await i.response.send_message(f"{user.mention} udah vote! Bisa beli potion!", ephemeral=True)

bot.run(TOKEN)
