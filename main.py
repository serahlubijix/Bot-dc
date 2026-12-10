import requests
import os
import random
import discord
from discord.ext import commands
from discord import app_commands
import json, aiohttp, time, random, urllib.parse

TOKEN = os.getenv("DISCORD_TOKEN")

def load(f):
    try:
        with open(f) as x:
            return json.load(x)
    except:
        return {}
def save(f, d):
    with open(f, "w") as x:
        json.dump(d, x)

levels = load("level.json")
coins = load("coins.json")
config = load("config.json")
daily_data = load("daily.json")
weekly_data = load("weekly.json")
shop_data = load("shop.json")

if not shop_data:
    shop_data = {
        "bronze": {"name": "Bronze", "price": 50, "emoji": "🥉", "level_req": 0},
        "silver": {"name": "Silver", "price": 150, "emoji": "🥈", "level_req": 0},
        "diamond": {"name": "Diamond", "price": 400, "emoji": "💎", "level_req": 0},
        "legend": {"name": "LEGEND", "price": 800, "emoji": "👑", "level_req": 0},
    }
    save("shop.json", shop_data)

meme_cd = {}
bot = commands.Bot(command_prefix="!", intents=discord.Intents.all())

def is_level_on(gid):
    return config.get(str(gid), {}).get("level_on", True)

def is_mod(interaction):
    return interaction.user.guild_permissions.manage_roles or interaction.user.guild_permissions.administrator

def get_level(uid):
    return levels.get(str(uid), {"level": 1})["level"]

# ===== SHOP VIEW =====
class ShopView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=60)
        for key, v in shop_data.items():
            lvl = v.get("level_req", 0)
            label = f"{v['emoji']} {v['name']} - {v['price']}"
            if lvl > 0:
                label += f" (Lv {lvl})"
            btn = discord.ui.Button(label=label, style=discord.ButtonStyle.primary, custom_id=key)
            btn.callback = self.buy_callback
            self.add_item(btn)
    async def buy_callback(self, interaction: discord.Interaction):
        item = interaction.data["custom_id"]
        v = shop_data.get(item)
        if not v:
            await interaction.response.send_message("Item udah dihapus!", ephemeral=True)
            return
        nama = v["name"]
        harga = v["price"]
        lvl_req = v.get("level_req", 0)
        u = str(interaction.user.id)
        lvl_user = get_level(u)
        if lvl_user < lvl_req:
            await interaction.response.send_message(f"Level lu masih {lvl_user}! Role ini butuh **Level {lvl_req}** dulu 🔒\nChat terus biar naik level!", ephemeral=True)
            return
        k = coins.get(u, 0)
        if k < harga:
            await interaction.response.send_message(f"Koin kurang! Punya {k}, butuh {harga}", ephemeral=True)
            return
        role = discord.utils.get(interaction.guild.roles, name=nama)
        if not role:
            await interaction.response.send_message(f"Role `{nama}` belum dibikin di server! Suruh MOD bikin dulu.", ephemeral=True)
            return
        if role in interaction.user.roles:
            await interaction.response.send_message(f"Lu udah punya role {nama}!", ephemeral=True)
            return
        coins[u] -= harga
        save("coins.json", coins)
        await interaction.user.add_roles(role)
        await interaction.response.send_message(f"Beli {nama} berhasil! 🎉", ephemeral=True)

# ===== MEME VIEW =====
MEME_MAP = {
    "indonesia": ["memeindonesia", "indonesia", "dankmemesindonesia", "meme"],
    "dark": ["darkmemes", "darkhumor", "dankdarkmemes"],
    "absurd": ["absurdmemes", "surrealmemes", "deepfriedmemes"],
    "random": ["memes", "dankmemes", "funny"],
    "gaming": ["gamingmemes", "gamememes"],
    "hewan": ["catmemes", "dogmemes", "animalmemes"],
    "anime": ["animemes", "animememes", "goodanimemes"],
    "relate": ["relatablememes", "me_irl", "teenagers"],
}

class MemeView(discord.ui.View):
    def __init__(self, author_id):
        super().__init__(timeout=60)
        self.author_id = author_id
        self.tema = "indonesia"
        self.jumlah = 1
        tema_select = discord.ui.Select(
            placeholder="1. Pilih Tema Meme 👇",
            options=[
                discord.SelectOption(label="🇮🇩 Indonesia", value="indonesia", description="Meme Indo, relatable bet"),
                discord.SelectOption(label="🌑 Dark", value="dark", description="Dark humor, yg kuat aja"),
                discord.SelectOption(label="🌀 Absurd", value="absurd", description="Meme ngawur, ga jelas"),
                discord.SelectOption(label="🌍 Random", value="random", description="Meme luar random"),
                discord.SelectOption(label="🎮 Gaming", value="gaming", description="Meme game"),
                discord.SelectOption(label="🐱 Hewan", value="hewan", description="Kucing anjing lucu"),
                discord.SelectOption(label="🍥 Anime", value="anime", description="Meme anime"),
                discord.SelectOption(label="😭 Relate", value="relate", description="Meme relate anak muda"),
            ]
        )
        tema_select.callback = self.tema_callback
        self.add_item(tema_select)
        jumlah_select = discord.ui.Select(
            placeholder="2. Mau berapa meme? (1-10)",
            options=[discord.SelectOption(label=f"{i} Meme", value=str(i)) for i in range(1, 11)]
        )
        jumlah_select.callback = self.jumlah_callback
        self.add_item(jumlah_select)
        kirim_btn = discord.ui.Button(label="🚀 KIRIM MEME", style=discord.ButtonStyle.success)
        kirim_btn.callback = self.kirim_callback
        self.add_item(kirim_btn)
    async def tema_callback(self, interaction: discord.Interaction):
        if interaction.user.id != self.author_id:
            await interaction.response.send_message("Ini punya orang lain!", ephemeral=True)
            return
        self.tema = interaction.data["values"][0]
        await interaction.response.send_message(f"Tema dipilih: **{self.tema}** ✅", ephemeral=True)
    async def jumlah_callback(self, interaction: discord.Interaction):
        if interaction.user.id != self.author_id:
            await interaction.response.send_message("Ini punya orang lain!", ephemeral=True)
            return
        self.jumlah = int(interaction.data["values"][0])
        await interaction.response.send_message(f"Jumlah dipilih: **{self.jumlah}** ✅", ephemeral=True)
    async def kirim_callback(self, interaction: discord.Interaction):
        if interaction.user.id != self.author_id:
            await interaction.response.send_message("Ini punya orang lain!", ephemeral=True)
            return
        u = str(interaction.user.id)
        now = time.time()
        last = meme_cd.get(u, 0)
        if now - last < 10:
            sisa = int(10 - (now - last))
            await interaction.response.send_message(f"Santai woi! Tunggu **{sisa} detik** lagi ⏳", ephemeral=True)
            return
        meme_cd[u] = now
        await interaction.response.defer()
        subs = MEME_MAP.get(self.tema, ["memes"])
        urls = []
        async with aiohttp.ClientSession() as s:
            for _ in range(self.jumlah):
                sub = random.choice(subs)
                try:
                    async with s.get(f"https://meme-api.com/gimme/{sub}") as r:
                        d = await r.json()
                        if d.get("url"):
                            urls.append((d.get("title", "Meme"), d.get("url")))
                except:
                    pass
        if not urls:
            await interaction.followup.send("Gagal ngambil meme, coba lagi!")
            return
        for title, url in urls:
            embed = discord.Embed(title=f"😂 {title[:100]}", color=0xFF4500)
            embed.set_image(url=url)
            embed.set_footer(text=f"Tema: {self.tema} | /meme lagi buat pilih lain")
            await interaction.followup.send(embed=embed)

@bot.event
async def on_ready():
    print("Bot online!")
    await bot.tree.sync()

@bot.event
async def on_message(m):
    if m.author.bot:
        return
    if m.guild and not is_level_on(m.guild.id):
        await bot.process_commands(m)
        return
    u = str(m.author.id)
    if u not in levels:
        levels[u] = {"xp": 0, "level": 1}
    if u not in coins:
        coins[u] = 0
    levels[u]["xp"] += 10
    need = levels[u]["level"] * 100
    if levels[u]["xp"] >= need:
        levels[u]["level"] += 1
        levels[u]["xp"] = 0
        coins[u] += 20
        save("level.json", levels)
        save("coins.json", coins)
        embed = discord.Embed(title="🎉 LEVEL UP!", description=f"<@{m.author.id}> naik ke level **{levels[u]['level']}**! +20 koin", color=0xFFD700)
        await m.channel.send(embed=embed)
    save("level.json", levels)
    save("coins.json", coins)
    await bot.process_commands(m)

# ===== INFO - UDAH DIPERBARUI =====
@bot.tree.command(name="info")
async def info(interaction: discord.Interaction):
    embed = discord.Embed(title="🤖 INFO BOT", description="Bot seru-seruan buat server ini! Makin panjang makin sukses 🔥", color=0x5865F2)
    embed.set_thumbnail(url=bot.user.display_avatar.url)
    embed.add_field(name="📅 Release Date", value="10 Desember 2026", inline=False)
    embed.add_field(name="👑 Owner", value=f"<@{interaction.guild.owner_id}>" if interaction.guild else "Owner Server", inline=True)
    embed.add_field(name="📊 Version", value="v3.0 FINAL + CUSTOM SHOP", inline=True)
    embed.add_field(name="💰 Ekonomi & Level", value="`/balance` - Liat koin lu\n`/rank` - Liat level + XP lu\n`/daily` - Claim +30 koin (24 jam sekali)\n`/weekly` - Claim +200 koin (7 hari sekali)\n`/leaderboard` - Top 5 orang terkaya\n`/dice <bet>` - Judi! 80% kalah, 19% balik modal, 1% jackpot x2", inline=False)
    embed.add_field(name="🛒 Shop Role - Bisa Custom!", value="`/shop` - Beli role pake koin, tinggal klik tombol\n`/addshop @role <harga>` - Tambah role baru ke shop\n`/editshop <nama>` - Edit shop: ganti nama (contoh: Silver -> Konglo), harga, emoji, minimal level\n`/removeshop <nama>` - Hapus role dari shop\n\n**Contoh edit:**\n`/editshop nama:Silver nama_baru:Konglo` -> Role Silver beneran keganti jadi Konglo!\n`/editshop nama:Silver level_baru:20` -> Cuma level 20+ yang bisa beli!", inline=False)
    embed.add_field(name="😂 Hiburan", value="`/meme` - Pilih tema (Indo, Dark, Absurd, dll) + jumlah 1-10, cooldown 10 detik\n`/gambar <cari>` - Cari foto dari internet, contoh: `/gambar kucing`", inline=False)
    embed.add_field(name="🛠️ Buat MOD doang", value="`/togglelevel ON/OFF` - Nyalain/matiin XP\n`/setlevel @user <level>` - Edit level orang\n`/givecoins @user <jumlah>` - Kasih koin instant (bisa minus)\n`/addshop` / `/editshop` / `/removeshop` - Atur shop", inline=False)
    embed.add_field(name="📝 Lainnya", value="`/ping` - Cek bot nyala apa engga\n`/info` - Buka menu ini lagi", inline=False)
    embed.set_footer(text="Ketik / buat liat semua command | Have fun!")
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="ping")
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message(embed=discord.Embed(title="🏓 Pong!", description="Bot nyala!", color=0x00FF00))

@bot.tree.command(name="balance")
async def balance(interaction: discord.Interaction):
    u = str(interaction.user.id)
    k = coins.get(u, 0)
    embed = discord.Embed(title="💰 Dompet Lu", description=f"**{k} koin**", color=0xFFD700)
    embed.set_author(name=interaction.user.display_name, icon_url=interaction.user.display_avatar.url)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="rank")
async def rank(interaction: discord.Interaction):
    u = str(interaction.user.id)
    d = levels.get(u, {"xp": 0, "level": 1})
    k = coins.get(u, 0)
    need = d["level"] * 100
    embed = discord.Embed(title="📊 Rank Lu", color=0x5865F2)
    embed.add_field(name="Level", value=f"{d['level']}", inline=True)
    embed.add_field(name="XP", value=f"{d['xp']} / {need}", inline=True)
    embed.add_field(name="Koin", value=f"{k}", inline=True)
    embed.set_author(name=interaction.user.display_name, icon_url=interaction.user.display_avatar.url)
    await interaction.response.send_message(embed=embed)

# ===== SHOP CUSTOM + EDIT NAMA BENERAN =====
@bot.tree.command(name="shop")
async def shop(interaction: discord.Interaction):
    if not shop_data:
        await interaction.response.send_message("Shop masih kosong! Suruh MOD /addshop dulu", ephemeral=True)
        return
    embed = discord.Embed(title="🛒 SHOP ROLE", description="Klik tombol di bawah buat beli! Yang ada 🔒 harus naik level dulu.", color=0xFF00FF)
    for k, v in shop_data.items():
        lvl = v.get("level_req", 0)
        lock = f" | 🔒 Lv {lvl}" if lvl > 0 else " | Bebas"
        embed.add_field(name=f"{v['emoji']} {v['name']}", value=f"{v['price']} koin{lock}", inline=True)
    await interaction.response.send_message(embed=embed, view=ShopView())

@bot.tree.command(name="addshop")
@app_commands.describe(role="Role yang mau dijual", harga="Harga koinnya", emoji="Emoji buat shop", level="Minimal level buat beli (0 = bebas)")
async def addshop(interaction: discord.Interaction, role: discord.Role, harga: int, emoji: str = "🎖️", level: int = 0):
    if not is_mod(interaction):
        await interaction.response.send_message("Lu bukan MOD!", ephemeral=True)
        return
    if harga <= 0:
        await interaction.response.send_message("Harga harus lebih dari 0!", ephemeral=True)
        return
    key = role.name.lower().replace(" ", "_")
    shop_data[key] = {"name": role.name, "price": harga, "emoji": emoji, "level_req": level}
    save("shop.json", shop_data)
    embed = discord.Embed(title="✅ ROLE DITAMBAH KE SHOP", description=f"{emoji} **{role.name}** - {harga} koin\nMinimal Level: {level if level>0 else 'Bebas'}\nSekarang orang bisa beli lewat `/shop`!", color=0x00FF00)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="editshop")
@app_commands.describe(nama="Nama role lama (yang di shop)", nama_baru="Ganti nama jadi apa? Contoh: Konglo", harga_baru="Ganti harga jadi berapa?", emoji_baru="Ganti emoji jadi apa?", level_baru="Ganti minimal level jadi berapa? (0 = bebas)")
async def editshop(interaction: discord.Interaction, nama: str, nama_baru: str = None, harga_baru: int = None, emoji_baru: str = None, level_baru: int = None):
    if not is_mod(interaction):
        await interaction.response.send_message("Lu bukan MOD!", ephemeral=True)
        return
    key = nama.lower().replace(" ", "_")
    found = None
    if key in shop_data:
        found = key
    else:
        for k, v in shop_data.items():
            if v["name"].lower() == nama.lower():
                found = k
                break
    if not found:
        await interaction.response.send_message(f"Role `{nama}` ga ada di shop! Cek `/shop` dulu", ephemeral=True)
        return
    old_name = shop_data[found]["name"]
    # GANTI NAMA ROLE DI DISCORD NYA JUGA
    if nama_baru:
        role_asli = discord.utils.get(interaction.guild.roles, name=old_name)
        if role_asli:
            try:
                await role_asli.edit(name=nama_baru)
            except:
                await interaction.response.send_message("Gagal ganti nama role di Discord! Cek posisi role bot, harus di atas role yang mau diganti.", ephemeral=True)
                return
        shop_data[nama_baru.lower().replace(" ", "_")] = shop_data.pop(found)
        found = nama_baru.lower().replace(" ", "_")
        shop_data[found]["name"] = nama_baru
    if harga_baru is not None:
        shop_data[found]["price"] = harga_baru
    if emoji_baru:
        shop_data[found]["emoji"] = emoji_baru
    if level_baru is not None:
        shop_data[found]["level_req"] = level_baru
    save("shop.json", shop_data)
    v = shop_data[found]
    embed = discord.Embed(title="✏️ SHOP DIEDIT!", description=f"**Dari:** {old_name}\n**Jadi:** {v['emoji']} {v['name']} - {v['price']} koin, Lv {v.get('level_req',0)}\n\nRole di server juga udah keganti! Cek `/shop` sekarang!", color=0xFFD700)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="removeshop")
@app_commands.describe(nama="Nama role yang mau dihapus dari shop")
async def removeshop(interaction: discord.Interaction, nama: str):
    if not is_mod(interaction):
        await interaction.response.send_message("Lu bukan MOD!", ephemeral=True)
        return
    key = nama.lower().replace(" ", "_")
    if key not in shop_data:
        found = None
        for k, v in shop_data.items():
            if v["name"].lower() == nama.lower():
                found = k
                break
        if not found:
            await interaction.response.send_message(f"Role `{nama}` ga ada di shop!", ephemeral=True)
            return
        key = found
    del shop_data[key]
    save("shop.json", shop_data)
    await interaction.response.send_message(f"Role `{nama}` udah dihapus dari shop! ✅")

@bot.tree.command(name="leaderboard")
async def leaderboard(interaction: discord.Interaction):
    top = sorted(coins.items(), key=lambda x: x[1], reverse=True)[:5]
    embed = discord.Embed(title="🏆 LEADERBOARD KOIN", color=0xFFD700)
    txt = ""
    for i, (uid, k) in enumerate(top, 1):
        txt += f"{i}. <@{uid}> - {k} koin\n"
    embed.description = txt if txt else "Belum ada yang punya koin!"
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="daily")
async def daily(interaction: discord.Interaction):
    u = str(interaction.user.id)
    now = time.time()
    last = daily_data.get(u, 0)
    cd = 86400
    if now - last < cd:
        sisa = int((cd - (now - last)) / 3600)
        sisa_m = int(((cd - (now - last)) % 3600) / 60)
        await interaction.response.send_message(f"Udah claim! Lagi **{sisa} jam {sisa_m} menit** lagi ⏰", ephemeral=True)
        return
    daily_data[u] = now
    coins[u] = coins.get(u, 0) + 30
    save("daily.json", daily_data)
    save("coins.json", coins)
    await interaction.response.send_message(embed=discord.Embed(title="🎁 DAILY", description="+30 koin!", color=0x00FF00))

@bot.tree.command(name="weekly")
async def weekly(interaction: discord.Interaction):
    u = str(interaction.user.id)
    now = time.time()
    last = weekly_data.get(u, 0)
    cd = 604800
    if now - last < cd:
        sisa_hari = int((cd - (now - last)) / 86400)
        sisa_jam = int(((cd - (now - last)) % 86400) / 3600)
        await interaction.response.send_message(f"Udah claim! Lagi **{sisa_hari} hari {sisa_jam} jam** lagi ⏰", ephemeral=True)
        return
    weekly_data[u] = now
    coins[u] = coins.get(u, 0) + 200
    save("weekly.json", weekly_data)
    save("coins.json", coins)
    await interaction.response.send_message(embed=discord.Embed(title="🎁 WEEKLY", description="+200 koin!", color=0xFFD700))

@bot.tree.command(name="dice")
@app_commands.describe(bet="Jumlah koin yang mau dipertaruhkan")
async def dice(interaction: discord.Interaction, bet: int):
    u = str(interaction.user.id)
    k = coins.get(u, 0)
    if bet <= 0:
        await interaction.response.send_message("Betnya harus lebih dari 0!", ephemeral=True)
        return
    if k < bet:
        await interaction.response.send_message(f"Koin kurang! Punya {k}", ephemeral=True)
        return
    roll = random.randint(1, 100)
    if roll <= 80:
        coins[u] -= bet
        save("coins.json", coins)
        embed = discord.Embed(title="🎲 DICE - KALAH!", description=f"Roll: **{roll}**\nKalah **-{bet} koin** 💀\nSisa: {coins[u]}", color=0xFF0000)
    elif roll <= 99:
        embed = discord.Embed(title="🎲 DICE - BALIK MODAL!", description=f"Roll: **{roll}**\nHoki! Koin balik.\nSisa: {coins[u]}", color=0xFFFF00)
    else:
        coins[u] += bet * 2
        save("coins.json", coins)
        embed = discord.Embed(title="🎲 DICE - JACKPOT!!!", description=f"Roll: **{roll}** 🎉\nDapet **+{bet*2} koin**!! 1% DOANG!\nSisa: {coins[u]}", color=0x00FF00)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="togglelevel")
@app_commands.describe(status="Mau nyalain atau matiin XP?")
@app_commands.choices(status=[
    app_commands.Choice(name="ON - Nyalain XP", value="on"),
    app_commands.Choice(name="OFF - Matiin XP", value="off"),
])
async def togglelevel(interaction: discord.Interaction, status: str):
    if not is_mod(interaction):
        await interaction.response.send_message("Lu bukan MOD!", ephemeral=True)
        return
    gid = str(interaction.guild.id)
    if gid not in config:
        config[gid] = {}
    config[gid]["level_on"] = (status == "on")
    save("config.json", config)
    await interaction.response.send_message(f"Level system sekarang **{status.upper()}**! ✅")

@bot.tree.command(name="setlevel")
@app_commands.describe(user="Siapa yang mau diedit", level="Level baru")
async def setlevel(interaction: discord.Interaction, user: discord.Member, level: int):
    if not is_mod(interaction):
        await interaction.response.send_message("Lu bukan MOD!", ephemeral=True)
        return
    u = str(user.id)
    if u not in levels:
        levels[u] = {"xp": 0, "level": 1}
    levels[u]["level"] = level
    levels[u]["xp"] = 0
    save("level.json", levels)
    await interaction.response.send_message(f"Level <@{u}> jadi **{level}**! ✅")

@bot.tree.command(name="givecoins")
@app_commands.describe(user="Siapa yang dikasih", jumlah="Berapa koin? (bisa minus)")
async def givecoins(interaction: discord.Interaction, user: discord.Member, jumlah: int):
    if not is_mod(interaction):
        await interaction.response.send_message("Lu bukan MOD!", ephemeral=True)
        return
    u = str(user.id)
    coins[u] = coins.get(u, 0) + jumlah
    save("coins.json", coins)
    embed = discord.Embed(title="💸 MOD GIVE", description=f"<@{u}> dapet **{jumlah} koin**!\nTotal: {coins[u]}", color=0x00FF00)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="meme")
async def meme(interaction: discord.Interaction):
    embed = discord.Embed(title="😂 MEME CENTER", description="1. Pilih tema di bawah\n2. Pilih mau berapa (1-10)\n3. Klik **KIRIM MEME**", color=0xFF4500)
    await interaction.response.send_message(embed=embed, view=MemeView(interaction.user.id))

@bot.tree.command(name="gambar")
@app_commands.describe(cari="Mau cari foto apa? Contoh: kucing, anime, gunung")
async def gambar(interaction: discord.Interaction, cari: str):
    await interaction.response.defer()
    q = urllib.parse.quote(cari)
    url = f"https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrsearch={q}&gsrnamespace=6&gsrlimit=10&prop=imageinfo&iiprop=url&iiurlwidth=800"
    try:
        async with aiohttp.ClientSession() as s:
            async with s.get(url) as r:
                d = await r.json()
                pages = d.get("query", {}).get("pages", {})
                if not pages:
                    img = f"https://source.unsplash.com/800x600/?{q}"
                    embed = discord.Embed(title=f"📸 Hasil: {cari}", color=0x0099FF)
                    embed.set_image(url=img)
                    await interaction.followup.send(embed=embed)
                    return
                pick = random.choice(list(pages.values()))
                img_url = pick.get("imageinfo", [{}])[0].get("thumburl") or pick.get("imageinfo", [{}])[0].get("url")
                embed = discord.Embed(title=f"📸 Hasil: {cari}", color=0x0099FF)
                embed.set_image(url=img_url)
                await interaction.followup.send(embed=embed)
    except Exception as e:
        await interaction.followup.send(f"Gagal nyari gambar: {e}")

KATA_KASAR = [
    # Indo
    "anjing", "bangsat", "goblok", "tolol", "kontol", "memek", "babi", "anjir", "bajingan", "idiot", "kampret", "setan", "brengsek", "sialan", "bego", "dongo",
    # Inggris
    "fuck", "shit", "bitch", "bastard", "dick", "pussy", "asshole", "damn", "crap", "whore", "slut", "motherfucker", "fucking", "bullshit", "dumbass", "stupid"
]
@bot.event
async def on_message(message):
    if message.author.bot:
        return

    # Cek kalo Mod / Admin, skip
    if message.author.guild_permissions.manage_messages or message.author.guild_permissions.administrator:
        await bot.process_commands(message)
        return

    isi = message.content.lower()
    for kata in KATA_KASAR:
        if kata in isi:
            try:
                await message.delete()
                await message.author.timeout(discord.utils.utcnow() + timedelta(minutes=5), reason="Kata kasar")
                await message.channel.send(f"⚠️ {message.author.mention} kena timeout 5 menit gara-gara ngomong kasar! Jaga mulut ya!")
            except:
                await message.channel.send(f"⚠️ {message.author.mention} ngomong kasar! Tapi gw ga bisa timeout, cek role gw!")
            return

    await bot.process_commands(message)

@bot.event
async def on_ready():
    print(f"{bot.user} udah online!")
    await bot.change_presence(activity=discord.Game(name="GTA VI"))
    try:
        synced = await bot.tree.sync()
        print(f"Sync {len(synced)} command!")
    except Exception as e:
        print(e)

@bot.tree.command(name="gta", description="Main GTA VI bareng Maintanan!")
async def gta(interaction: discord.Interaction):
    hasil = [
        "🚓 Lu baru aja nyuri mobil polisi di Vice City! Polisi ngejar lu 5 bintang!",
        "💰 HEIST BERHASIL! Lu dapet $1.000.000! Tapi temen lu malah AFK di tengah jalan!",
        "💥 Lu nabrak tiang listrik sampe mobil lu meledak! Skill mengemudi lu 0!",
        "🏖️ Lu lagi santai di pantai Vice City, tiba-tiba ada buaya ngejar lu!",
        "🚁 Lu nyuri helikopter terus jatuh ke laut! GG!",
        "🔫 Lu kalah duel sama NPC bocil! Malu-maluin!",
        "🏆 Lu berhasil kabur dari polisi pake motor! Pro player!",
    ]
    await interaction.response.send_message(random.choice(hasil))

    @bot.tree.command(name="tanya", description="Tanya apa aja ke AI!")
async def tanya(interaction: discord.Interaction, pertanyaan: str):
    await interaction.response.defer()
    headers = {"Authorization": f"Bearer {os.getenv('GROQ_API_KEY')}", "Content-Type": "application/json"}
    data = {"model": "openai/gpt-oss-120b", "messages": [{"role": "user", "content": pertanyaan}]}
    res = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=data).json()
    if "choices" not in res:
        await interaction.followup.send(f"Error Groq: {res}")
        return
    jawaban = res['choices'][0]['message']['content']
    await interaction.followup.send(jawaban[:2000])
bot.run(TOKEN)
