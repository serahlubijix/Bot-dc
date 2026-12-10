import discord
from discord.ext import commands
import os, json, random, time, asyncio, requests

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

def load(f):
    try:
        with open(f) as x:
            return json.load(x)
    except:
        return {}
def save(f, d):
    with open(f, "w") as x:
        json.dump(d, x)

users = load("users.json")
settings = load("settings.json")
lang_db = load("lang.json")

# ===== PREFIX BISA DIGANTI =====
def get_prefix(bot, message):
    if message.guild:
        gid = str(message.guild.id)
        return settings.get(gid, {}).get("prefix", "!")
    return "!"

bot = commands.Bot(command_prefix=get_prefix, intents=intents)

LANG = {
    "id": {"ping": "Ping lu: {ms}ms 🏓", "balance": "Koin lu: {c} 🪙", "daily": "Dapet +{c} koin! 🪙", "weekly": "Dapet +50 koin! 🪙", "already": "Udah claim! Coba lagi {h} jam lagi ⏰", "levelup": "🎉 LEVEL UP! {mention} naik ke Level {lvl}! +20 koin 🪙"},
    "en": {"ping": "Your ping: {ms}ms 🏓", "balance": "Your coins: {c} 🪙", "daily": "Got +{c} coins! 🪙", "weekly": "Got +50 coins! 🪙", "already": "Already claimed! Try again in {h}h ⏰", "levelup": "🎉 LEVEL UP! {mention} to Level {lvl}! +20 coins 🪙"}
}
def T(uid, key, **kw):
    l = lang_db.get(str(uid), "id")
    return LANG[l][key].format(**kw)

def get_user(uid):
    uid = str(uid)
    if uid not in users:
        users[uid] = {"xp": 0, "level": 1, "coins": 0, "daily": 0, "weekly": 0, "boost_until": 0, "voted": False, "kills": 0, "nyamuk": 0, "quest_done": 0, "roda": 0}
    return users[uid]

def need_xp(level):
    return 100 + (level - 1) * 80 + (level * level * 5)

PRESENCE_LIST = ["🔥 /tanya | Tanya AI apa aja!", "⚔️ /minigame | Bunuh zombie!", "🪙 /daily | Claim koin!", "🏆 /leaderboard | Siapa paling GG?", "🛒 /shop2 | Shop tombol!", "🦟 /nyamuk | Tepok nyamuk RNG!", "🎲 /dice | 1% DOUBLE!", "🎡 /roda | 3% Custom Role!", "💎 /rank2 | Rank bludak!", "🎮 Epic RPG Bot - Gas main!"]

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} - ONLINE 🔥")
    await bot.tree.sync()
    while True:
        for text in PRESENCE_LIST:
            await bot.change_presence(activity=discord.Game(name=text), status=discord.Status.online)
            await asyncio.sleep(12)

@bot.event
async def on_message(m):
    if m.author.bot:
        return
    gid = str(m.guild.id) if m.guild else "dm"
    if settings.get(gid, {}).get("level_off"):
        await bot.process_commands(m)
        return
    u = get_user(m.author.id)
    mult = 1.2 if time.time() < u.get("boost_until", 0) else 1.0
    u["xp"] += int(random.randint(8, 15) * mult)
    while u["xp"] >= need_xp(u["level"]):
        u["xp"] -= need_xp(u["level"])
        u["level"] += 1
        u["coins"] += 20
        e = discord.Embed(title="🎉 LEVEL UP!", description=T(m.author.id, "levelup", mention=m.author.mention, lvl=u["level"]), color=0x9b59b6)
        e.add_field(name="Level Baru", value=f"**{u['level']}**", inline=True)
        e.add_field(name="Bonus", value="+20 koin 🪙", inline=True)
        e.add_field(name="XP Next", value=f"{need_xp(u['level'])} XP", inline=True)
        e.set_thumbnail(url=m.author.display_avatar.url)
        await m.channel.send(embed=e)
    save("users.json", users)
    await bot.process_commands(m)

# ===== SETPREFIX =====
@bot.tree.command(name="setprefix", description="Ganti prefix server ini! Contoh: /setprefix prefix:?")
async def setprefix(interaction: discord.Interaction, prefix: str):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ Cuma admin yang bisa ganti prefix!", ephemeral=True)
        return
    if len(prefix) != 1:
        await interaction.response.send_message("❌ Prefix harus 1 karakter aja! Contoh: `!` `?` `.` `,`", ephemeral=True)
        return
    if prefix == "/":
        await interaction.response.send_message("❌ `/` udah dipake buat slash command! Pilih yang lain, contoh `!` `?` `.`", ephemeral=True)
        return
    gid = str(interaction.guild.id)
    if gid not in settings:
        settings[gid] = {}
    old = settings[gid].get("prefix", "!")
    settings[gid]["prefix"] = prefix
    save("settings.json", settings)
    e = discord.Embed(title="⚙️ PREFIX DIGANTI! ✅", description=f"Prefix lama: `{old}`\nPrefix baru: **`{prefix}`**\n\nSekarang ketik:\n`{prefix}ping` `{prefix}daily` `{prefix}balance`\n\nSlash command tetap `/` ya!", color=0x00ff00)
    e.set_footer(text=f"Diganti oleh {interaction.user.display_name}")
    await interaction.response.send_message(embed=e)

@bot.tree.command(name="prefix", description="Lihat prefix server ini apa")
async def cekprefix(interaction: discord.Interaction):
    gid = str(interaction.guild.id)
    pref = settings.get(gid, {}).get("prefix", "!")
    await interaction.response.send_message(f"Prefix server ini: **`{pref}`**\nContoh: `{pref}ping` `{pref}daily`\nGanti: `/setprefix prefix:?`")

# ===== PREFIX COMMANDS =====
@bot.command(name="ping")
async def ping_prefix(ctx):
    await ctx.send(f"🏓 Pong! Ping lu: {round(bot.latency*1000)}ms")

@bot.command(name="balance")
async def balance_prefix(ctx):
    u = get_user(ctx.author.id)
    await ctx.send(f"💰 Koin lu: **{u['coins']}** 🪙 | Level **{u['level']}**")

@bot.command(name="daily")
async def daily_prefix(ctx):
    u = get_user(ctx.author.id)
    now = time.time()
    if now - u.get("daily", 0) < 86400:
        await ctx.send("Udah claim daily!")
        return
    amt = random.randint(5, 30)
    u["daily"] = now
    u["coins"] += amt
    save("users.json", users)
    await ctx.send(f"🎁 Daily! +{amt} koin! 🪙")

@bot.command(name="rank")
async def rank_prefix(ctx):
    u = get_user(ctx.author.id)
    await ctx.send(f"🏆 Rank lu: Lv **{u['level']}** | XP **{u['xp']}** | Koin **{u['coins']}** 🪙")

# ===== SLASH COMMANDS =====
@bot.tree.command(name="ping", description="Cek ping lu berapa ms")
async def ping(interaction: discord.Interaction):
    await interaction.response.defer()
    ms = round(bot.latency * 1000)
    e = discord.Embed(title="🏓 PONG!", color=0x2ecc71)
    e.add_field(name="Ping Lu", value=f"**{ms}ms**", inline=True)
    e.add_field(name="Status", value="🟢 Cepet!" if ms < 150 else "🟡 Lumayan" if ms < 300 else "🔴 Ngelag!", inline=False)
    e.set_footer(text=f"Diminta oleh {interaction.user.display_name}")
    await interaction.followup.send(embed=e)

@bot.tree.command(name="tanya", description="Tanya apa aja ke AI!")
async def tanya(interaction: discord.Interaction, pertanyaan: str):
    await interaction.response.defer()
    async with interaction.channel.typing():
        try:
            headers = {"Authorization": f"Bearer {os.getenv('GROQ_API_KEY')}", "Content-Type": "application/json"}
            lang = lang_db.get(str(interaction.user.id), "id")
            sys = "Kamu bot Discord energetik, lucu, gaul. Jawab pake bahasa Indonesia gaul." if lang == "id" else "You are an energetic funny Discord bot. Answer in English."
            data = {"model": "openai/gpt-oss-120b", "messages": [{"role": "system", "content": sys}, {"role": "user", "content": pertanyaan}]}
            res = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=data, timeout=20).json()
            if "choices" not in res:
                await interaction.followup.send(f"Error Groq: {res}")
                return
            e = discord.Embed(title=f"🤖 Tanya: {pertanyaan[:80]}", description=res['choices'][0]['message']['content'][:2000], color=0x3498db)
            e.set_footer(text=f"Ditanya oleh {interaction.user.display_name}")
            await interaction.followup.send(embed=e)
        except Exception as e:
            await interaction.followup.send(f"Error: {e}")

@bot.tree.command(name="bahasa", description="Pilih bahasa: id / en")
async def bahasa(interaction: discord.Interaction, pilihan: str):
    pilihan = pilihan.lower()
    if pilihan not in ["id", "en", "indonesia", "english"]:
        await interaction.response.send_message("Pilih: `id` atau `en`")
        return
    final = "id" if pilihan in ["id", "indonesia"] else "en"
    lang_db[str(interaction.user.id)] = final
    save("lang.json", lang_db)
    await interaction.response.send_message("✅ Bahasa diganti ke Indonesia!" if final == "id" else "✅ Language changed to English!")

@bot.tree.command(name="level", description="Cek level & XP lu")
async def level(interaction: discord.Interaction):
    u = get_user(interaction.user.id)
    need = need_xp(u["level"])
    pct = int(u["xp"]/need*10)
    bar = "█" * pct + "░" * (10 - pct)
    boost = "⚡ BOOST 1.2x AKTIF!" if time.time() < u.get("boost_until", 0) else "No boost"
    e = discord.Embed(title=f"⚔️ LEVEL - {interaction.user.display_name}", color=0x9b59b6)
    e.add_field(name="Level", value=f"**{u['level']}**", inline=True)
    e.add_field(name="XP", value=f"**{u['xp']} / {need}**", inline=True)
    e.add_field(name="Progress", value=f"`{bar}` {int(u['xp']/need*100)}%", inline=False)
    e.add_field(name="Koin", value=f"{u['coins']} 🪙", inline=True)
    e.add_field(name="Boost", value=boost, inline=True)
    e.add_field(name="Total Kill", value=f"{u.get('kills',0)} monster", inline=True)
    e.set_thumbnail(url=interaction.user.display_avatar.url)
    await interaction.response.send_message(embed=e)

@bot.tree.command(name="rank", description="Lihat rank card lu")
async def rank(interaction: discord.Interaction):
    u = get_user(interaction.user.id)
    all_sorted = sorted(users.items(), key=lambda x: (x[1]["level"], x[1]["xp"]), reverse=True)
    ids = [x[0] for x in all_sorted]
    pos = ids.index(str(interaction.user.id)) + 1 if str(interaction.user.id) in ids else 999
    medal = "🥇" if pos == 1 else "🥈" if pos == 2 else "🥉" if pos == 3 else "🏅"
    e = discord.Embed(title=f"{medal} RANK #{pos} - {interaction.user.display_name}", description=f"Level **{u['level']}** | XP **{u['xp']}** | Koin **{u['coins']}** 🪙\nKill: **{u.get('kills',0)}** | Nyamuk: **{u.get('nyamuk',0)}**", color=0xf1c40f)
    e.set_thumbnail(url=interaction.user.display_avatar.url)
    await interaction.response.send_message(embed=e)

@bot.tree.command(name="profile", description="Lihat profile lengkap lu")
async def profile(interaction: discord.Interaction):
    u = get_user(interaction.user.id)
    e = discord.Embed(title=f"👤 PROFILE - {interaction.user.display_name}", color=0xe67e22)
    e.add_field(name="⚔️ Level", value=u["level"], inline=True)
    e.add_field(name="✨ XP", value=f"{u['xp']} / {need_xp(u['level'])}", inline=True)
    e.add_field(name="🪙 Koin", value=u["coins"], inline=True)
    e.add_field(name="🧟 Kill", value=u.get("kills", 0), inline=True)
    e.add_field(name="🦟 Nyamuk", value=u.get("nyamuk", 0), inline=True)
    e.add_field(name="🎯 Quest", value=u.get("quest_done", 0), inline=True)
    e.set_thumbnail(url=interaction.user.display_avatar.url)
    await interaction.response.send_message(embed=e)

@bot.tree.command(name="balance", description="Lihat koin lu")
async def balance(interaction: discord.Interaction):
    u = get_user(interaction.user.id)
    e = discord.Embed(title=f"💰 BALANCE - {interaction.user.display_name}", description=f"Koin lu: **{u['coins']}** 🪙\nLevel: **{u['level']}**", color=0x2ecc71)
    await interaction.response.send_message(embed=e)

@bot.tree.command(name="shop", description="Lihat shop Epic RPG")
async def shop(interaction: discord.Interaction):
    e = discord.Embed(title="🛒 EPIC SHOP", description="Belanja pake koin! 💰", color=0xe74c3c)
    e.add_field(name="🎭 ROLES", value="🥉 Bronze - 50 koin\n🥈 Silver - 150 koin\n💎 Diamond - 400 koin\n👑 LEGEND - 800 koin", inline=False)
    e.add_field(name="🧪 POTION", value="⚡ XP Potion 1.2x (1 jam) - 100 koin\n🔥 Mega Potion 1.5x (30 menit) - 150 koin\n*Harus vote dulu!*", inline=False)
    e.add_field(name="Cara Beli", value="`/buy item:bronze` atau pake `/shop2` buat tombol!", inline=False)
    await interaction.response.send_message(embed=e)

@bot.tree.command(name="buy", description="Beli dari shop")
async def buy(interaction: discord.Interaction, item: str):
    await buy_logic(interaction, item.lower(), ephemeral=False)

async def buy_logic(interaction, item, ephemeral=True):
    u = get_user(interaction.user.id)
    SHOP = {"bronze": 50, "silver": 150, "diamond": 400, "legend": 800, "potion": 100, "mega": 150, "charm": 75, "shield": 60}
    if item not in SHOP:
        await interaction.response.send_message("Item ga ada! Cek /shop!", ephemeral=ephemeral)
        return
    if item in ["potion", "mega"] and not u.get("voted"):
        await interaction.response.send_message("⚠️ Vote dulu! /vote", ephemeral=ephemeral)
        return
    if u["coins"] < SHOP[item]:
        await interaction.response.send_message(f"Koin kurang! Punya {u['coins']}, butuh {SHOP[item]}", ephemeral=ephemeral)
        return
    u["coins"] -= SHOP[item]
    if item == "potion":
        u["boost_until"] = time.time() + 3600
        save("users.json", users)
        await interaction.response.send_message("🧪 Potion aktif! XP 1.2x 1 jam! ⚡", ephemeral=ephemeral)
        return
    if item == "mega":
        u["boost_until"] = time.time() + 1800
        save("users.json", users)
        await interaction.response.send_message("🔥 MEGA Potion aktif! XP 1.5x 30 menit!", ephemeral=ephemeral)
        return
    if item in ["charm", "shield"]:
        save("users.json", users)
        await interaction.response.send_message(f"✅ Beli {item} berhasil!", ephemeral=ephemeral)
        return
    role_name = {"bronze": "Bronze", "silver": "Silver", "diamond": "Diamond", "legend": "LEGEND"}[item]
    role = discord.utils.get(interaction.guild.roles, name=role_name)
    if not role:
        await interaction.response.send_message("Role belum dibikin di server!", ephemeral=ephemeral)
        return
    await interaction.user.add_roles(role)
    save("users.json", users)
    await interaction.response.send_message(f"🎉 Beli {role_name} berhasil!", ephemeral=ephemeral)

@bot.tree.command(name="vote", description="Vote bot buat buka potion")
async def vote(interaction: discord.Interaction):
    u = get_user(interaction.user.id)
    u["voted"] = True
    u["coins"] += 10
    save("users.json", users)
    await interaction.response.send_message("🗳️ Makasih udah vote! +10 koin! Sekarang bisa beli potion!")

@bot.tree.command(name="daily", description="Claim koin harian RNG 5-30")
async def daily(interaction: discord.Interaction):
    u = get_user(interaction.user.id)
    now = time.time()
    if now - u.get("daily", 0) < 86400:
        sisa = int((86400 - (now - u["daily"])) / 3600)
        await interaction.response.send_message(T(interaction.user.id, "already", h=sisa))
        return
    amt = random.randint(5, 30)
    bonus = random.choice([0, 0, 0, 5, 10])
    total = amt + bonus
    u["daily"] = now
    u["coins"] += total
    save("users.json", users)
    e = discord.Embed(title="🎁 DAILY REWARD!", description=f"Dapet **+{amt}** + Bonus **+{bonus}** = **+{total} koin!** 🪙", color=0xf1c40f)
    await interaction.response.send_message(embed=e)

@bot.tree.command(name="weekly", description="Claim 50 koin mingguan")
async def weekly(interaction: discord.Interaction):
    u = get_user(interaction.user.id)
    now = time.time()
    if now - u.get("weekly", 0) < 604800:
        sisa = int((604800 - (now - u["weekly"])) / 86400)
        await interaction.response.send_message(f"Udah claim weekly! Coba lagi {sisa} hari lagi!")
        return
    u["weekly"] = now
    u["coins"] += 50
    save("users.json", users)
    await interaction.response.send_message("🎁 WEEKLY! +50 koin! 🪙")

@bot.tree.command(name="quest", description="Ambil quest harian!")
async def quest(interaction: discord.Interaction):
    quests = ["Bunuh 1 zombie di /minigame", "Tepok nyamuk di /nyamuk", "Chat 10x", "Claim daily"]
    await interaction.response.send_message(f"📜 QUEST HARIAN: {random.choice(quests)}\nSelesaikan buat +15 koin!")

MEME_SUBS = {"indonesia": ["dankmemesindo", "memekocak"], "jepang": ["Animemes", "animememes"], "amerika": ["memes", "dankmemes"], "korea": ["koreanmemes"], "inggris": ["BritishMemes", "memes"], "global": ["memes", "dankmemes", "wholesomememes"]}

@bot.tree.command(name="meme", description="Meme - pilih region, kategori, jumlah!")
async def meme(interaction: discord.Interaction, region: str = "indonesia", kategori: str = "random", jumlah: int = 1):
    await interaction.response.defer()
    sub = random.choice(MEME_SUBS.get(region.lower(), MEME_SUBS["indonesia"]))
    jumlah = max(1, min(jumlah, 5))
    out = []
    for i in range(jumlah):
        try:
            r = requests.get(f"https://meme-api.com/gimme/{sub}", timeout=10).json()
            out.append(f"**{i+1}. {region.upper()} | {kategori.upper()}**\n{r.get('url')}")
        except:
            out.append("Gagal load meme 😭")
    await interaction.followup.send(f"😂 MEME {region.upper()} - {kategori.upper()}\n\n" + "\n\n".join(out) + "\n\nKategori: absurd, cringe, dark, random, wholesome\nRegion: indonesia, jepang, amerika, korea, inggris, global")

@bot.tree.command(name="leaderboard", description="Top 10 Level & Koin")
async def leaderboard(interaction: discord.Interaction):
    top = sorted(users.items(), key=lambda x: (x[1]["level"], x[1]["coins"]), reverse=True)[:10]
    txt = "**🏆 LEADERBOARD - TOP 10:**\n\n"
    medals = ["🥇", "🥈", "🥉", "4.", "5.", "6.", "7.", "8.", "9.", "10."]
    for i, (uid, d) in enumerate(top):
        txt += f"{medals[i]} <@{uid}> - Lv **{d['level']}** | {d['coins']} koin | {d.get('kills',0)} kill\n"
    e = discord.Embed(title="🏆 LEADERBOARD", description=txt if top else "Belum ada data!", color=0xf1c40f)
    await interaction.response.send_message(embed=e)

@bot.tree.command(name="togglelevel", description="Matikan / nyalakan level di server ini (Admin only)")
async def togglelevel(interaction: discord.Interaction):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ Cuma admin!")
        return
    gid = str(interaction.guild.id)
    if gid not in settings:
        settings[gid] = {}
    settings[gid]["level_off"] = not settings[gid].get("level_off", False)
    save("settings.json", settings)
    status = "MATI ⛔" if settings[gid]["level_off"] else "NYALA ✅"
    await interaction.response.send_message(f"Level di server ini: **{status}**")

@bot.tree.command(name="minigame", description="Main: nyamuk / zombie / skeleton / spider / boss")
async def minigame(interaction: discord.Interaction, game: str):
    u = get_user(interaction.user.id)
    game = game.lower()
    if game == "nyamuk":
        await interaction.response.send_message("🦟 Nyamuk muncul! Ketik `tepok`! (Atau pake /nyamuk buat versi RNG!)")
        def check(m):
            return m.author == interaction.user and m.content.lower() == "tepok"
        try:
            await bot.wait_for("message", check=check, timeout=5)
            reward = random.randint(5, 15)
            u["coins"] += reward
            u["nyamuk"] = u.get("nyamuk", 0) + 1
            save("users.json", users)
            await interaction.channel.send(f"💥 KENA! +{reward} koin!")
        except asyncio.TimeoutError:
            await interaction.channel.send("🦟 Kabur! 😭")
    elif game in ["zombie", "skeleton", "spider", "boss"]:
        stats = {"zombie": (30, "🧟", 15), "skeleton": (25, "💀", 18), "spider": (20, "🕷️", 12), "boss": (60, "👹 BOSS", 40)}
        hp, emoji, max_reward = stats[game]
        await interaction.response.send_message(f"{emoji} {game.upper()} muncul! HP {hp}! Ketik `serang` 3x!")
        def check(m):
            return m.author == interaction.user and m.content.lower() == "serang"
        for i in range(3):
            try:
                await bot.wait_for("message", check=check, timeout=10)
                await interaction.channel.send(f"💥 Hit {i+1}/3!")
            except asyncio.TimeoutError:
                await interaction.channel.send(f"{emoji} Kabur! Gagal!")
                return
        reward = random.randint(10, max_reward)
        u["coins"] += reward
        u["xp"] += 20
        u["kills"] = u.get("kills", 0) + 1
        save("users.json", users)
        await interaction.channel.send(f"🎉 {game} MATI! +{reward} koin +20 XP! Total kill: {u['kills']}")
    else:
        await interaction.response.send_message("Pilih: nyamuk / zombie / skeleton / spider / boss")

@bot.tree.command(name="dice", description="Judi dice! 80% kalah, 19% balik modal, 1% DOUBLE!")
async def dice(interaction: discord.Interaction, taruhan: int):
    u = get_user(interaction.user.id)
    if taruhan <= 0:
        await interaction.response.send_message("Taruhan harus > 0!")
        return
    if u["coins"] < taruhan:
        await interaction.response.send_message(f"Koin kurang! Punya {u['coins']}")
        return
    roll = random.randint(1, 100)
    if roll <= 80:
        u["coins"] -= taruhan
        save("users.json", users)
        e = discord.Embed(title="🎲 DICE - KALAH! 😭", description=f"Roll: **{roll}**\nTaruhan **{taruhan}** HILANG! Sisa: **{u['coins']}**", color=0xe74c3c)
        await interaction.response.send_message(embed=e)
    elif roll <= 99:
        e = discord.Embed(title="🎲 DICE - BALIK MODAL! 😐", description=f"Roll: **{roll}**\nTaruhan **{taruhan}** balik! Sisa: **{u['coins']}**", color=0xf1c40f)
        await interaction.response.send_message(embed=e)
    else:
        u["coins"] += taruhan
        save("users.json", users)
        e = discord.Embed(title="🎲 DICE - JACKPOT DOUBLE! 🤯🔥", description=f"Roll: **100!!!**\nDapet **+{taruhan}**! Total: **{u['coins']}**", color=0x2ecc71)
        await interaction.response.send_message(embed=e)

@bot.tree.command(name="nyamuk", description="Tepok nyamuk! Jumlahnya RNG 1-5!")
async def nyamuk(interaction: discord.Interaction):
    u = get_user(interaction.user.id)
    jumlah = random.randint(1, 5)
    await interaction.response.send_message(f"🦟 **{jumlah} NYAMUK MUNCUL!**\nKetik `tepok` sebanyak **{jumlah}x** dalam 15 detik!")
    def check(m):
        return m.author == interaction.user and m.content.lower() == "tepok"
    hits = 0
    for i in range(jumlah):
        try:
            await bot.wait_for("message", check=check, timeout=15)
            hits += 1
            await interaction.channel.send(f"💥 Tepok {hits}/{jumlah} kena!")
        except asyncio.TimeoutError:
            await interaction.channel.send(f"🦟 Gagal! Cuma kena {hits}/{jumlah}, sisanya kabur! 😭")
            return
    reward = jumlah * random.randint(5, 10)
    u["coins"] += reward
    u["nyamuk"] = u.get("nyamuk", 0) + jumlah
    save("users.json", users)
    await interaction.channel.send(f"🎉 SEMUA NYAMUK MATI! +{reward} koin! Total nyamuk: {u['nyamuk']} 🦟")

@bot.tree.command(name="roda", description="Roda Keberuntungan! 20 koin, 3% Custom Role! Cooldown 1 hari!")
async def roda(interaction: discord.Interaction):
    u = get_user(interaction.user.id)
    now = time.time()
    if now - u.get("roda", 0) < 86400:
        sisa = int((86400 - (now - u.get("roda", 0))) / 3600)
        await interaction.response.send_message(f"⏰ Roda cooldown! Coba lagi {sisa} jam lagi!")
        return
    PRICE = 20
    if u["coins"] < PRICE:
        await interaction.response.send_message(f"Koin kurang! Butuh {PRICE}, punya {u['coins']}")
        return
    u["coins"] -= PRICE
    u["roda"] = now
    await interaction.response.defer()
    await interaction.followup.send("🎡 **MUTER RODA...** 🎡\n⏳ Tunggu 3 detik...")
    await asyncio.sleep(3)
    roll = random.randint(1, 100)
    if roll >= 98:
        save("users.json", users)
        e = discord.Embed(title="🎡 JACKPOT 3%!!! 🤯🔥", description=f"Roll: **{roll}**\n**LU DAPET CUSTOM ROLE!**\nBilang admin bikinin role khusus nama lu!", color=0xf1c40f)
        await interaction.followup.send(embed=e)
        try:
            role = await interaction.guild.create_role(name=f"👑 Winner {interaction.user.display_name}", color=discord.Color.gold())
            await interaction.user.add_roles(role)
            await interaction.followup.send(f"🎉 Role **{role.name}** otomatis dibikin & dipasang! GG!")
        except:
            await interaction.followup.send("Bilang admin buat bikinin custom role lu ya!")
    elif roll >= 80:
        reward = random.randint(30, 80)
        u["coins"] += reward
        save("users.json", users)
        await interaction.followup.send(f"🎡 Roll: **{roll}**\n🎉 Dapet **+{reward} koin!** Hoki!")
    elif roll >= 50:
        u["xp"] += 50
        save("users.json", users)
        await interaction.followup.send(f"🎡 Roll: **{roll}**\n✨ Dapet **+50 XP!**")
    elif roll >= 20:
        u["coins"] += PRICE
        save("users.json", users)
        await interaction.followup.send(f"🎡 Roll: **{roll}**\n😐 Balik modal! +{PRICE} koin!")
    else:
        save("users.json", users)
        await interaction.followup.send(f"🎡 Roll: **{roll}**\n😭 **ZONK!** -{PRICE} koin ilang! Coba besok!")

# ===== UI BLUDAK =====
class ShopView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=60)
    @discord.ui.button(label="🥉 Bronze 50", style=discord.ButtonStyle.secondary)
    async def bronze(self, interaction: discord.Interaction, button: discord.ui.Button):
        await buy_logic(interaction, "bronze", ephemeral=True)
    @discord.ui.button(label="🥈 Silver 150", style=discord.ButtonStyle.secondary)
    async def silver(self, interaction: discord.Interaction, button: discord.ui.Button):
        await buy_logic(interaction, "silver", ephemeral=True)
    @discord.ui.button(label="💎 Diamond 400", style=discord.ButtonStyle.primary)
    async def diamond(self, interaction: discord.Interaction, button: discord.ui.Button):
        await buy_logic(interaction, "diamond", ephemeral=True)
    @discord.ui.button(label="👑 LEGEND 800", style=discord.ButtonStyle.danger)
    async def legend(self, interaction: discord.Interaction, button: discord.ui.Button):
        await buy_logic(interaction, "legend", ephemeral=True)
    @discord.ui.button(label="🧪 Potion 100", style=discord.ButtonStyle.success)
    async def potion(self, interaction: discord.Interaction, button: discord.ui.Button):
        await buy_logic(interaction, "potion", ephemeral=True)

class RankView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=60)
    @discord.ui.button(label="⚔️ Level", style=discord.ButtonStyle.primary)
    async def level_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        u = get_user(interaction.user.id)
        need = need_xp(u["level"])
        await interaction.response.send_message(f"⚔️ Level **{u['level']}** | XP **{u['xp']}/{need}**", ephemeral=True)
    @discord.ui.button(label="💰 Balance", style=discord.ButtonStyle.success)
    async def bal_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        u = get_user(interaction.user.id)
        await interaction.response.send_message(f"💰 Koin lu: **{u['coins']}** 🪙", ephemeral=True)
    @discord.ui.button(label="🛒 Shop", style=discord.ButtonStyle.danger)
    async def shop_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("Ketik /shop2 buat buka shop tombol!", ephemeral=True)

@bot.tree.command(name="shop2", description="Shop UI BLUDAK pake tombol!")
async def shop2(interaction: discord.Interaction):
    u = get_user(interaction.user.id)
    e = discord.Embed(title="🛒 ═══ EPIC SHOP ═══ 🛒", description=f"**Halo {interaction.user.display_name}!** 👋\nKoin lu: **{u['coins']}** 🪙\n\nKlik tombol di bawah buat beli langsung! 👇", color=0xff00ff)
    e.add_field(name="🎭 ── ROLES ──", value="🥉 **Bronze** - 50 koin\n🥈 **Silver** - 150 koin\n💎 **Diamond** - 400 koin\n👑 **LEGEND** - 800 koin", inline=False)
    e.add_field(name="🧪 ── POTION ──", value="⚡ **XP Potion** - 100 koin\nBoost 1.2x 1 jam! *Harus /vote dulu!*", inline=False)
    e.add_field(name="💡 Tips", value="Klik tombol = langsung beli!\nKoin dari /daily /weekly /dice /roda /minigame", inline=False)
    e.set_thumbnail(url=interaction.user.display_avatar.url)
    e.set_footer(text="✨ Epic RPG Bot • Gas Grinding! • /daily jangan lupa!")
    e.set_author(name="EPIC RPG SHOP", icon_url=interaction.user.display_avatar.url)
    await interaction.response.send_message(embed=e, view=ShopView())

@bot.tree.command(name="rank2", description="Rank UI BLUDAK pake tombol!")
async def rank2(interaction: discord.Interaction):
    u = get_user(interaction.user.id)
    need = need_xp(u["level"])
    pct = int(u["xp"]/need*20)
    bar = "🟪" * pct + "⬜" * (20 - pct)
    all_sorted = sorted(users.items(), key=lambda x: (x[1]["level"], x[1]["xp"]), reverse=True)
    ids = [x[0] for x in all_sorted]
    pos = ids.index(str(interaction.user.id)) + 1 if str(interaction.user.id) in ids else 999
    medal = "🥇" if pos == 1 else "🥈" if pos == 2 else "🥉" if pos == 3 else "🏅"
    e = discord.Embed(title=f"{medal} ═══ RANK #{pos} ═══ {medal}", description=f"**{interaction.user.display_name}**\n\n{bar}\n**{u['xp']} / {need} XP** ({int(u['xp']/need*100)}%)\n\nKlik tombol di bawah! 👇", color=0xffd700)
    e.add_field(name="⚔️ Level", value=f"**{u['level']}**", inline=True)
    e.add_field(name="🪙 Koin", value=f"**{u['coins']}**", inline=True)
    e.add_field(name="🧟 Kill", value=f"**{u.get('kills',0)}**", inline=True)
    e.add_field(name="🦟 Nyamuk", value=f"**{u.get('nyamuk',0)}**", inline=True)
    e.add_field(name="🎡 Roda", value="Siap!" if time.time() - u.get("roda",0) > 86400 else "Cooldown", inline=True)
    e.add_field(name="⚡ Boost", value="AKTIF!" if time.time() < u.get("boost_until",0) else "Off", inline=True)
    e.set_thumbnail(url=interaction.user.display_avatar.url)
    e.set_footer(text="🔥 Terus grinding biar jadi #1! | /daily /weekly")
    await interaction.response.send_message(embed=e, view=RankView())

@bot.tree.command(name="profile2", description="Profile UI BLUDAK kayak game!")
async def profile2(interaction: discord.Interaction):
    u = get_user(interaction.user.id)
    need = need_xp(u["level"])
    bar = "▓" * int(u["xp"]/need*10) + "░" * (10 - int(u["xp"]/need*10))
    e = discord.Embed(title=f"👤 ═══ PROFILE {interaction.user.display_name.upper()} ═══", color=0x00ffff)
    e.description = f"```\n╔══════════════════╗\n  ⚔️ LEVEL {u['level']} - {interaction.user.display_name}\n  {bar}\n  XP: {u['xp']}/{need}\n╚══════════════════╝\n```"
    e.add_field(name="💰 Koin", value=f"**{u['coins']}** 🪙", inline=True)
    e.add_field(name="🧟 Kill Monster", value=f"**{u.get('kills',0)}**", inline=True)
    e.add_field(name="🦟 Nyamuk Mati", value=f"**{u.get('nyamuk',0)}**", inline=True)
    e.add_field(name="🎲 Dice", value="80% Lose / 19% Balik / 1% Double", inline=False)
    e.add_field(name="🎡 Roda", value="3% Custom Role! /roda", inline=False)
    e.set_thumbnail(url=interaction.user.display_avatar.url)
    e.set_footer(text="🌟 EPIC RPG BOT • Keep Grinding • /shop2 buat belanja")
    await interaction.response.send_message(embed=e)

@bot.tree.command(name="leaderboard2", description="Leaderboard UI BLUDAK!")
async def leaderboard2(interaction: discord.Interaction):
    top = sorted(users.items(), key=lambda x: (x[1]["level"], x[1]["coins"]), reverse=True)[:10]
    desc = ""
    medals = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]
    for i, (uid, d) in enumerate(top):
        desc += f"{medals[i]} <@{uid}>\n> Lv **{d['level']}** • {d['coins']} 🪙 • {d.get('kills',0)} kill\n\n"
    e = discord.Embed(title="🏆 ═══ LEADERBOARD TOP 10 ═══ 🏆", description=desc if desc else "Belum ada data! Gas chat dulu!", color=0xffa500)
    e.set_footer(text="🔥 Lu di rank berapa? Cek /rank2!")
    await interaction.response.send_message(embed=e)

bot.run(os.getenv("DISCORD_TOKEN"))
