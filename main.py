import discord, os, random, json, time, sqlite3, asyncio
from discord.ext import commands

TOKEN = os.getenv("DISCORD_TOKEN")
OWNER_ID = 958208855974768690
MAX_LEVEL = 100
PREFIXES = ["P!", "$", "p!", "P!"]

def get_db():
    conn = sqlite3.connect("database.db", timeout=10, check_same_thread=False)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, balance INTEGER, collection TEXT, selected INTEGER, wins INTEGER, losses INTEGER, fusion INTEGER, trade_count INTEGER, total_catches INTEGER, items TEXT, qp TEXT, daily_last REAL, guild TEXT, bp_level INTEGER, bp_exp INTEGER)""")
    c.execute("""CREATE TABLE IF NOT EXISTS market (id INTEGER PRIMARY KEY AUTOINCREMENT, seller_id INTEGER, seller_name TEXT, persona TEXT, price INTEGER)""")
    c.execute("""CREATE TABLE IF NOT EXISTS guilds (name TEXT PRIMARY KEY, owner_id INTEGER, members TEXT, level INTEGER, coins INTEGER)""")
    conn.commit()
    return conn

def get_user(uid):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE id=?", (uid,))
    row = c.fetchone()
    if not row:
        u = {"id": uid, "balance": 100, "collection": [], "selected": -1, "wins": 0, "losses": 0, "fusion": 0, "trade_count": 0, "total_catches": 0, "items": {}, "qp": {}, "daily_last": 0, "guild": "", "bp_level": 1, "bp_exp": 0}
        c.execute("INSERT INTO users VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (uid, 100, "[]", -1, 0, 0, 0, 0, 0, "{}", "{}", 0, "", 1, 0))
        conn.commit()
        conn.close()
        return u
    cols = [d[0] for d in c.description]
    d = dict(zip(cols, row))
    conn.close()
    return {"id": d["id"], "balance": d["balance"], "collection": json.loads(d["collection"] or "[]"), "selected": d["selected"], "wins": d["wins"], "losses": d["losses"], "fusion": d["fusion"], "trade_count": d["trade_count"], "total_catches": d["total_catches"], "items": json.loads(d["items"] or "{}"), "qp": json.loads(d["qp"] or "{}"), "daily_last": d["daily_last"], "guild": d.get("guild", "") or "", "bp_level": d.get("bp_level", 1) or 1, "bp_exp": d.get("bp_exp", 0) or 0}

def save(u):
    conn = get_db()
    c = conn.cursor()
    c.execute("UPDATE users SET balance=?, collection=?, selected=?, wins=?, losses=?, fusion=?, trade_count=?, total_catches=?, items=?, qp=?, daily_last=?, guild=?, bp_level=?, bp_exp=? WHERE id=?", (u["balance"], json.dumps(u["collection"]), u["selected"], u["wins"], u["losses"], u["fusion"], u["trade_count"], u["total_catches"], json.dumps(u["items"]), json.dumps(u["qp"]), u["daily_last"], u.get("guild", ""), u.get("bp_level", 1), u.get("bp_exp", 0), u["id"]))
    conn.commit()
    conn.close()

def load_json(name):
    try:
        with open(f"{name}.json", "r") as f:
            return json.load(f)
    except:
        return {}

def save_json(name, d):
    try:
        with open(f"{name}.json", "w") as f:
            json.dump(d, f)
    except:
        pass

def T(uid, key, **kw):
    try:
        langs = load_json("lang")
        lang = langs.get(str(uid), "id")
        if lang not in TEXT:
            lang = "id"
        return TEXT[lang].get(key, TEXT["id"].get(key, key)).format(**kw)
    except:
        return key

TEXT = {
    "id": {"help_title": "PERSONA RPG", "help_desc": "PokeTwo tapi Persona!", "catch_title": "Congratulations {name}!", "no_spawn": "Ga Ada Persona Liar!", "profile_title": "Profil {name}", "fake_desc": "Cupu banget!", "lang_ok": "Bahasa diganti jadi {lang}!", "titles_title": "Titles {name} ({have}/150)", "ach_title": "Achievements {name} ({have}/150)", "velvet_title": "Velvet Room", "treasure_title": "Treasure Demon {name}"},
    "en": {"help_title": "PERSONA RPG", "help_desc": "PokeTwo but Persona!", "catch_title": "Congratulations {name}!", "no_spawn": "No Wild Persona!", "profile_title": "Profile {name}", "fake_desc": "So weak!", "lang_ok": "Language changed to {lang}!", "titles_title": "Titles {name} ({have}/150)", "ach_title": "Achievements {name} ({have}/150)", "velvet_title": "Velvet Room", "treasure_title": "Treasure Demon {name}"},
    "jp": {"help_title": "PERSONA RPG", "help_desc": "PokeTwo but Persona!", "catch_title": "Congratulations {name}!", "no_spawn": "No Wild Persona!", "profile_title": "Profile {name}", "fake_desc": "So weak!", "lang_ok": "Language changed to {lang}!", "titles_title": "Titles {name} ({have}/150)", "ach_title": "Achievements {name} ({have}/150)", "velvet_title": "Velvet Room", "treasure_title": "Treasure Demon {name}"},
    "kr": {"help_title": "PERSONA RPG", "help_desc": "PokeTwo but Persona!", "catch_title": "Congratulations {name}!", "no_spawn": "No Wild Persona!", "profile_title": "Profile {name}", "fake_desc": "So weak!", "lang_ok": "Language changed to {lang}!", "titles_title": "Titles {name} ({have}/150)", "ach_title": "Achievements {name} ({have}/150)", "velvet_title": "Velvet Room", "treasure_title": "Treasure Demon {name}"},
    "cn": {"help_title": "PERSONA RPG", "help_desc": "PokeTwo but Persona!", "catch_title": "Congratulations {name}!", "no_spawn": "No Wild Persona!", "profile_title": "Profile {name}", "fake_desc": "So weak!", "lang_ok": "Language changed to {lang}!", "titles_title": "Titles {name} ({have}/150)", "ach_title": "Achievements {name} ({have}/150)", "velvet_title": "Velvet Room", "treasure_title": "Treasure Demon {name}"},
}

CHARACTERS = [
    {"name": "Joker", "full": "Joker / Ren Amamiya", "region": "Tokyo (P5)", "rarity": "Mythical", "arcana": "Fool", "desc": "Leader Phantom Thieves!", "img": "https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg", "skills": [("Eiha", 1), ("Eiga", 10), ("Megidolaon", 30)]},
    {"name": "Arsene", "full": "Arsene", "region": "Velvet Room", "rarity": "Legendary", "arcana": "Fool", "desc": "Persona awal Joker!", "img": "https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg", "skills": [("Eiha", 1), ("Dream Needle", 10), ("Eigaon", 20)]},
    {"name": "Morgana", "full": "Morgana / Mona", "region": "Tokyo (P5)", "rarity": "Legendary", "arcana": "Magician", "desc": "Kucing bisa ngomong!", "img": "https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg", "skills": [("Zio", 1), ("Dia", 5), ("Garula", 10)]},
    {"name": "Futaba", "full": "Futaba Sakura / Oracle", "region": "Tokyo (P5)", "rarity": "Mythical", "arcana": "Hermit", "desc": "Hacker jenius!", "img": "https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg", "skills": [("Necro Dogma", 1), ("Final Guard", 10), ("Heat Riser", 20)]},
    {"name": "Yu", "full": "Yu Narukami", "region": "Inaba (P4)", "rarity": "Mythical", "arcana": "Fool", "desc": "MC P4!", "img": "https://upload.wikimedia.org/wikipedia/en/5/5e/Persona_4_cover.jpg", "skills": [("Zio", 1), ("Cross Slash", 10), ("Myriad Truths", 30)]},
    {"name": "Minato", "full": "Minato Arisato / Makoto Yuki", "region": "Tatsumi (P3)", "rarity": "Mythical", "arcana": "Fool", "desc": "MC P3!", "img": "https://upload.wikimedia.org/wikipedia/en/5/5e/Persona_4_cover.jpg", "skills": [("Agi", 1), ("Agidyne", 10), ("Morning Star", 30)]},
    {"name": "Regent", "full": "Regent", "region": "Velvet Room", "rarity": "Treasure Demon", "arcana": "Emperor", "desc": "Treasure Demon! Banyak coins!", "img": "https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg", "skills": [("Coin", 1), ("Gold", 10)]},
    {"name": "Queens Necklace", "full": "Queen's Necklace", "region": "Velvet Room", "rarity": "Treasure Demon", "arcana": "Empress", "desc": "Treasure Demon! Banyak EXP!", "img": "https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg", "skills": [("Coin", 1), ("Gold", 10)]},
    {"name": "Crystal Skull", "full": "Crystal Skull", "region": "Velvet Room", "rarity": "Treasure Demon", "arcana": "Fortune", "desc": "Treasure Demon! Langka!", "img": "https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg", "skills": [("Coin", 1), ("Gold", 10)]},
    {"name": "Jack Frost", "full": "Jack Frost", "region": "Tokyo (P5)", "rarity": "Common", "arcana": "Magician", "desc": "Hee-ho!", "img": "https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg", "skills": [("Bufu", 1), ("Mabufu", 10)]},
    {"name": "Pixie", "full": "Pixie", "region": "Tatsumi (P3)", "rarity": "Common", "arcana": "Lovers", "desc": "Peri kecil!", "img": "https://upload.wikimedia.org/wikipedia/en/5/5e/Persona_4_cover.jpg", "skills": [("Zio", 1), ("Dia", 5)]},
    {"name": "Izanagi", "full": "Izanagi", "region": "Inaba (P4)", "rarity": "Legendary", "arcana": "Fool", "desc": "Persona awal Yu!", "img": "https://upload.wikimedia.org/wikipedia/en/5/5e/Persona_4_cover.jpg", "skills": [("Zio", 1), ("Cross Slash", 10)]},
    {"name": "Orpheus", "full": "Orpheus", "region": "Tatsumi (P3)", "rarity": "Legendary", "arcana": "Fool", "desc": "Persona awal Minato!", "img": "https://upload.wikimedia.org/wikipedia/en/5/5e/Persona_4_cover.jpg", "skills": [("Agi", 1), ("Bash", 10)]},
]

QUESTS = [
    {"id": "q1", "title": "Tangkep Pertama", "desc": "Tangkep 1 Persona!", "target_type": "catch", "target_count": 1, "reward": 100},
    {"id": "q2", "title": "Tangkep 10", "desc": "Tangkep 10 Persona!", "target_type": "catch", "target_count": 10, "reward": 500},
    {"id": "q3", "title": "Duel Pertama", "desc": "Menang 1 Duel!", "target_type": "win", "target_count": 1, "reward": 200},
    {"id": "q4", "title": "Fusion Pertama", "desc": "Fusion 1x di Velvet Room!", "target_type": "fusion", "target_count": 1, "reward": 300},
    {"id": "q5", "title": "Treasure Hunter", "desc": "Tangkep 1 Treasure Demon!", "target_type": "treasure", "target_count": 1, "reward": 1000},
]

ACHIEVEMENTS = [
    {"id": "a1", "title": "Pemula", "desc": "Tangkep Persona pertama!", "check": "catches", "need": 1},
    {"id": "a2", "title": "Pemburu", "desc": "Tangkep 5 Persona!", "check": "catches", "need": 5},
    {"id": "a3", "title": "Petarung", "desc": "Menang 1 Duel!", "check": "wins", "need": 1},
    {"id": "a4", "title": "Alchemist", "desc": "Fusion 1x!", "check": "fusion", "need": 1},
    {"id": "a5", "title": "Treasure Hunter", "desc": "Tangkep 1 Treasure Demon!", "check": "treasure", "need": 1},
]

SHOP = {
    "incense": {"name": "Incense", "price": 500, "desc": "Spawn tiap 5 chat selama 1 jam!"},
    "exp_boost": {"name": "EXP Booster", "price": 800, "desc": "EXP x2 selama 1 jam!"},
    "fusion_stone": {"name": "Fusion Stone", "price": 1000, "desc": "Buat Fusion di Velvet Room!"},
    "hp_potion": {"name": "HP Potion", "price": 100, "desc": "+50 HP!"},
    "treasure_radar": {"name": "Treasure Radar", "price": 2000, "desc": "Treasure Demon spawn lebih sering!"},
}

def exp_needed(lv):
    if lv >= MAX_LEVEL:
        return 999999999
    return 50 + (lv * 50) + (lv ** 2 * 5)

def gen_char(base):
    import copy
    ch = copy.deepcopy(base)
    ch["id"] = random.randint(1000, 999999)
    ch["level"] = 1
    ch["exp"] = 0
    ch["iv"] = random.randint(30, 100)
    ch["hp"] = ch["max_hp"] = 50 + ch["iv"]
    return ch

def get_skills_for(name, lv):
    for b in CHARACTERS:
        if b["name"] == name:
            return [s for s in b["skills"] if s[1] <= lv] or [b["skills"][0]]
    return [("Attack", 1)]

SPAWNS = {}
def get_spawn(ch):
    return SPAWNS.get(ch)
def set_spawn(ch, s):
    SPAWNS[ch] = s
def clear_spawn(ch):
    SPAWNS.pop(ch, None)

def check_achievements(u):
    data = load_json("titles")
    ud = data.get(str(u["id"]), {"titles": ["Newbie"], "equipped": "Newbie"})
    stats = {"catches": u["total_catches"], "wins": u["wins"], "losses": u["losses"], "fusion": u["fusion"], "trade_count": u["trade_count"], "balance": u["balance"], "max_level": max([c.get("level", 1) for c in u["collection"]], default=1), "treasure": len([c for c in u["collection"] if c.get("rarity") == "Treasure Demon"])}
    baru = []
    for a in ACHIEVEMENTS:
        if a["title"] in ud["titles"]:
            continue
        if stats.get(a["check"], 0) >= a["need"]:
            ud["titles"].append(a["title"])
            baru.append(a)
    if baru:
        data[str(u["id"])] = ud
        save_json("titles", data)
    return baru

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix=PREFIXES, intents=intents, help_command=None)

@bot.command(name="help", aliases=["h"])
async def help_cmd(ctx):
    e = discord.Embed(title=T(ctx.author.id, "help_title"), description=T(ctx.author.id, "help_desc"), color=0x2b2d31)
    e.add_field(name="TANGKEP (PokeTwo)", value="`P!catch` • `P!spawn` (Owner) • `P!collection` • `P!info` • `P!select` • `P!release` • `P!pokedex`", inline=False)
    e.add_field(name="BATTLE (PokeTwo)", value="`P!duel @temen` • `P!battle` • `P!learn` • `P!moves` • `P!moveinfo` • `P!heal`", inline=False)
    e.add_field(name="EKONOMI (PokeTwo)", value="`P!balance` • `P!daily` • `P!shop` • `P!buy` • `P!market` • `P!trade` • `P!inventory`", inline=False)
    e.add_field(name="PERSONA (Khas Persona)", value="`P!velvet` • `P!fusion` • `P!treasure` • `P!shadow` • `P!arcana` • `P!confidant`", inline=False)
    e.add_field(name="QUEST & TITLE", value="`P!quest` • `P!profile` • `P!titles` • `P!achievements` • `P!leaderboard`", inline=False)
    e.add_field(name="GUILD & BP", value="`P!guild` • `P!battlepass` • `P!login`", inline=False)
    e.add_field(name="BAHASA", value="`P!lang id` • `P!lang en` • `P!lang jp` • `P!lang kr` • `P!lang cn`", inline=False)
    e.set_footer(text="Persona • P!help")
    await ctx.send(embed=e)

@bot.command(name="catch", aliases=["c"])
async def catch_cmd(ctx, *, name: str = None):
    if not name:
        await ctx.send("`P!catch <nama>`!")
        return
    spawn = get_spawn(ctx.channel.id)
    if not spawn:
        e = discord.Embed(title=T(ctx.author.id, "no_spawn"), description="Chat dulu biar spawn muncul!", color=0x2b2d31)
        await ctx.send(embed=e)
        return
    if name.lower().strip() not in [spawn["name"].lower(), spawn["full"].lower()]:
        e = discord.Embed(title="Bukan Itu!", description=f"Lu nebak `{name}`, salah!\nHint: {spawn['desc']}", color=0x2b2d31)
        e.set_image(url=spawn["img"])
        await ctx.send(embed=e)
        return
    u = get_user(ctx.author.id)
    bonus = 500 if spawn.get("rarity") == "Treasure Demon" else 50
    u["collection"].append(spawn)
    u["balance"] += bonus
    u["total_catches"] += 1
    save(u)
    clear_spawn(ctx.channel.id)
    baru = check_achievements(u)
    e = discord.Embed(title=f"Congratulations {ctx.author.mention}!", description=f"You caught a **{spawn['full']}**!\n\n{spawn['region']} | {spawn['rarity']} | Arcana: {spawn.get('arcana', '-')}\nLevel: 1 | HP: {spawn['hp']}/{spawn['max_hp']}\n+{bonus} coins!", color=0x2b2d31)
    e.set_image(url=spawn["img"])
    e.set_footer(text="Persona • P!collection")
    await ctx.send(embed=e)
    for a in baru:
        await ctx.send(f"Achievement Baru! **{a['title']}** - {a['desc']}")

@bot.command(name="spawn")
async def spawn_cmd(ctx, *, region: str = None):
    if ctx.author.id != OWNER_ID:
        e = discord.Embed(title="Cuma Owner!", description="`P!spawn` cuma bisa dipake Owner!\nChat aja biar auto-spawn!", color=0x2b2d31)
        await ctx.send(embed=e)
        return
    base = random.choice([b for b in CHARACTERS if not region or region.lower() in b["region"].lower()] or CHARACTERS)
    s = gen_char(base)
    set_spawn(ctx.channel.id, s)
    e = discord.Embed(title=f"A wild **{s['full']}** has appeared!", description=f"{s['region']} | {s['rarity']} | Arcana: {s.get('arcana', '-')}\n\nGuess the name and type `P!catch {s['name']}` to catch it!", color=0x2b2d31)
    e.set_image(url=s["img"])
    e.set_footer(text="Persona • P!help")
    await ctx.send(embed=e)

@bot.command(name="collection", aliases=["col", "pc", "pokemon"])
async def collection_cmd(ctx, page: int = 1):
    u = get_user(ctx.author.id)
    if not u["collection"]:
        e = discord.Embed(title="Collection Kosong!", description="Chat dulu, terus `P!catch <nama>`!", color=0x2b2d31)
        await ctx.send(embed=e)
        return
    per = 5
    total = max(1, (len(u["collection"]) + per - 1) // per)
    page = max(1, min(page, total))
    items = u["collection"][(page - 1) * per:(page - 1) * per + per]
    desc = f"Collection {ctx.author.display_name} ({len(u['collection'])})\n\n"
    for i, c in enumerate(items, start=(page - 1) * per + 1):
        desc += f"**{i}.** {c['full']} • Lv. {c['level']} • {c['rarity']} • {c.get('arcana', '-')}\n"
    desc += f"\nPage {page}/{total} • `P!collection {page+1}`"
    e = discord.Embed(title="", description=desc, color=0x2b2d31)
    e.set_footer(text="Persona • P!info <name>")
    await ctx.send(embed=e)

@bot.command(name="pokedex", aliases=["d", "dex"])
async def pokedex_cmd(ctx):
    u = get_user(ctx.author.id)
    have = set([c["name"] for c in u["collection"]])
    desc = f"Pokedex Persona {ctx.author.display_name} ({len(have)}/{len(CHARACTERS)})\n\n"
    for b in CHARACTERS:
        mark = "✅" if b["name"] in have else "🔒"
        desc += f"{mark} {b['full']} • {b['rarity']} • {b['region']}\n"
    e = discord.Embed(title="", description=desc[:4000], color=0x2b2d31)
    await ctx.send(embed=e)

@bot.command(name="info", aliases=["i"])
async def info_cmd(ctx, *, name: str = None):
    if not name:
        await ctx.send("`P!info <nama>`!")
        return
    u = get_user(ctx.author.id)
    c = next((x for x in u["collection"] if name.lower() in x["name"].lower() or name.lower() in x["full"].lower()), None)
    if not c:
        await ctx.send(f"Lu ga punya `{name}`!")
        return
    e = discord.Embed(title=f"{c['full']} • Lv. {c['level']}", description=f"{c['region']} | {c['rarity']} | Arcana: {c.get('arcana', '-')}\n{c['desc']}\nHP: {c.get('hp', 50)}/{c.get('max_hp', 50)} | IV: {c.get('iv', 50)}%\nSkills: {', '.join([s[0] for s in get_skills_for(c['name'], c['level'])])}", color=0x2b2d31)
    e.set_image(url=c["img"])
    await ctx.send(embed=e)

@bot.command(name="select")
async def select_cmd(ctx, *, name: str = None):
    if not name:
        await ctx.send("`P!select <nama>`!")
        return
    u = get_user(ctx.author.id)
    c = next((x for x in u["collection"] if name.lower() in x["name"].lower()), None)
    if not c:
        await ctx.send(f"Lu ga punya `{name}`!")
        return
    u["selected"] = c["id"]
    save(u)
    await ctx.send(f"Selected **{c['full']}**! Chat = EXP!")

@bot.command(name="release")
async def release_cmd(ctx, *, name: str = None):
    if not name:
        await ctx.send("`P!release <nama>`!")
        return
    u = get_user(ctx.author.id)
    c = next((x for x in u["collection"] if name.lower() in x["name"].lower()), None)
    if not c:
        await ctx.send(f"Lu ga punya `{name}`!")
        return
    u["collection"] = [x for x in u["collection"] if x["id"] != c["id"]]
    u["balance"] += 100
    save(u)
    await ctx.send(f"Release **{c['full']}**! +100 coins! Balance: {u['balance']}")

@bot.command(name="profile", aliases=["pf"])
async def profile_cmd(ctx, member: discord.Member = None):
    t = member or ctx.author
    u = get_user(t.id)
    if str(t.id) == str(OWNER_ID) and ctx.author.id != OWNER_ID:
        e = discord.Embed(title=T(ctx.author.id, "profile_title", name=t.display_name), description=T(ctx.author.id, "fake_desc"), color=0x2b2d31)
        e.set_thumbnail(url=t.display_avatar.url)
        e.add_field(name="Title", value="Noob", inline=False)
        e.add_field(name="Balance", value="10 coins", inline=True)
        e.add_field(name="Persona", value="1", inline=True)
        e.add_field(name="Duel", value="0 Win / 999 Lose", inline=True)
        await ctx.send(embed=e)
        return
    data = load_json("titles")
    ud = data.get(str(t.id), {"titles": ["Newbie"], "equipped": "Newbie"})
    e = discord.Embed(title=T(ctx.author.id, "profile_title", name=t.display_name), description=f"Title: {ud.get('equipped')}\nGuild: {u.get('guild') or 'Ga ada'}", color=0x2b2d31)
    e.set_thumbnail(url=t.display_avatar.url)
    e.add_field(name="Balance", value=f"{u['balance']}", inline=True)
    e.add_field(name="Persona", value=f"{len(u['collection'])}", inline=True)
    e.add_field(name="Duel", value=f"{u['wins']}W / {u['losses']}L", inline=True)
    e.add_field(name="Achievements", value=f"{len(ud.get('titles', []))}/150", inline=False)
    if u["collection"]:
        sel = next((c for c in u["collection"] if c["id"] == u["selected"]), u["collection"][-1])
        e.set_image(url=sel["img"])
        e.add_field(name="Selected", value=f"{sel['full']} Lv.{sel['level']} • HP {sel.get('hp', 50)}/{sel.get('max_hp', 50)}", inline=False)
    await ctx.send(embed=e)

@bot.command(name="balance", aliases=["bal"])
async def balance_cmd(ctx, member: discord.Member = None):
    t = member or ctx.author
    u = get_user(t.id)
    e = discord.Embed(title=f"Balance {t.display_name}", description=f"**{u['balance']} coins**\nPersona: {len(u['collection'])} | Wins: {u['wins']}", color=0x2b2d31)
    await ctx.send(embed=e)

@bot.command(name="daily")
async def daily_cmd(ctx):
    u = get_user(ctx.author.id)
    now = time.time()
    if now - u["daily_last"] < 86400:
        h = int((86400 - (now - u["daily_last"])) / 3600)
        await ctx.send(f"Udah claim! Tunggu {h} jam lagi!")
        return
    u["balance"] += 500
    u["daily_last"] = now
    save(u)
    await ctx.send(f"Daily! +500 coins! Balance: {u['balance']}")

@bot.command(name="shop")
async def shop_cmd(ctx, action: str = None, *, item: str = None):
    u = get_user(ctx.author.id)
    if not action:
        e = discord.Embed(title="SHOP PERSONA", description=f"Balance: **{u['balance']}**\n`P!shop buy <nama>`", color=0x2b2d31)
        for k, v in SHOP.items():
            e.add_field(name=f"{v['name']} • {v['price']}", value=v["desc"], inline=False)
        await ctx.send(embed=e)
        return
    if action.lower() == "buy" and item:
        key = item.lower().strip().replace(" ", "_")
        if key not in SHOP:
            await ctx.send("Item ga ada!")
            return
        if u["balance"] < SHOP[key]["price"]:
            await ctx.send("Coins kurang!")
            return
        u["balance"] -= SHOP[key]["price"]
        u["items"][key] = u["items"].get(key, 0) + 1
        save(u)
        await ctx.send(f"Beli {SHOP[key]['name']}! Sisa: {u['balance']}")

@bot.command(name="buy")
async def buy_cmd(ctx, *, item: str = None):
    if not item:
        await ctx.send("`P!buy <nama item>`!")
        return
    await shop_cmd(ctx, "buy", item=item)

@bot.command(name="inventory", aliases=["inv"])
async def inventory_cmd(ctx):
    u = get_user(ctx.author.id)
    desc = "\n".join([f"• {k}: {v}x" for k, v in u["items"].items()]) or "Kosong!"
    e = discord.Embed(title=f"Inventory {ctx.author.display_name}", description=desc, color=0x2b2d31)
    await ctx.send(embed=e)

@bot.command(name="lang", aliases=["language", "bahasa"])
async def lang_cmd(ctx, lang: str = None):
    if not lang:
        e = discord.Embed(title="Ganti Bahasa!", description="`P!lang id` - Indonesia\n`P!lang en` - English\n`P!lang jp` - Japanese\n`P!lang kr` - Korean\n`P!lang cn` - Chinese", color=0x2b2d31)
        await ctx.send(embed=e)
        return
    lang = lang.lower()
    if lang in ["indonesia", "id", "indo"]:
        lang = "id"
    elif lang in ["english", "en"]:
        lang = "en"
    elif lang in ["jepang", "japan", "jp"]:
        lang = "jp"
    elif lang in ["korea", "kr"]:
        lang = "kr"
    elif lang in ["china", "cn"]:
        lang = "cn"
    if lang not in TEXT:
        await ctx.send("Pilih `id` / `en` / `jp` / `kr` / `cn`!")
        return
    d = load_json("lang")
    d[str(ctx.author.id)] = lang
    save_json("lang", d)
    await ctx.send(T(ctx.author.id, "lang_ok", lang={"id": "Indonesia", "en": "English", "jp": "Japanese", "kr": "Korean", "cn": "Chinese"}[lang]))

@bot.command(name="titles", aliases=["title"])
async def titles_cmd(ctx, action: str = None, *, name: str = None):
    data = load_json("titles")
    ud = data.get(str(ctx.author.id), {"titles": ["Newbie"], "equipped": "Newbie"})
    if not action:
        e = discord.Embed(title=T(ctx.author.id, "titles_title", name=ctx.author.display_name, have=len(ud.get("titles", []))), description=f"Dipake: {ud.get('equipped')}\n`P!title equip <nama>`", color=0x2b2d31)
        e.add_field(name="Title lu:", value="\n".join([f"• {t}" for t in ud.get("titles", [])]) or "Belum ada!", inline=False)
        await ctx.send(embed=e)
        return
    if action.lower() == "equip" and name:
        found = next((t for t in ud.get("titles", []) if name.lower() in t.lower()), None)
        if not found:
            await ctx.send(f"Lu belum punya `{name}`!")
            return
        ud["equipped"] = found
        data[str(ctx.author.id)] = ud
        save_json("titles", data)
        await ctx.send(f"Title jadi **{found}**!")

@bot.command(name="achievements", aliases=["ach"])
async def ach_cmd(ctx):
    data = load_json("titles")
    ud = data.get(str(ctx.author.id), {"titles": ["Newbie"], "equipped": "Newbie"})
    e = discord.Embed(title=T(ctx.author.id, "ach_title", name=ctx.author.display_name, have=len(ud.get("titles", []))), description="Selesaikan misi buat dapet title!", color=0x2b2d31)
    for a in ACHIEVEMENTS:
        done = "✅" if a["title"] in ud.get("titles", []) else "🔒"
        e.add_field(name=f"{done} {a['title']}", value=a["desc"], inline=False)
    await ctx.send(embed=e)

@bot.command(name="quest", aliases=["q"])
async def quest_cmd(ctx):
    u = get_user(ctx.author.id)
    e = discord.Embed(title="QUEST", description="Selesaikan quest buat dapet coins!", color=0x2b2d31)
    for q in QUESTS:
        prog = u["qp"].get(q["id"], 0)
        status = "✅" if prog >= q["target_count"] else f"{prog}/{q['target_count']}"
        e.add_field(name=f"{status} {q['title']} • {q['reward']}", value=q["desc"], inline=False)
    await ctx.send(embed=e)

@bot.command(name="heal")
async def heal_cmd(ctx):
    u = get_user(ctx.author.id)
    for c in u["collection"]:
        if c["id"] == u["selected"]:
            c["hp"] = c.get("max_hp", 50)
    save(u)
    await ctx.send("Persona selected udah full HP!")

@bot.command(name="velvet")
async def velvet_cmd(ctx):
    e = discord.Embed(title=T(ctx.author.id, "velvet_title"), description="Selamat datang di Velvet Room!\n\n`P!fusion Joker + Arsene` - Fusion 2 Persona!\n`P!treasure` - Liat Treasure Demon lu!\nIgor: 'Selamat datang, Trickster!'", color=0x2b2d31)
    e.set_image(url="https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg")
    await ctx.send(embed=e)

@bot.command(name="fusion")
async def fusion_cmd(ctx, *, args: str = None):
    if not args or "+" not in args:
        await ctx.send("`P!fusion Joker + Arsene`! (di Velvet Room)")
        return
    a, b = [x.strip() for x in args.split("+")]
    u = get_user(ctx.author.id)
    ca = next((x for x in u["collection"] if a.lower() in x["name"].lower()), None)
    cb = next((x for x in u["collection"] if b.lower() in x["name"].lower()), None)
    if not ca or not cb:
        await ctx.send("Salah satu Persona ga ada!")
        return
    if u["items"].get("fusion_stone", 0) < 1:
        await ctx.send("Butuh Fusion Stone! Beli di `P!shop`!")
        return
    u["items"]["fusion_stone"] -= 1
    new = gen_char(random.choice(CHARACTERS))
    new["level"] = max(ca["level"], cb["level"]) + 1
    u["collection"].append(new)
    u["fusion"] += 1
    save(u)
    await ctx.send(f"Fusion Berhasil! Dapet **{new['full']}** Lv.{new['level']}!")

@bot.command(name="treasure")
async def treasure_cmd(ctx):
    u = get_user(ctx.author.id)
    treasures = [c for c in u["collection"] if c.get("rarity") == "Treasure Demon"]
    e = discord.Embed(title=T(ctx.author.id, "treasure_title", name=ctx.author.display_name), description=f"Treasure Demon lu: {len(treasures)}\n\n" + ("\n".join([f"• {c['full']} Lv.{c['level']}" for c in treasures]) or "Belum punya! Treasure Demon spawn langka, kasih +500 coins!"), color=0x2b2d31)
    await ctx.send(embed=e)

@bot.command(name="shadow")
async def shadow_cmd(ctx):
    e = discord.Embed(title="Shadow Muncul!", description="Shadow adalah musuh di Persona!\n\nKetik `P!duel @temen` buat lawan Shadow temen lu!\nAtau `P!catch <nama>` kalo ada Shadow liar!", color=0x2b2d31)
    await ctx.send(embed=e)

@bot.command(name="arcana")
async def arcana_cmd(ctx, *, name: str = None):
    if not name:
        e = discord.Embed(title="Arcana", description="Fool, Magician, Priestess, Empress, Emperor, Hierophant, Lovers, Chariot, Justice, Hermit, Fortune, Strength, Hanged, Death, Temperance, Devil, Tower, Star, Moon, Sun, Judgement, World", color=0x2b2d31)
        await ctx.send(embed=e)
        return
    found = [b for b in CHARACTERS if name.lower() in b.get("arcana", "").lower()]
    e = discord.Embed(title=f"Arcana {name}", description="\n".join([f"• {b['full']} • {b['rarity']}" for b in found]) or "Ga ada!", color=0x2b2d31)
    await ctx.send(embed=e)

@bot.command(name="confidant")
async def confidant_cmd(ctx):
    e = discord.Embed(title="Confidant", description="Confidant = Social Link di Persona!\n\nNaikin Confidant dengan `P!duel` bareng temen!\nTiap menang, Confidant naik!", color=0x2b2d31)
    await ctx.send(embed=e)

@bot.command(name="duel", aliases=["battle"])
async def duel_cmd(ctx, member: discord.Member = None):
    if not member:
        await ctx.send("`P!duel @temen`!")
        return
    u1 = get_user(ctx.author.id)
    u2 = get_user(member.id)
    c1 = next((c for c in u1["collection"] if c["id"] == u1["selected"]), u1["collection"][0] if u1["collection"] else None)
    c2 = next((c for c in u2["collection"] if c["id"] == u2["selected"]), u2["collection"][0] if u2["collection"] else None)
    if not c1 or not c2:
        await ctx.send("Salah satu ga punya Persona!")
        return
    w = random.choice([ctx.author, member])
    if w == ctx.author:
        u1["wins"] += 1
        u2["losses"] += 1
    else:
        u2["wins"] += 1
        u1["losses"] += 1
    save(u1)
    save(u2)
    e = discord.Embed(title=f"Duel {ctx.author.display_name} VS {member.display_name}", description=f"{c1['full']} VS {c2['full']}\n\nPemenang: **{w.display_name}**!", color=0x2b2d31)
    await ctx.send(embed=e)

@bot.command(name="moves", aliases=["moveset"])
async def moves_cmd(ctx, *, name: str = None):
    if not name:
        await ctx.send("`P!moves <nama>`!")
        return
    u = get_user(ctx.author.id)
    c = next((x for x in u["collection"] if name.lower() in x["name"].lower()), None)
    if not c:
        await ctx.send(f"Lu ga punya `{name}`!")
        return
    e = discord.Embed(title=f"Moves {c['full']}", description="\n".join([f"• {s[0]} (Lv. {s[1]})" for s in get_skills_for(c["name"], 100)]), color=0x2b2d31)
    await ctx.send(embed=e)

@bot.command(name="moveinfo")
async def moveinfo_cmd(ctx, *, name: str = None):
    if not name:
        await ctx.send("`P!moveinfo <nama skill>`!")
        return
    for b in CHARACTERS:
        for s in b["skills"]:
            if name.lower() in s[0].lower():
                e = discord.Embed(title=f"Move {s[0]}", description=f"Persona: {b['full']}\nDibuka di Lv. {s[1]}", color=0x2b2d31)
                await ctx.send(embed=e)
                return
    await ctx.send("Move ga ada!")

@bot.command(name="learn")
async def learn_cmd(ctx, *, name: str = None):
    if not name:
        await ctx.send("`P!learn <nama skill>`! Skill auto kebuka pas naik level!")
        return
    await ctx.send(f"Skill `{name}` bakal kebuka otomatis pas Persona lu naik level!")

@bot.command(name="market")
async def market_cmd(ctx, action: str = None, *, args: str = None):
    if not action or action.lower() == "list":
        conn = get_db()
        c = conn.cursor()
        c.execute("SELECT id, seller_name, persona, price FROM market")
        rows = c.fetchall()
        conn.close()
        desc = "\n".join([f"**{r[0]}.** {r[2]} - {r[3]} coins (by {r[1]})" for r in rows]) or "Market kosong!"
        e = discord.Embed(title="Market", description=f"{desc}\n\n`P!market sell <nama> <harga>`\n`P!market buy <ID>`", color=0x2b2d31)
        await ctx.send(embed=e)
        return
    if action.lower() == "sell" and args:
        parts = args.rsplit(" ", 1)
        if len(parts) < 2:
            await ctx.send("`P!market sell <nama> <harga>`!")
            return
        name, price = parts[0], parts[1]
        try:
            price = int(price)
        except:
            await ctx.send("Harga harus angka!")
            return
        u = get_user(ctx.author.id)
        c2 = next((x for x in u["collection"] if name.lower() in x["name"].lower()), None)
        if not c2:
            await ctx.send(f"Lu ga punya `{name}`!")
            return
        u["collection"] = [x for x in u["collection"] if x["id"] != c2["id"]]
        save(u)
        conn = get_db()
        cur = conn.cursor()
        cur.execute("INSERT INTO market (seller_id, seller_name, persona, price) VALUES (?,?,?,?)", (ctx.author.id, ctx.author.display_name, c2["full"], price))
        conn.commit()
        conn.close()
        await ctx.send(f"Jual **{c2['full']}** di Market! Harga {price} coins!")
        return
    if action.lower() == "buy" and args:
        try:
            mid = int(args.strip())
        except:
            await ctx.send("`P!market buy <ID>`!")
            return
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT seller_id, persona, price FROM market WHERE id=?", (mid,))
        row = cur.fetchone()
        if not row:
            conn.close()
            await ctx.send("ID ga ada!")
            return
        u = get_user(ctx.author.id)
        if u["balance"] < row[2]:
            conn.close()
            await ctx.send("Coins kurang!")
            return
        u["balance"] -= row[2]
        base = next((b for b in CHARACTERS if b["full"] == row[1] or b["name"] in row[1]), CHARACTERS[0])
        new = gen_char(base)
        u["collection"].append(new)
        save(u)
        cur.execute("DELETE FROM market WHERE id=?", (mid,))
        conn.commit()
        conn.close()
        await ctx.send(f"Beli **{row[1]}**! Sisa {u['balance']} coins!")

@bot.command(name="trade")
async def trade_cmd(ctx, member: discord.Member = None, *, name: str = None):
    if not member or not name:
        await ctx.send("`P!trade @temen <nama Persona lu>`!")
        return
    u1 = get_user(ctx.author.id)
    u2 = get_user(member.id)
    c1 = next((x for x in u1["collection"] if name.lower() in x["name"].lower()), None)
    if not c1:
        await ctx.send(f"Lu ga punya `{name}`!")
        return
    if not u2["collection"]:
        await ctx.send("Temen lu ga punya Persona!")
        return
    c2 = u2["collection"][0]
    u1["collection"] = [x for x in u1["collection"] if x["id"] != c1["id"]]
    u2["collection"] = [x for x in u2["collection"] if x["id"] != c2["id"]]
    u1["collection"].append(c2)
    u2["collection"].append(c1)
    u1["trade_count"] += 1
    u2["trade_count"] += 1
    save(u1)
    save(u2)
    await ctx.send(f"Trade Berhasil! {ctx.author.display_name} <-> {member.display_name}\n{c1['full']} <-> {c2['full']}")

@bot.command(name="leaderboard", aliases=["lb", "top"])
async def lb_cmd(ctx):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT id, balance, wins, total_catches FROM users ORDER BY balance DESC LIMIT 10")
    rows = c.fetchall()
    conn.close()
    e = discord.Embed(title="Leaderboard Top 10!", description="Top sultan Persona!", color=0x2b2d31)
    for i, r in enumerate(rows, 1):
        try:
            name = (await bot.fetch_user(r[0])).display_name
        except:
            name = f"User {r[0]}"
        e.add_field(name=f"#{i} {name}", value=f"{r[1]} coins | {r[2]} Wins | {r[3]} Catches", inline=False)
    await ctx.send(embed=e)

@bot.command(name="guild", aliases=["g"])
async def guild_cmd(ctx, action: str = None, *, name: str = None):
    u = get_user(ctx.author.id)
    if not action:
        e = discord.Embed(title="GUILD!", description="`P!guild create <nama>` - Bikin guild!\n`P!guild join <nama>` - Gabung!\n`P!guild list` - Liat semua!\n`P!guild info` - Info guild lu!", color=0x2b2d31)
        await ctx.send(embed=e)
        return
    if action.lower() == "create" and name:
        conn = get_db()
        c = conn.cursor()
        try:
            c.execute("INSERT INTO guilds VALUES (?,?,?,?,?)", (name, ctx.author.id, json.dumps([ctx.author.id]), 1, 0))
            conn.commit()
        except:
            await ctx.send("Guild udah ada!")
            conn.close()
            return
        conn.close()
        u["guild"] = name
        save(u)
        await ctx.send(f"Guild **{name}** dibikin! Lu jadi owner!")
    elif action.lower() == "list":
        conn = get_db()
        c = conn.cursor()
        c.execute("SELECT name, level, coins FROM guilds")
        rows = c.fetchall()
        conn.close()
        e = discord.Embed(title="Daftar Guild!", description="\n".join([f"• **{r[0]}** - Lv.{r[1]} - {r[2]} coins" for r in rows]) or "Belum ada guild!", color=0x2b2d31)
        await ctx.send(embed=e)
    elif action.lower() == "info":
        await ctx.send(f"Guild lu: **{u.get('guild') or 'Ga ada'}**")
    elif action.lower() == "join" and name:
        conn = get_db()
        c = conn.cursor()
        c.execute("SELECT members FROM guilds WHERE name=?", (name,))
        row = c.fetchone()
        if not row:
            conn.close()
            await ctx.send("Guild ga ada!")
            return
        members = json.loads(row[0])
        if ctx.author.id not in members:
            members.append(ctx.author.id)
            c.execute("UPDATE guilds SET members=? WHERE name=?", (json.dumps(members), name))
            conn.commit()
        conn.close()
        u["guild"] = name
        save(u)
        await ctx.send(f"Gabung Guild **{name}**!")

@bot.command(name="battlepass", aliases=["bp"])
async def bp_cmd(ctx):
    u = get_user(ctx.author.id)
    e = discord.Embed(title=f"Battle Pass {ctx.author.display_name}", description=f"Level {u.get('bp_level', 1)}/50\nEXP: {u.get('bp_exp', 0)}/100\n\nHadiah tiap level: coins + item + title!\nNaik level tiap `P!catch` / `P!duel` / `P!quest`!", color=0x2b2d31)
    await ctx.send(embed=e)

@bot.command(name="login", aliases=["checkin"])
async def login_cmd(ctx):
    u = get_user(ctx.author.id)
    u["balance"] += 100
    save(u)
    await ctx.send(f"Login! +100 coins! Balance: {u['balance']}")

@bot.event
async def on_message(msg):
    if msg.author.bot:
        return
    await bot.process_commands(msg)
    if random.random() < 0.08:
        base = random.choice(CHARACTERS)
        s = gen_char(base)
        set_spawn(msg.channel.id, s)
        e = discord.Embed(title=f"A wild **{s['full']}** has appeared!", description=f"{s['region']} | {s['rarity']} | Arcana: {s.get('arcana', '-')}\n\nGuess the name and type `P!catch {s['name']}` to catch it!", color=0x2b2d31)
        e.set_image(url=s["img"])
        e.set_footer(text="Persona • P!help")
        await msg.channel.send(embed=e)
        return
    try:
        u = get_user(msg.author.id)
        sel = next((c for c in u["collection"] if c["id"] == u["selected"]), None)
        if sel and sel["level"] < MAX_LEVEL:
            sel["exp"] += random.randint(5, 15)
            while sel["exp"] >= exp_needed(sel["level"]) and sel["level"] < MAX_LEVEL:
                sel["exp"] -= exp_needed(sel["level"])
                sel["level"] += 1
                if sel["level"] >= MAX_LEVEL:
                    sel["level"] = MAX_LEVEL
                    sel["exp"] = 0
                await msg.channel.send(f"**{sel['full']}** naik ke Lv.{sel['level']}!")
            u["bp_exp"] = u.get("bp_exp", 0) + 2
            if u["bp_exp"] >= 100:
                u["bp_exp"] = 0
                u["bp_level"] = min(50, u.get("bp_level", 1) + 1)
                u["balance"] += 100
            save(u)
    except:
        pass

@bot.event
async def on_ready():
    print(f"READY! {bot.user}")
    await bot.change_presence(activity=discord.Game(name="P!help | Persona V20K"))

bot.run(TOKEN)
