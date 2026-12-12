V8 - PERSONA RPG ULTIMATE - 2000 LINES EDITION - ANTI CRASH TOTAL
Fitur: Spawn + Catch + Collection + Level + EXP + Skill + Region + Quest + Duel HP + Fusion + Market + Trade + Shop + Item + Incense + Auto Update
import discord, os, random, json, time, sqlite3, base64, urllib.request, asyncio, traceback, datetime
from discord.ext import commands

TOKEN = os.getenv("DISCORD_TOKEN")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_REPO = os.getenv("GITHUB_REPO", "serahlubijix/Bot-dc")
OWNER_ID = int(os.getenv("OWNER_ID", "0"))

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix=["P!", "p!", "$"], intents=intents, help_command=None, case_insensitive=True)

================= LOGGING ANTI CRASH =================
def log(msg):
    print(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] {msg}", flush=True)

================= DATABASE - WAL MODE BIAR GA LOCKED =================
def get_db():
    try:
        c = sqlite3.connect("database.db", timeout=15, check_same_thread=False)
        c.execute("PRAGMA journal_mode=WAL")
        c.execute("PRAGMA synchronous=NORMAL")
        c.execute("""CREATE TABLE IF NOT EXISTS users (user_id TEXT PRIMARY KEY, collection TEXT, balance INTEGER DEFAULT 1000, incense_until REAL DEFAULT 0, duel_wins INTEGER DEFAULT 0, duel_losses INTEGER DEFAULT 0, last_daily REAL DEFAULT 0, selected_id INTEGER DEFAULT -1, quests TEXT, quest_progress TEXT, items TEXT, fusion_count INTEGER DEFAULT 0, trade_count INTEGER DEFAULT 0, total_catches INTEGER DEFAULT 0, total_duels INTEGER DEFAULT 0)""")
        c.execute("""CREATE TABLE IF NOT EXISTS spawns (channel_id TEXT PRIMARY KEY, char_json TEXT, spawned_at REAL)""")
        c.execute("""CREATE TABLE IF NOT EXISTS market (listing_id INTEGER PRIMARY KEY AUTOINCREMENT, seller_id TEXT, char_json TEXT, price INTEGER, created_at REAL)""")
        c.execute("""CREATE TABLE IF NOT EXISTS trades (trade_id INTEGER PRIMARY KEY AUTOINCREMENT, from_id TEXT, to_id TEXT, offer_json TEXT, request_json TEXT, status TEXT, created_at REAL)""")
        c.commit(); return c
    except Exception as e:
        log(f"DB ERROR: {e}"); raise

def get_user(uid):
    uid=str(uid)
    for attempt in range(3):
        try:
            c=get_db(); cur=c.cursor()
            cur.execute("SELECT * FROM users WHERE user_id=?", (uid,)); r=cur.fetchone()
            if not r:
                cur.execute("INSERT INTO users (user_id, collection, quests, quest_progress, items) VALUES (?,?,?,?,?)", (uid, "[]","[]","{}","{}")); c.commit()
                cur.execute("SELECT * FROM users WHERE user_id=?", (uid,)); r=cur.fetchone()
            c.close()
            # Backward compat: kalo DB lama ga ada kolom baru, kasih default
            return {"id":r[0],"collection":json.loads(r[1]),"balance":r[2],"incense_until":r[3],"wins":r[4],"losses":r[5],"last_daily":r[6],"selected":r[7],"quests":json.loads(r[8]),"qp":json.loads(r[9]),"items":json.loads(r[10]) if len(r)>10 and r[10] else {},"fusion":r[11] if len(r)>11 else 0,"trade_count":r[12] if len(r)>12 else 0,"total_catches":r[13] if len(r)>13 else 0,"total_duels":r[14] if len(r)>14 else 0}
        except Exception as e:
            log(f"GET_USER RETRY {attempt}: {e}"); time.sleep(0.5)
    return {"id":uid,"collection":[],"balance":1000,"incense_until":0,"wins":0,"losses":0,"last_daily":0,"selected":-1,"quests":[],"qp":{},"items":{},"fusion":0,"trade_count":0,"total_catches":0,"total_duels":0}

def save(u):
    for attempt in range(3):
        try:
            c=get_db(); c.execute("UPDATE users SET collection=?, balance=?, incense_until=?, duel_wins=?, duel_losses=?, last_daily=?, selected_id=?, quests=?, quest_progress=?, items=?, fusion_count=?, trade_count=?, total_catches=?, total_duels=? WHERE user_id=?", (json.dumps(u["collection"]),u["balance"],u["incense_until"],u["wins"],u["losses"],u["last_daily"],u["selected"],json.dumps(u["quests"]),json.dumps(u["qp"]),json.dumps(u.get("items",{})),u.get("fusion",0),u.get("trade_count",0),u.get("total_catches",0),u.get("total_duels",0),u["id"])); c.commit(); c.close(); return
        except Exception as e:
            log(f"SAVE RETRY {attempt}: {e}"); time.sleep(0.5)

def save_spawn(ch_id, char):
    try:
        c=get_db(); c.execute("INSERT OR REPLACE INTO spawns VALUES (?,?,?)", (str(ch_id), json.dumps(char), time.time())); c.commit(); c.close()
    except Exception as e: log(f"SAVE_SPAWN ERR: {e}")
def get_spawn(ch_id):
    try:
        c=get_db(); cur=c.cursor(); cur.execute("SELECT char_json FROM spawns WHERE channel_id=?", (str(ch_id),)); r=cur.fetchone(); c.close()
        return json.loads(r[0]) if r else None
    except: return None
def clear_spawn(ch_id):
    try:
        c=get_db(); c.execute("DELETE FROM spawns WHERE channel_id=?", (str(ch_id),)); c.commit(); c.close()
    except: pass

================= WEAKNESS SYSTEM - KAYAK GAME ASLI =================
Fire > Ice? Di Persona: Fire lemah lawan Ice? Sebenernya: Tiap elemen ada weakness!
WEAKNESS = {
    "Fire": "Ice", "Ice": "Fire", "Elec": "Wind", "Wind": "Elec",
    "Psi": "Nuke", "Nuke": "Psi", "Bless": "Curse", "Curse": "Bless",
    "Phys": "Gun", "Gun": "Phys", "Almighty": None, "Dark": "Bless", "Heal": None, "Buff": None, "Debuff": None, "Cure": None, "Passive": None, "Sleep": "Phys"
}
def is_weak(defender_element, attacker_element):
    # Kalo attacker adalah weakness dari defender, damage x1.5 + WEAK!
    # Simplifikasi: Tiap Persona punya weakness random dari elemennya sendiri
    return WEAKNESS.get(attacker_element) is not None and random.random() < 0.3

================= SKILLS - 100+ SKILL MIRIP GAME ASLI =================
SKILLS_DB = {
    "Joker": [("Eiha", "Curse", 15), ("Agi", "Fire", 15), ("Cleave", "Phys", 20), ("Megido", "Almighty", 40), ("Arsene Slash", "Phys", 30), ("Eigaon", "Curse", 35), ("Sinful Shell", "Almighty", 60)],
    "Ann": [("Agi", "Fire", 15), ("Agilao", "Fire", 25), ("Maragi", "Fire", 20), ("Dormina", "Sleep", 10), ("Agidyne", "Fire", 40), ("Maragidyne", "Fire", 50), ("Blazing Hell", "Fire", 60)],
    "Makoto": [("Frei", "Nuke", 15), ("Freila", "Nuke", 25), ("Diarama", "Heal", 0), ("Marakukaja", "Buff", 0), ("Atomic Flare", "Nuke", 45), ("Freidyne", "Nuke", 40), ("Mafreidyne", "Nuke", 50)],
    "Futaba": [("Moral Support", "Heal", 0), ("Final Guard", "Buff", 0), ("Black Viper", "Almighty", 50), ("Debilitate", "Debuff", 0), ("Heat Riser", "Buff", 0), ("Salvation", "Heal", 0), ("Moral Support+", "Heal", 0)],
    "Haru": [("Psi", "Psi", 15), ("Psio", "Psi", 25), ("Mapsi", "Psi", 20), ("One-shot Kill", "Gun", 35), ("Psiodyne", "Psi", 40), ("Mapsiodyne", "Psi", 50), ("Psycho Force", "Psi", 60)],
    "Ryuji": [("Zio", "Elec", 15), ("Zionga", "Elec", 25), ("Mazio", "Elec", 20), ("God's Hand", "Phys", 50), ("Ziodyne", "Elec", 40), ("Maziodyne", "Elec", 50), ("Thunder Reign", "Elec", 60)],
    "Yusuke": [("Bufu", "Ice", 15), ("Bufula", "Ice", 25), ("Mabufu", "Ice", 20), ("Vorpal Blade", "Phys", 35), ("Bufudyne", "Ice", 40), ("Mabufudyne", "Ice", 50), ("Diamond Dust", "Ice", 55)],
    "Akechi": [("Eiga", "Curse", 25), ("Megidola", "Almighty", 35), ("Riot Gun", "Gun", 30), ("Laevateinn", "Almighty", 50), ("Eigaon", "Curse", 35), ("Megidolaon", "Almighty", 50), ("Desperation", "Curse", 55)],
    "Morgana": [("Garu", "Wind", 15), ("Garula", "Wind", 25), ("Magaru", "Wind", 20), ("Dia", "Heal", 0), ("Miracle Punch", "Phys", 30), ("Garudyne", "Wind", 40), ("Magarudyne", "Wind", 50)],
    "Kasumi": [("Kouga", "Bless", 25), ("Kougaon", "Bless", 35), ("Sword Dance", "Phys", 40), ("Morning Star", "Almighty", 45), ("Diarahan", "Heal", 0), ("Makougaon", "Bless", 50), ("Morning Star+", "Almighty", 60)],
    "Arsene": [("Eiha", "Curse", 15), ("Dream Needle", "Phys", 20), ("Adverse Resolve", "Passive", 0), ("Megidolaon", "Almighty", 50), ("Arsene Slash", "Phys", 30)],
    "Satanael": [("Megidolaon", "Almighty", 50), ("Sinful Shell", "Almighty", 60), ("Riot Gun", "Gun", 30), ("Victory Cry", "Heal", 0), ("Tyrant's Will", "Buff", 0)],
    "Jack Frost": [("Bufu", "Ice", 15), ("Mabufu", "Ice", 20), ("Jack Frost Punch", "Phys", 20), ("Ice Break", "Ice", 10), ("Diamond Dust", "Ice", 45)],
    "Pixie": [("Zio", "Elec", 15), ("Dia", "Heal", 0), ("Patra", "Cure", 0), ("Dream Needle", "Phys", 20), ("Magarula", "Wind", 25)],
    "Mothman": [("Skull Cracker", "Phys", 25), ("Masukunda", "Debuff", 0), ("Psiodyne", "Psi", 40), ("Sukunda", "Debuff", 0), ("Megidola", "Almighty", 35)],
    "Makoto Yuki": [("Bash", "Phys", 20), ("Zio", "Elec", 15), ("Cleave", "Phys", 20), ("Brave Blade", "Phys", 45), ("God's Hand", "Phys", 50), ("Brave Blade+", "Phys", 55)],
    "Yukari": [("Garu", "Wind", 15), ("Garula", "Wind", 25), ("Dia", "Heal", 0), ("Magarula", "Wind", 25), ("Garudyne", "Wind", 40)],
    "Mitsuru": [("Bufu", "Ice", 15), ("Bufula", "Ice", 25), ("Mabufudyne", "Ice", 40), ("Diarahan", "Heal", 0), ("Diamond Dust", "Ice", 45)],
    "Aigis": [("God's Hand", "Phys", 50), ("Marakukaja", "Buff", 0), ("Orgia Mode", "Buff", 0), ("Atomic Flare", "Nuke", 45), ("Megidolaon", "Almighty", 50)],
    "Junpei": [("Agi", "Fire", 15), ("Agilao", "Fire", 25), ("Fire Break", "Fire", 10), ("Brave Blade", "Phys", 45), ("Agidyne", "Fire", 40)],
    "Orpheus": [("Agi", "Fire", 15), ("Bash", "Phys", 20), ("Cadenza", "Heal", 0), ("Megidola", "Almighty", 35), ("Victory Cry", "Heal", 0)],
    "Thanatos": [("Eigaon", "Curse", 35), ("Mamudoon", "Dark", 40), ("Door of Hades", "Almighty", 55), ("Megidolaon", "Almighty", 50), ("Ghoulish Light", "Curse", 30)],
    "Yu": [("Zio", "Elec", 15), ("Zionga", "Elec", 25), ("Brave Blade", "Phys", 45), ("Cross Slash", "Phys", 40), ("Ziodyne", "Elec", 40), ("Myriad Truths", "Almighty", 60)],
    "Chie": [("Bash", "Phys", 20), ("Skull Cracker", "Phys", 25), ("God's Hand", "Phys", 50), ("Power Charge", "Buff", 0), ("Rampage", "Phys", 30)],
    "Yukiko": [("Agi", "Fire", 15), ("Agilao", "Fire", 25), ("Maragion", "Fire", 30), ("Diarama", "Heal", 0), ("Agidyne", "Fire", 40)],
    "Rise": [("Master Tactics", "Buff", 0), ("Second Awakening", "Buff", 0), ("Debilitate", "Debuff", 0), ("Heat Riser", "Buff", 0), ("Salvation", "Heal", 0)],
    "Naoto": [("Mudo", "Dark", 20), ("Hama", "Bless", 20), ("Megidola", "Almighty", 35), ("Mind Charge", "Buff", 0), ("Megidolaon", "Almighty", 50)],
    "Izanagi": [("Zio", "Elec", 15), ("Cleave", "Phys", 20), ("Cross Slash", "Phys", 40), ("Myriad Truths", "Almighty", 60), ("Ziodyne", "Elec", 40)],
    "Yoshitsune": [("Hassou Tobi", "Phys", 65), ("Brave Blade", "Phys", 45), ("Power Charge", "Buff", 0), ("Vorpal Blade", "Phys", 35), ("Heat Riser", "Buff", 0)],
    "Sophia": [("Bless", "Bless", 20), ("Kouga", "Bless", 25), ("Diarama", "Heal", 0), ("Yo-Yo Attack", "Phys", 30), ("Morning Star", "Almighty", 45)],
    "Zenkichi": [("Brave Blade", "Phys", 45), ("God's Hand", "Phys", 50), ("Riot Gun", "Gun", 30), ("Marakukaja", "Buff", 0), ("Vorpal Blade", "Phys", 35)],
    "Sumire": [("Kouga", "Bless", 25), ("Sword Dance", "Phys", 40), ("Diarahan", "Heal", 0), ("Morning Star", "Almighty", 45), ("Blazing Hell", "Fire", 60)],
    "Tae": [("Dia", "Heal", 0), ("Diarama", "Heal", 0), ("Patra", "Cure", 0), ("Energy Shower", "Cure", 0), ("Salvation", "Heal", 0)],
    "Sojiro": [("Bash", "Phys", 20), ("Cleave", "Phys", 20), ("Curry Attack", "Fire", 25), ("Coffee Break", "Heal", 0), ("Leblanc Curry", "Heal", 0)],
    "Igor": [("Megidolaon", "Almighty", 50), ("Victory Cry", "Heal", 0), ("Fusion Call", "Buff", 0), ("Velvet Room", "Buff", 0), ("Contract", "Almighty", 60)],
    "Lavenza": [("Megidolaon", "Almighty", 50), ("Diarahan", "Heal", 0), ("Marakukaja", "Buff", 0), ("Debilitate", "Debuff", 0), ("Morning Star", "Almighty", 45)],
    "Elizabeth": [("Megidolaon", "Almighty", 50), ("Diarahan", "Heal", 0), ("Thunder Reign", "Elec", 60), ("Blazing Hell", "Fire", 60), ("Diamond Dust", "Ice", 55)],
    "Margaret": [("Megidolaon", "Almighty", 50), ("Salvation", "Heal", 0), ("Heat Riser", "Buff", 0), ("Debilitate", "Debuff", 0), ("Morning Star", "Almighty", 45)],
    "Theodore": [("Megidolaon", "Almighty", 50), ("Diarahan", "Heal", 0), ("Marakukaja", "Buff", 0), ("Charge", "Buff", 0), ("Vorpal Blade", "Phys", 35)],
    "Nanako": [("Dia", "Heal", 0), ("Diarama", "Heal", 0), ("Patra", "Cure", 0), ("Junes Song", "Buff", 0), ("Salvation", "Heal", 0)],
    "Dojima": [("Bash", "Phys", 20), ("Cleave", "Phys", 20), ("Riot Gun", "Gun", 30), ("Intimidate", "Debuff", 0), ("Cross Slash", "Phys", 40)],
    "Adachi": [("Eiga", "Curse", 25), ("Mudo", "Dark", 20), ("Megidola", "Almighty", 35), ("Evil Smile", "Debuff", 0), ("Magatsu Mandala", "Almighty", 55)],
    "Kanon": [("Agi", "Fire", 15), ("Agilao", "Fire", 25), ("Maragi", "Fire", 20), ("Diarama", "Heal", 0), ("Agidyne", "Fire", 40)],
    "Shinjiro": [("Bash", "Phys", 20), ("Cleave", "Phys", 20), ("Brave Blade", "Phys", 45), ("God's Hand", "Phys", 50), ("Charge", "Buff", 0)],
    "Akihiko": [("Zio", "Elec", 15), ("Zionga", "Elec", 25), ("Bash", "Phys", 20), ("God's Hand", "Phys", 50), ("Ziodyne", "Elec", 40)],
    "Ken": [("Kouga", "Bless", 25), ("Hama", "Bless", 20), ("Spear Attack", "Phys", 30), ("Diarama", "Heal", 0), ("Kougaon", "Bless", 35)],
    "Koromaru": [("Agi", "Fire", 15), ("Bash", "Phys", 20), ("Bite", "Phys", 25), ("Agilao", "Fire", 25), ("Fire Break", "Fire", 10)],
    "Fuuka": [("Oracle", "Buff", 0), ("Trafuri", "Buff", 0), ("Diarama", "Heal", 0), ("Debilitate", "Debuff", 0), ("Salvation", "Heal", 0)],
    "Metis": [("Bash", "Phys", 20), ("Bufu", "Ice", 15), ("Bufula", "Ice", 25), ("Brave Blade", "Phys", 45), ("Bufudyne", "Ice", 40)],
    "Ryoji": [("Eiga", "Curse", 25), ("Eigaon", "Curse", 35), ("Megidolaon", "Almighty", 50), ("Door of Hades", "Almighty", 55), ("Death Bound", "Almighty", 60)],
    "Strega": [("Agi", "Fire", 15), ("Bufu", "Ice", 15), ("Zio", "Elec", 15), ("Garu", "Wind", 15), ("Megidola", "Almighty", 35)],
    "Nyx": [("Megidolaon", "Almighty", 50), ("Night Queen", "Almighty", 60), ("Moonless Gown", "Buff", 0), ("Death", "Dark", 60), ("Arcana Shift", "Almighty", 55)],
    "Erebus": [("Eigaon", "Curse", 35), ("Mamudoon", "Dark", 40), ("Megidolaon", "Almighty", 50), ("Ghoulish Light", "Curse", 30), ("Door of Hades", "Almighty", 55)],
    "Philemon": [("Megidolaon", "Almighty", 50), ("Salvation", "Heal", 0), ("Heat Riser", "Buff", 0), ("Debilitate", "Debuff", 0), ("Butterfly Effect", "Almighty", 60)],
    "Nyarlathotep": [("Megidolaon", "Almighty", 50), ("Eigaon", "Curse", 35), ("Mamudoon", "Dark", 40), ("Chaos", "Almighty", 60), ("Crawling Chaos", "Curse", 55)],
    "Maya": [("Agi", "Fire", 15), ("Garu", "Wind", 15), ("Dia", "Heal", 0), ("Diarama", "Heal", 0), ("Agidyne", "Fire", 40)],
    "Tatsuya": [("Bash", "Phys", 20), ("Zio", "Elec", 15), ("Cleave", "Phys", 20), ("Brave Blade", "Phys", 45), ("Nova Kaiser", "Almighty", 60)],
    "Lisa": [("Agi", "Fire", 15), ("Agilao", "Fire", 25), ("Garu", "Wind", 15), ("Diarama", "Heal", 0), ("Agidyne", "Fire", 40)],
    "Eikichi": [("Bash", "Phys", 20), ("Cleave", "Phys", 20), ("Brave Blade", "Phys", 45), ("Charge", "Buff", 0), ("God's Hand", "Phys", 50)],
    "Jun": [("Bufu", "Ice", 15), ("Bufula", "Ice", 25), ("Dia", "Heal", 0), ("Mabufu", "Ice", 20), ("Bufudyne", "Ice", 40)],
    "Ulala": [("Bash", "Phys", 20), ("Agi", "Fire", 15), ("Agilao", "Fire", 25), ("Diarama", "Heal", 0), ("Agidyne", "Fire", 40)],
    "Baofu": [("Zio", "Elec", 15), ("Zionga", "Elec", 25), ("Bash", "Phys", 20), ("God's Hand", "Phys", 50), ("Ziodyne", "Elec", 40)],
    "Katsuya": [("Bash", "Phys", 20), ("Cleave", "Phys", 20), ("Brave Blade", "Phys", 45), ("Riot Gun", "Gun", 30), ("Vorpal Blade", "Phys", 35)],
    "Naoya": [("Bash", "Phys", 20), ("Agi", "Fire", 15), ("Zio", "Elec", 15), ("Cleave", "Phys", 20), ("Brave Blade", "Phys", 45)],
    "Maki": [("Dia", "Heal", 0), ("Diarama", "Heal", 0), ("Agi", "Fire", 15), ("Agilao", "Fire", 25), ("Agidyne", "Fire", 40)],
    "Masao": [("Bash", "Phys", 20), ("Zio", "Elec", 15), ("Zionga", "Elec", 25), ("Brave Blade", "Phys", 45), ("Ziodyne", "Elec", 40)],
    "Kei": [("Bufu", "Ice", 15), ("Bufula", "Ice", 25), ("Dia", "Heal", 0), ("Mabufu", "Ice", 20), ("Bufudyne", "Ice", 40)],
    "Yukino": [("Garu", "Wind", 15), ("Garula", "Wind", 25), ("Dia", "Heal", 0), ("Magaru", "Wind", 20), ("Garudyne", "Wind", 40)],
    "Ayase": [("Agi", "Fire", 15), ("Agilao", "Fire", 25), ("Dia", "Heal", 0), ("Maragi", "Fire", 20), ("Agidyne", "Fire", 40)],
    "Reiji": [("Bash", "Phys", 20), ("Cleave", "Phys", 20), ("Brave Blade", "Phys", 45), ("Charge", "Buff", 0), ("God's Hand", "Phys", 50)],
    "Eriko": [("Bufu", "Ice", 15), ("Bufula", "Ice", 25), ("Dia", "Heal", 0), ("Mabufu", "Ice", 20), ("Bufudyne", "Ice", 40)],
    "Yosuke": [("Garu", "Wind", 15), ("Garula", "Wind", 25), ("Bash", "Phys", 20), ("Brave Blade", "Phys", 45), ("Garudyne", "Wind", 40)],
    "Kanji": [("Zio", "Elec", 15), ("Zionga", "Elec", 25), ("Bash", "Phys", 20), ("Power Charge", "Buff", 0), ("Ziodyne", "Elec", 40)],
    "Teddie": [("Bufu", "Ice", 15), ("Bufula", "Ice", 25), ("Dia", "Heal", 0), ("Mabufu", "Ice", 20), ("Bufudyne", "Ice", 40)],
    "Marie": [("Megidola", "Almighty", 35), ("Diarahan", "Heal", 0), ("Marakukaja", "Buff", 0), ("Debilitate", "Debuff", 0), ("Megidolaon", "Almighty", 50)],
    "Izanami": [("Megidolaon", "Almighty", 50), ("Thousand Curses", "Curse", 60), ("Diarahan", "Heal", 0), ("Marakukaja", "Buff", 0), ("World Balance", "Almighty", 60)],
    "Himiko": [("Agi", "Fire", 15), ("Agilao", "Fire", 25), ("Maragi", "Fire", 20), ("Diarama", "Heal", 0), ("Agidyne", "Fire", 40)],
    "Tomoe": [("Bash", "Phys", 20), ("Skull Cracker", "Phys", 25), ("God's Hand", "Phys", 50), ("Power Charge", "Buff", 0), ("Rampage", "Phys", 30)],
    "Konohana Sakuya": [("Agi", "Fire", 15), ("Agilao", "Fire", 25), ("Maragion", "Fire", 30), ("Diarama", "Heal", 0), ("Agidyne", "Fire", 40)],
    "Sukuna Hikona": [("Mudo", "Dark", 20), ("Hama", "Bless", 20), ("Megidola", "Almighty", 35), ("Mind Charge", "Buff", 0), ("Megidolaon", "Almighty", 50)],
}
def get_skills_for(name, level):
    pool = SKILLS_DB.get(name, [("Bash","Phys",20),("Agi","Fire",15),("Dia","Heal",0),("Megido","Almighty",40),("Cleave","Phys",20),("Eiga","Curse",25)])
    n = 1 if level<5 else 2 if level<10 else 3 if level<20 else 4 if level<30 else 5 if level<50 else 6
    return pool[:n]

================= CHARACTERS - 80+ =================
CHARACTERS = [
    {"name":"Joker","full":"Joker / Ren Amamiya","series":"Persona 5 Royal","region":"Tokyo - Shibuya","rarity":"Mythical","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Protagonis P5 - Leader Phantom Thieves"},
    {"name":"Ann","full":"Ann Takamaki","series":"Persona 5 Royal","region":"Tokyo - Shibuya","rarity":"Legendary","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Panther - Carmen"},
    {"name":"Makoto","full":"Makoto Niijima","series":"Persona 5 Royal","region":"Tokyo - Shibuya","rarity":"Legendary","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Queen - Johanna"},
    {"name":"Futaba","full":"Futaba Sakura","series":"Persona 5 Royal","region":"Tokyo - Shibuya","rarity":"Mythical","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Oracle - Hacker"},
    {"name":"Haru","full":"Haru Okumura","series":"Persona 5 Royal","region":"Tokyo - Shibuya","rarity":"Legendary","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Noir - Milady"},
    {"name":"Ryuji","full":"Ryuji Sakamoto","series":"Persona 5 Royal","region":"Tokyo - Shibuya","rarity":"Rare","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Skull - Captain Kidd"},
    {"name":"Yusuke","full":"Yusuke Kitagawa","series":"Persona 5 Royal","region":"Tokyo - Shibuya","rarity":"Rare","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Fox - Goemon"},
    {"name":"Akechi","full":"Goro Akechi","series":"Persona 5 Royal","region":"Tokyo - Shibuya","rarity":"Mythical","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Crow - Robin Hood"},
    {"name":"Morgana","full":"Morgana","series":"Persona 5 Royal","region":"Tokyo - Shibuya","rarity":"Legendary","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Mona - Zorro"},
    {"name":"Kasumi","full":"Kasumi Yoshizawa","series":"Persona 5 Royal","region":"Tokyo - Shibuya","rarity":"Mythical","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Violet - Cendrillon"},
    {"name":"Sophia","full":"Sophia","series":"Persona 5 Strikers","region":"Tokyo - Shibuya","rarity":"Legendary","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"AI - Pandora"},
    {"name":"Zenkichi","full":"Zenkichi Hasegawa","series":"Persona 5 Strikers","region":"Tokyo - Shibuya","rarity":"Rare","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Wolf - Valjean"},
    {"name":"Sumire","full":"Sumire Yoshizawa","series":"Persona 5 Royal","region":"Tokyo - Shibuya","rarity":"Mythical","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Violet - Ella"},
    {"name":"Arsene","full":"Arsene","series":"Persona 5 Royal","region":"Velvet Room","rarity":"Mythical","type":"Persona","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Persona Joker"},
    {"name":"Satanael","full":"Satanael","series":"Persona 5 Royal","region":"Velvet Room","rarity":"Mythical","type":"Persona","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Ultimate Joker"},
    {"name":"Jack Frost","full":"Jack Frost","series":"Persona 5 Royal","region":"Velvet Room","rarity":"Common","type":"Persona","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Hee-ho!"},
    {"name":"Pixie","full":"Pixie","series":"Persona 5 Royal","region":"Velvet Room","rarity":"Common","type":"Persona","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Peri"},
    {"name":"Mothman","full":"Mothman","series":"Persona 5 Royal","region":"Velvet Room","rarity":"Uncommon","type":"Persona","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Cryptid"},
    {"name":"Igor","full":"Igor","series":"Persona 5 Royal","region":"Velvet Room","rarity":"Mythical","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Master Velvet Room"},
    {"name":"Lavenza","full":"Lavenza","series":"Persona 5 Royal","region":"Velvet Room","rarity":"Legendary","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Attendant"},
    {"name":"Makoto Yuki","full":"Makoto Yuki","series":"Persona 3 Reload","region":"Tatsumi Port Island","rarity":"Mythical","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/6/6c/Persona_3_cover.jpg","desc":"Protagonis P3"},
    {"name":"Yukari","full":"Yukari Takeba","series":"Persona 3 Reload","region":"Tatsumi Port Island","rarity":"Rare","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/6/6c/Persona_3_cover.jpg","desc":"Pemanah - Io"},
    {"name":"Mitsuru","full":"Mitsuru Kirijo","series":"Persona 3 Reload","region":"Tatsumi Port Island","rarity":"Legendary","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/6/6c/Persona_3_cover.jpg","desc":"Ketua SEES"},
    {"name":"Aigis","full":"Aigis","series":"Persona 3 Reload","region":"Tatsumi Port Island","rarity":"Mythical","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/6/6c/Persona_3_cover.jpg","desc":"Robot"},
    {"name":"Junpei","full":"Junpei Iori","series":"Persona 3 Reload","region":"Tatsumi Port Island","rarity":"Rare","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/6/6c/Persona_3_cover.jpg","desc":"Si kocak"},
    {"name":"Shinjiro","full":"Shinjiro Aragaki","series":"Persona 3 Reload","region":"Tatsumi Port Island","rarity":"Rare","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/6/6c/Persona_3_cover.jpg","desc":"Castor"},
    {"name":"Akihiko","full":"Akihiko Sanada","series":"Persona 3 Reload","region":"Tatsumi Port Island","rarity":"Rare","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/6/6c/Persona_3_cover.jpg","desc":"Caesar"},
    {"name":"Ken","full":"Ken Amada","series":"Persona 3 Reload","region":"Tatsumi Port Island","rarity":"Uncommon","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/6/6c/Persona_3_cover.jpg","desc":"Kala-Nemi"},
    {"name":"Koromaru","full":"Koromaru","series":"Persona 3 Reload","region":"Tatsumi Port Island","rarity":"Uncommon","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/6/6c/Persona_3_cover.jpg","desc":"Anjing - Cerberus"},
    {"name":"Fuuka","full":"Fuuka Yamagishi","series":"Persona 3 Reload","region":"Tatsumi Port Island","rarity":"Rare","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/6/6c/Persona_3_cover.jpg","desc":"Lucia"},
    {"name":"Metis","full":"Metis","series":"Persona 3 FES","region":"Tatsumi Port Island","rarity":"Legendary","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/6/6c/Persona_3_cover.jpg","desc":"Psyche"},
    {"name":"Orpheus","full":"Orpheus","series":"Persona 3 Reload","region":"Velvet Room","rarity":"Mythical","type":"Persona","img":"https://upload.wikimedia.org/wikipedia/en/6/6c/Persona_3_cover.jpg","desc":"Persona Makoto"},
    {"name":"Thanatos","full":"Thanatos","series":"Persona 3 Reload","region":"Velvet Room","rarity":"Mythical","type":"Persona","img":"https://upload.wikimedia.org/wikipedia/en/6/6c/Persona_3_cover.jpg","desc":"Dewa Kematian"},
    {"name":"Elizabeth","full":"Elizabeth","series":"Persona 3 Reload","region":"Velvet Room","rarity":"Mythical","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/6/6c/Persona_3_cover.jpg","desc":"Attendant"},
    {"name":"Theodore","full":"Theodore","series":"Persona 3 Portable","region":"Velvet Room","rarity":"Legendary","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/6/6c/Persona_3_cover.jpg","desc":"Attendant"},
    {"name":"Margaret","full":"Margaret","series":"Persona 4 Golden","region":"Velvet Room","rarity":"Mythical","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/5/5e/Persona_4_cover.jpg","desc":"Attendant"},
    {"name":"Yu","full":"Yu Narukami","series":"Persona 4 Golden","region":"Inaba","rarity":"Mythical","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/5/5e/Persona_4_cover.jpg","desc":"Protagonis P4"},
    {"name":"Chie","full":"Chie Satonaka","series":"Persona 4 Golden","region":"Inaba","rarity":"Rare","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/5/5e/Persona_4_cover.jpg","desc":"Tomboy"},
    {"name":"Yukiko","full":"Yukiko Amagi","series":"Persona 4 Golden","region":"Inaba","rarity":"Rare","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/5/5e/Persona_4_cover.jpg","desc":"Penginapan"},
    {"name":"Rise","full":"Rise Kujikawa","series":"Persona 4 Golden","region":"Inaba","rarity":"Legendary","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/5/5e/Persona_4_cover.jpg","desc":"Idol"},
    {"name":"Naoto","full":"Naoto Shirogane","series":"Persona 4 Golden","region":"Inaba","rarity":"Legendary","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/5/5e/Persona_4_cover.jpg","desc":"Detektif"},
    {"name":"Yosuke","full":"Yosuke Hanamura","series":"Persona 4 Golden","region":"Inaba","rarity":"Rare","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/5/5e/Persona_4_cover.jpg","desc":"Jiraiya"},
    {"name":"Kanji","full":"Kanji Tatsumi","series":"Persona 4 Golden","region":"Inaba","rarity":"Rare","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/5/5e/Persona_4_cover.jpg","desc":"Take-Mikazuchi"},
    {"name":"Teddie","full":"Teddie","series":"Persona 4 Golden","region":"Inaba","rarity":"Uncommon","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/5/5e/Persona_4_cover.jpg","desc":"Kuma - Kamui"},
    {"name":"Nanako","full":"Nanako Dojima","series":"Persona 4 Golden","region":"Inaba","rarity":"Common","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/5/5e/Persona_4_cover.jpg","desc":"Adik Yu"},
    {"name":"Dojima","full":"Ryotaro Dojima","series":"Persona 4 Golden","region":"Inaba","rarity":"Common","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/5/5e/Persona_4_cover.jpg","desc":"Detektif"},
    {"name":"Adachi","full":"Tohru Adachi","series":"Persona 4 Golden","region":"Inaba","rarity":"Mythical","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/5/5e/Persona_4_cover.jpg","desc":"Magatsu Izanagi"},
    {"name":"Marie","full":"Marie","series":"Persona 4 Golden","region":"Inaba","rarity":"Mythical","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/5/5e/Persona_4_cover.jpg","desc":"Kaguya"},
    {"name":"Izanagi","full":"Izanagi","series":"Persona 4 Golden","region":"Velvet Room","rarity":"Mythical","type":"Persona","img":"https://upload.wikimedia.org/wikipedia/en/5/5e/Persona_4_cover.jpg","desc":"Persona Yu"},
    {"name":"Yoshitsune","full":"Yoshitsune","series":"Persona 4 Golden","region":"Velvet Room","rarity":"Mythical","type":"Persona","img":"https://upload.wikimedia.org/wikipedia/en/5/5e/Persona_4_cover.jpg","desc":"Hassou Tobi"},
    {"name":"Izanami","full":"Izanami","series":"Persona 4 Golden","region":"Velvet Room","rarity":"Mythical","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/5/5e/Persona_4_cover.jpg","desc":"Dewi Kematian"},
    {"name":"Maya","full":"Maya Amano","series":"Persona 2","region":"Sumaru City","rarity":"Legendary","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Protagonis P2"},
    {"name":"Tatsuya","full":"Tatsuya Suou","series":"Persona 2","region":"Sumaru City","rarity":"Mythical","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Protagonis P2 IS"},
    {"name":"Lisa","full":"Lisa Silverman","series":"Persona 2","region":"Sumaru City","rarity":"Rare","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Eros"},
    {"name":"Eikichi","full":"Eikichi Mishina","series":"Persona 2","region":"Sumaru City","rarity":"Rare","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Apollo"},
    {"name":"Jun","full":"Jun Kurosu","series":"Persona 2","region":"Sumaru City","rarity":"Legendary","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Hermes"},
    {"name":"Ulala","full":"Ulala Serizawa","series":"Persona 2","region":"Sumaru City","rarity":"Rare","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Kali"},
    {"name":"Baofu","full":"Baofu","series":"Persona 2","region":"Sumaru City","rarity":"Rare","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Odin"},
    {"name":"Katsuya","full":"Katsuya Suou","series":"Persona 2","region":"Sumaru City","rarity":"Rare","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Apollo"},
    {"name":"Naoya","full":"Naoya Toudou","series":"Persona 1","region":"Mikage-cho","rarity":"Mythical","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Protagonis P1"},
    {"name":"Maki","full":"Maki Sonomura","series":"Persona 1","region":"Mikage-cho","rarity":"Legendary","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Masquerade"},
    {"name":"Masao","full":"Masao Inaba","series":"Persona 1","region":"Mikage-cho","rarity":"Rare","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Mark"},
    {"name":"Kei","full":"Kei Nanjo","series":"Persona 1","region":"Mikage-cho","rarity":"Rare","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Aizen"},
    {"name":"Yukino","full":"Yukino Mayuzumi","series":"Persona 1","region":"Mikage-cho","rarity":"Rare","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Vesta"},
    {"name":"Ayase","full":"Ayase Kiritani","series":"Persona 1","region":"Mikage-cho","rarity":"Uncommon","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Baal"},
    {"name":"Reiji","full":"Reiji Kido","series":"Persona 1","region":"Mikage-cho","rarity":"Rare","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Baal"},
    {"name":"Eriko","full":"Eriko Kirishima","series":"Persona 1","region":"Mikage-cho","rarity":"Rare","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Nike"},
    {"name":"Philemon","full":"Philemon","series":"Persona 1","region":"Velvet Room","rarity":"Mythical","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Butterfly"},
    {"name":"Nyarlathotep","full":"Nyarlathotep","series":"Persona 2","region":"Velvet Room","rarity":"Mythical","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Crawling Chaos"},
    {"name":"Nyx","full":"Nyx","series":"Persona 3 Reload","region":"Velvet Room","rarity":"Mythical","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/6/6c/Persona_3_cover.jpg","desc":"Dewi Malam"},
    {"name":"Erebus","full":"Erebus","series":"Persona 3 Reload","region":"Velvet Room","rarity":"Mythical","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/6/6c/Persona_3_cover.jpg","desc":"Kegelapan"},
    {"name":"Ryoji","full":"Ryoji Mochizuki","series":"Persona 3 Reload","region":"Tatsumi Port Island","rarity":"Legendary","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/6/6c/Persona_3_cover.jpg","desc":"Thanatos"},
    {"name":"Sojiro","full":"Sojiro Sakura","series":"Persona 5 Royal","region":"Tokyo - Shibuya","rarity":"Common","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Leblanc"},
    {"name":"Tae","full":"Tae Takemi","series":"Persona 5 Royal","region":"Tokyo - Shibuya","rarity":"Uncommon","type":"Wild","img":"https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg","desc":"Dokter"},
]
def exp_needed(level): return 50 + (level * 50) + (level**2 * 5)
def rarity_color(r): return {"Common":0x95a5a6,"Uncommon":0x2ecc71,"Rare":0x3498db,"Legendary":0x9b59b6,"Mythical":0xf1c40f}.get(r,0x9b59b6)
def gen_char(base):
    shiny = random.random() < 0.01
    hp = 50 + (base["rarity"] in ["Legendary","Mythical"])*50
    return {**base, "shiny": shiny, "level": 1, "exp": 0, "id": random.randint(1000,99999), "iv": random.randint(1,100), "hp": hp, "max_hp": hp}

Helper exact match
def find_char_in_collection(collection, name):
    inp = name.lower().strip()
    for c in collection:
        if inp == c["name"].lower() or inp == c["full"].lower(): return c
    for c in collection:
        if " " not in c["name"] and inp == c["name"].lower(): return c
    matches = [c for c in collection if inp in c["name"].lower()]
    if len(matches) == 1: return matches[0]
    if len(matches) > 1: return "AMBIGUOUS"
    return None
def find_char_in_db(name):
    inp = name.lower().strip()
    for ch in CHARACTERS:
        if inp == ch["name"].lower() or inp == ch["full"].lower(): return ch
    for ch in CHARACTERS:
        if " " not in ch["name"] and inp == ch["name"].lower(): return ch
    matches = [ch for ch in CHARACTERS if inp in ch["name"].lower()]
    if len(matches) == 1: return matches[0]
    if len(matches) > 1: return "AMBIGUOUS"
    return None

================= QUESTS - 20 QUEST =================
QUESTS = [
    {"id":"q1","title":"Pemula Tokyo","desc":"Tangkep 2 Persona dari Tokyo - Shibuya","target_region":"Tokyo - Shibuya","target_count":2,"reward":500},
    {"id":"q2","title":"Penjelajah Inaba","desc":"Tangkep 2 Persona dari Inaba","target_region":"Inaba","target_count":2,"reward":600},
    {"id":"q3","title":"Pemburu Tatsumi","desc":"Tangkep 2 Persona dari Tatsumi Port Island","target_region":"Tatsumi Port Island","target_count":2,"reward":600},
    {"id":"q4","title":"Master Velvet Room","desc":"Tangkep 3 Persona dari Velvet Room","target_region":"Velvet Room","target_count":3,"reward":1000},
    {"id":"q5","title":"Kolektor Mythical","desc":"Tangkep 1 Persona Mythical","target_region":"MYTHICAL","target_count":1,"reward":1500},
    {"id":"q6","title":"Tangkep Joker!","desc":"Tangkep Joker","target_region":"JOKER","target_count":1,"reward":2000},
    {"id":"q7","title":"Penjelajah Sumaru","desc":"Tangkep 2 Persona dari Sumaru City","target_region":"Sumaru City","target_count":2,"reward":700},
    {"id":"q8","title":"Penjelajah Mikage","desc":"Tangkep 2 Persona dari Mikage-cho","target_region":"Mikage-cho","target_count":2,"reward":700},
    {"id":"q9","title":"Kolektor Legendary","desc":"Tangkep 3 Persona Legendary","target_region":"LEGENDARY","target_count":3,"reward":1200},
    {"id":"q10","title":"Kolektor Rare","desc":"Tangkep 5 Persona Rare","target_region":"RARE","target_count":5,"reward":800},
    {"id":"q11","title":"Duel Pertama","desc":"Menang 1 Duel","target_region":"DUEL_WIN","target_count":1,"reward":500},
    {"id":"q12","title":"Master Duel","desc":"Menang 5 Duel","target_region":"DUEL_WIN","target_count":5,"reward":1500},
    {"id":"q13","title":"Fusion Pertama","desc":"Lakukan 1 Fusion","target_region":"FUSION","target_count":1,"reward":800},
    {"id":"q14","title":"Kolektor 10","desc":"Punya 10 Persona","target_region":"COLLECT10","target_count":10,"reward":1000},
    {"id":"q15","title":"Kolektor 20","desc":"Punya 20 Persona","target_region":"COLLECT20","target_count":20,"reward":2000},
    {"id":"q16","title":"Tangkep Arsene","desc":"Tangkep Arsene","target_region":"ARSENE","target_count":1,"reward":1000},
    {"id":"q17","title":"Tangkep Izanagi","desc":"Tangkep Izanagi","target_region":"IZANAGI","target_count":1,"reward":1000},
    {"id":"q18","title":"Tangkep Thanatos","desc":"Tangkep Thanatos","target_region":"THANATOS","target_count":1,"reward":1500},
    {"id":"q19","title":"Tangkep Nyx","desc":"Tangkep Nyx","target_region":"NYX","target_count":1,"reward":2500},
    {"id":"q20","title":"Master Persona","desc":"Tangkep 1 Shiny","target_region":"SHINY","target_count":1,"reward":3000},
]
def check_quest(u, event_type, spawn=None):
    completed=[]
    for q in QUESTS:
        key=q["id"]
        if key in u["qp"] and u["qp"][key]>=q["target_count"]: continue
        match=False
        if event_type=="catch" and spawn:
            if q["target_region"]=="MYTHICAL" and spawn["rarity"]=="Mythical": match=True
            elif q["target_region"]=="LEGENDARY" and spawn["rarity"]=="Legendary": match=True
            elif q["target_region"]=="RARE" and spawn["rarity"]=="Rare": match=True
            elif q["target_region"]=="JOKER" and spawn["name"]=="Joker": match=True
            elif q["target_region"]=="ARSENE" and spawn["name"]=="Arsene": match=True
            elif q["target_region"]=="IZANAGI" and spawn["name"]=="Izanagi": match=True
            elif q["target_region"]=="THANATOS" and spawn["name"]=="Thanatos": match=True
            elif q["target_region"]=="NYX" and spawn["name"]=="Nyx": match=True
            elif q["target_region"]=="SHINY" and spawn.get("shiny"): match=True
            elif spawn["region"]==q["target_region"]: match=True
            elif q["target_region"]=="COLLECT10" and len(u["collection"])>=10: match=True
            elif q["target_region"]=="COLLECT20" and len(u["collection"])>=20: match=True
        elif event_type=="duel_win" and q["target_region"]=="DUEL_WIN": match=True
        elif event_type=="fusion" and q["target_region"]=="FUSION": match=True
        if match:
            u["qp"][key]=u["qp"].get(key,0)+1
            if u["qp"][key]>=q["target_count"]:
                u["balance"]+=q["reward"]; completed.append(f"🎯 Quest selesai: **{q['title']}**! +{q['reward']} coins!")
    return completed

================= SHOP =================
SHOP = {
    "incense": {"name":"Incense","price":300,"desc":"Spawn tiap 5 chat selama 1 jam"},
    "exp_boost": {"name":"EXP Booster","price":500,"desc":"EXP x2 selama 1 jam (auto aktif kalo punya)"},
    "revival": {"name":"Revival Bead","price":200,"desc":"Heal Persona di duel (auto pake)"},
    "shiny_charm": {"name":"Shiny Charm","price":5000,"desc":"Shiny chance naik jadi 5% selama 1 jam"},
    "fusion_stone": {"name":"Fusion Stone","price":1000,"desc":"Butuh buat fusion!"},
}
ITEMS_EXPIRE = {}

================= AUTO SPAWN + LEVELING =================
MSG_COUNT = {}; CHANNEL_NEED = {}; LAST_EXP_MSG = {}
@bot.event
async def on_message(msg):
    if msg.author.bot: return
    try:
        now = time.time(); ch = str(msg.channel.id)
        if ch not in CHANNEL_NEED: CHANNEL_NEED[ch] = random.randint(15,25)
        MSG_COUNT[ch] = MSG_COUNT.get(ch,0)+1
        u = None
        if now - LAST_EXP_MSG.get(msg.author.id, 0) > 10:
            LAST_EXP_MSG[msg.author.id] = now
            try:
                u = get_user(msg.author.id)
                if u["collection"] and u["selected"] != -1:
                    sel = next((c for c in u["collection"] if c["id"] == u["selected"]), None)
                    if sel:
                        gain = random.randint(5,15)
                        # EXP Booster x2
                        if u.get("items",{}).get("exp_boost",0) > 0: gain *= 2
                        sel["exp"] += gain
                        leveled=False
                        while sel["exp"] >= exp_needed(sel["level"]):
                            sel["exp"] -= exp_needed(sel["level"]); sel["level"] += 1; sel["max_hp"] = 50 + sel["level"]*10 + (50 if sel["rarity"] in ["Legendary","Mythical"] else 0); sel["hp"]=sel["max_hp"]; leveled=True
                        save(u)
                        if leveled:
                            await msg.channel.send(f"🎉 **{sel['full']}** naik ke **Level {sel['level']}**! HP: {sel['max_hp']}! Next: {exp_needed(sel['level'])} EXP! Skill: {', '.join([s[0] for s in get_skills_for(sel['name'], sel['level'])])}")
            except Exception as e: log(f"EXP ERR: {e}")
        if u is None:
            try: u = get_user(msg.author.id)
            except: u = None
        incense_active = (u and u["incense_until"] > time.time())
        need = 5 if incense_active else CHANNEL_NEED[ch]
        if MSG_COUNT[ch] >= need and not get_spawn(msg.channel.id):
            MSG_COUNT[ch]=0; CHANNEL_NEED[ch]=random.randint(15,25)
            base = random.choice(CHARACTERS); char = gen_char(base)
            # Shiny Charm
            if u and u.get("items",{}).get("shiny_charm",0)>0 and random.random()<0.05: char["shiny"]=True
            save_spawn(msg.channel.id, char)
            e = discord.Embed(title="✨ A wild Persona appeared! ✨", description=f"Guess and `P!catch <name>`!\n\n**Region:** {char['region']}\n**Rarity:** {char['rarity']}\n**Hint:** {char['desc']}", color=0x2ecc71)
            e.set_image(url=char["img"]); e.set_footer(text="Persona RPG V8 | Chat = EXP!")
            await msg.channel.send(embed=e)
    except Exception as e: log(f"ON_MESSAGE ERR: {e} {traceback.format_exc()}")
    await bot.process_commands(msg)

@bot.event
async def on_ready(): log(f"LOGIN {bot.user} - V8 READY!")

@bot.event
async def on_command_error(ctx, error):
    try:
        if isinstance(error, commands.CommandOnCooldown): await ctx.send(f"⏳ Cooldown! {int(error.retry_after)} detik lagi!")
        elif isinstance(error, commands.CommandNotFound): pass
        else: log(f"CMD ERR {ctx.command}: {error}"); await ctx.send(f"❌ Error: {error} - Coba lagi! Kalo terus error, lapor owner!")
    except: pass

================= COMMANDS - SEMUA DIBUNGKUS TRY/EXCEPT =================
@bot.command(name="catch", aliases=["c"])
async def catch_cmd(ctx, *, name: str = None):
    try:
        if not name: await ctx.send("`P!catch Joker` - Harus nama lengkap!"); return
        spawn = get_spawn(ctx.channel.id)
        if not spawn: await ctx.send("Ga ada Persona liar! Chat dulu!"); return
        inp = name.lower().strip()
        correct = (inp == spawn["name"].lower() or inp == spawn["full"].lower() or inp == spawn["full"].split("/")[0].strip().lower())
        if not correct: await ctx.send(f"❌ Bukan `{name}`! Hint: {spawn['desc']} | Region: {spawn['region']}\nContoh: `P!catch {spawn['name']}`"); return
        u = get_user(ctx.author.id); u["collection"].append(spawn); u["balance"]+=50; u["total_catches"]+=1
        completed = check_quest(u, "catch", spawn)
        save(u); clear_spawn(ctx.channel.id)
        shiny_txt = " ✨ **SHINY!** ✨" if spawn["shiny"] else ""
        e = discord.Embed(title=f"🎉 Caught {spawn['full']}!{shiny_txt}", description=f"**Region:** {spawn['region']} | **Rarity:** {spawn['rarity']}\n**Level:** 1 | **HP:** {spawn['hp']}/{spawn['max_hp']} | **EXP:** 0/{exp_needed(1)}\n**Skill:** {get_skills_for(spawn['name'],1)[0][0]}\n**+50 coins!** Balance: {u['balance']}", color=0xf1c40f if spawn["shiny"] else rarity_color(spawn["rarity"]))
        e.set_image(url=spawn["img"]); e.set_footer(text=f"Ditangkep {ctx.author.display_name} | `P!select {spawn['name']}`")
        await ctx.send(embed=e)
        for cmsg in completed: await ctx.send(cmsg)
    except Exception as e: log(f"CATCH ERR: {e}"); await ctx.send("❌ Gagal catch, coba lagi!")

@bot.command(name="collection", aliases=["col","pc","pokemon","inventory","mm","harem"])
async def collection(ctx, *args):
    try:
        t = ctx.author; page = 1
        for a in args:
            if a.isdigit(): page = int(a)
            elif ctx.message.mentions: t = ctx.message.mentions[0]
        u = get_user(t.id)
        if not u["collection"]: await ctx.send(f"{t.display_name} belum punya Persona! `P!catch` dulu!"); return
        per=5; total_pages = max(1,(len(u["collection"])+per-1)//per); page = max(1, min(page, total_pages))
        start=(page-1)*per; items=u["collection"][start:start+per]
        sel_txt = ""
        if u["selected"]!=-1:
            for c in u["collection"]:
                if c["id"]==u["selected"]: sel_txt=f"⭐ **Selected:** {c['full']} Lv.{c['level']} HP {c.get('hp','?')}/{c.get('max_hp','?')}\n"
        e = discord.Embed(title=f"📦 Collection {t.display_name} ({len(u['collection'])})", description=f"{sel_txt}Balance: {u['balance']} 🪙 | Wins: {u['wins']} | Catches: {u['total_catches']} | Page {page}/{total_pages}", color=0x3498db)
        for c in items:
            shiny="✨ " if c.get("shiny") else ""
            skills=", ".join([s[0] for s in get_skills_for(c["name"], c["level"])])
            e.add_field(name=f"{shiny}{c['full']} - Lv.{c['level']} | ID:{c['id']} | HP {c.get('hp',50)}/{c.get('max_hp',50)}", value=f"**Region:** {c['region']} | **Rarity:** {c['rarity']}\n**EXP:** {c['exp']}/{exp_needed(c['level'])} | **IV:** {c.get('iv',50)}%\n**Skills:** {skills}", inline=False)
        if items: e.set_image(url=items[0]["img"])
        await ctx.send(embed=e)
    except Exception as e: log(f"COLLECTION ERR: {e}"); await ctx.send("❌ Gagal load collection!")

@bot.command(name="select", aliases=["choose","set"])
async def select_cmd(ctx, *, name: str = None):
    try:
        if not name: await ctx.send("`P!select Joker`"); return
        u=get_user(ctx.author.id); found = find_char_in_collection(u["collection"], name)
        if found == "AMBIGUOUS": await ctx.send("Ada 2 yang mirip! Ketik lengkap!"); return
        if not found: await ctx.send("Ga punya!"); return
        u["selected"]=found["id"]; save(u)
        skills=", ".join([s[0] for s in get_skills_for(found["name"], found["level"])])
        e=discord.Embed(title=f"⭐ Selected: {found['full']}!", description=f"**Level:** {found['level']} | **HP:** {found.get('hp',50)}/{found.get('max_hp',50)} | **EXP:** {found['exp']}/{exp_needed(found['level'])}\n**Skills:** {skills}", color=0xf1c40f); e.set_image(url=found["img"])
        await ctx.send(embed=e)
    except Exception as e: log(f"SELECT ERR: {e}")

@bot.command(name="quest", aliases=["quests","q"])
async def quest_cmd(ctx):
    try:
        u=get_user(ctx.author.id); txt="🎯 **QUEST - 20 QUEST!** 🎯\n\n"
        for q in QUESTS:
            prog=u["qp"].get(q["id"],0); status="✅ SELESAI" if prog>=q["target_count"] else f"{prog}/{q['target_count']}"
            txt+=f"**{q['title']}** - {status}\n{q['desc']}\nReward: {q['reward']} 🪙\n\n"
        await ctx.send(txt[:2000])
    except Exception as e: await ctx.send(f"ERR: {e}")

@bot.command(name="balance", aliases=["bal","coins","money","kag","k"])
async def balance(ctx, member: discord.Member = None):
    try:
        t=member or ctx.author; u=get_user(t.id)
        items_txt = ", ".join([f"{k} x{v}" for k,v in u.get("items",{}).items()]) or "Ga ada item"
        await ctx.send(f"🪙 **{t.display_name}** - **{u['balance']} coins** | Persona: {len(u['collection'])} | Wins: {u['wins']} | Fusion: {u['fusion']}\n🎒 Items: {items_txt}")
    except: await ctx.send("ERR balance")

@bot.command(name="daily")
@commands.cooldown(1, 86400, commands.BucketType.user)
async def daily(ctx):
    try:
        u=get_user(ctx.author.id); u["balance"]+=500; save(u); await ctx.send(f"🎁 Daily +500! Balance: {u['balance']} 🪙")
    except Exception as e: await ctx.send(f"ERR: {e}")

@bot.command(name="incense")
async def incense(ctx):
    try:
        u=get_user(ctx.author.id)
        if u["balance"]<300: await ctx.send(f"Incense 300 coins! Lu cuma {u['balance']}!"); return
        if u["incense_until"]>time.time(): await ctx.send(f"Incense masih aktif {int((u['incense_until']-time.time())/60)} menit lagi!"); return
        u["balance"]-=300; u["incense_until"]=time.time()+3600; save(u)
        await ctx.send(f"🕯️ **Incense aktif 1 jam!** Spawn tiap 5 chat! Sisa {u['balance']} 🪙")
    except Exception as e: await ctx.send(f"ERR: {e}")

@bot.command(name="spawn")
async def spawn_cmd(ctx, *, region: str = None):
    try:
        if get_spawn(ctx.channel.id): await ctx.send("Udah ada spawn!"); return
        pool=CHARACTERS
        if region:
            pool=[c for c in CHARACTERS if region.lower() in c["region"].lower() or region.lower() in c["series"].lower() or region.lower() in c["name"].lower()]
            if not pool: pool=CHARACTERS
        char=gen_char(random.choice(pool)); save_spawn(ctx.channel.id, char)
        e=discord.Embed(title="✨ Wild Persona! (Manual)", description=f"`P!catch {char['name']}`\n**Region:** {char['region']} | **Rarity:** {char['rarity']}", color=0x2ecc71); e.set_image(url=char["img"])
        await ctx.send(embed=e)
    except Exception as e: await ctx.send(f"ERR: {e}")

@bot.command(name="info", aliases=["i","dex"])
async def info_cmd(ctx, *, name: str = None):
    try:
        if not name: await ctx.send("`P!info Joker`"); return
        found = find_char_in_db(name)
        if found == "AMBIGUOUS": await ctx.send("Ada 2 yang mirip! Ketik lengkap!"); return
        if not found: await ctx.send("Ga ketemu!"); return
        ch = found
        skills=", ".join([f"{s[0]} ({s[1]} - {s[2]} dmg)" for s in SKILLS_DB.get(ch["name"],[])])
        e=discord.Embed(title=f"{ch['full']} - {ch['rarity']}", description=f"**Region:** {ch['region']}\n**Series:** {ch['series']} | **Type:** {ch['type']}\n**Desc:** {ch['desc']}\n\n**Skills:**\n{skills}\n\n**EXP Lv1:** {exp_needed(1)} | **Lv10:** {exp_needed(10)} | **Lv30:** {exp_needed(30)} | **Lv50:** {exp_needed(50)}", color=rarity_color(ch["rarity"]))
        e.set_image(url=ch["img"]); await ctx.send(embed=e)
    except Exception as e: await ctx.send(f"ERR: {e}")

================= FUSION =================
@bot.command(name="fusion", aliases=["fuse"])
async def fusion_cmd(ctx, *, names: str = None):
    try:
        if not names or "+" not in names: await ctx.send("`P!fusion Joker + Arsene` - Butuh 1 Fusion Stone (1000 coins di `P!shop`) + 500 coins!\nHasilnya Persona random yang lebih kuat!"); return
        u=get_user(ctx.author.id)
        if u.get("items",{}).get("fusion_stone",0) < 1: await ctx.send("Ga punya Fusion Stone! Beli di `P!shop buy fusion_stone` (1000 coins)!"); return
        if u["balance"] < 500: await ctx.send(f"Fusion butuh 500 coins! Lu cuma {u['balance']}!"); return
        parts = [p.strip() for p in names.split("+")]
        if len(parts)!=2: await ctx.send("Harus 2 Persona! `P!fusion Joker + Arsene`"); return
        c1 = find_char_in_collection(u["collection"], parts[0]); c2 = find_char_in_collection(u["collection"], parts[1])
        if not c1 or c1=="AMBIGUOUS" or not c2 or c2=="AMBIGUOUS": await ctx.send("Salah satu Persona ga ketemu di collection lu!"); return
        if c1["id"]==c2["id"]: await ctx.send("Ga bisa fusion Persona yang sama!"); return
        # Hapus 2 Persona lama, kasih 1 baru yang rarity lebih tinggi!
        new_base = random.choice([c for c in CHARACTERS if c["rarity"] in ["Legendary","Mythical"]])
        new_char = gen_char(new_base); new_char["level"]= max(c1["level"], c2["level"]); new_char["exp"]=0
        u["collection"] = [c for c in u["collection"] if c["id"] not in [c1["id"], c2["id"]]]
        u["collection"].append(new_char); u["balance"]-=500; u["items"]["fusion_stone"]-=1; u["fusion"]+=1
        completed = check_quest(u, "fusion")
        save(u)
        e=discord.Embed(title=f"✨ FUSION BERHASIL! ✨", description=f"{c1['full']} + {c2['full']} = **{new_char['full']}**!\n**Rarity:** {new_char['rarity']} | **Level:** {new_char['level']} | **HP:** {new_char['max_hp']}\n-500 coins, -1 Fusion Stone", color=0x9b59b6); e.set_image(url=new_char["img"])
        await ctx.send(embed=e)
        for cm in completed: await ctx.send(cm)
    except Exception as e: log(f"FUSION ERR: {e}"); await ctx.send("❌ Gagal fusion!")

================= SHOP =================
@bot.command(name="shop", aliases=["market","store"])
async def shop_cmd(ctx, action: str = None, *, item: str = None):
    try:
        u=get_user(ctx.author.id)
        if not action or action.lower()=="list":
            txt="🛒 **SHOP PERSONA** 🛒\n\n"
            for k,v in SHOP.items(): txt+=f"**{k}** - {v['name']} - {v['price']} 🪙\n{v['desc']}\n\n"
            txt+="Cara beli: `P!shop buy incense`\nCara liat market player: `P!market_list`\nCara jual: `P!market_sell <nama Persona> <harga>`"
            await ctx.send(txt); return
        if action.lower()=="buy":
            if not item: await ctx.send("`P!shop buy incense`"); return
            key = item.lower().strip().replace(" ","_")
            if key not in SHOP: await ctx.send(f"Ga ada item `{item}`! `P!shop` buat liat list!"); return
            price = SHOP[key]["price"]
            if u["balance"] < price: await ctx.send(f"Kurang! {SHOP[key]['name']} {price} coins, lu cuma {u['balance']}!"); return
            u["balance"]-=price
            if key=="incense":
                u["incense_until"]=time.time()+3600; save(u); await ctx.send(f"✅ Beli Incense! Aktif 1 jam! Sisa {u['balance']} 🪙"); return
            u["items"][key]=u["items"].get(key,0)+1; save(u)
            await ctx.send(f"✅ Beli {SHOP[key]['name']}! Sisa {u['balance']} 🪙 | Items lu: {u['items']}")
    except Exception as e: await ctx.send(f"ERR shop: {e}")

================= MARKET - JUAL BELI ANTAR PLAYER =================
@bot.command(name="market_sell", aliases=["sell"])
async def market_sell(ctx, *, args: str = None):
    try:
        if not args: await ctx.send("`P!market_sell Joker 1000` - Jual Persona lu 1000 coins!"); return
        # Pisah nama dan harga: "Joker 1000" -> nama="Joker", harga=1000
        parts = args.rsplit(" ",1)
        if len(parts)!=2 or not parts[1].isdigit(): await ctx.send("Format: `P!market_sell <nama> <harga>` Contoh: `P!market_sell Joker 1000`"); return
        name, price = parts[0], int(parts[1])
        if price < 100 or price > 100000: await ctx.send("Harga 100 - 100000 coins!"); return
        u=get_user(ctx.author.id); found = find_char_in_collection(u["collection"], name)
        if not found or found=="AMBIGUOUS": await ctx.send("Persona ga ketemu!"); return
        # Hapus dari collection, masuk market
        u["collection"]=[c for c in u["collection"] if c["id"]!=found["id"]]; save(u)
        c=get_db(); c.execute("INSERT INTO market (seller_id, char_json, price, created_at) VALUES (?,?,?,?)", (str(ctx.author.id), json.dumps(found), price, time.time())); c.commit(); lid=c.execute("SELECT last_insert_rowid()").fetchone()[0]; c.close()
        await ctx.send(f"✅ **{found['full']}** masuk Market! ID: {lid} | Harga: {price} 🪙\nOrang lain bisa beli pake `P!market_buy {lid}`!")
    except Exception as e: await ctx.send(f"ERR sell: {e}")

@bot.command(name="market_list", aliases=["ml"])
async def market_list(ctx):
    try:
        c=get_db(); rows=c.execute("SELECT listing_id, seller_id, char_json, price FROM market ORDER BY created_at DESC LIMIT 10").fetchall(); c.close()
        if not rows: await ctx.send("Market kosong! Jual pake `P!market_sell <nama> <harga>`!"); return
        txt="🛒 **MARKET - 10 TERBARU** 🛒\n\n"
        for lid, sid, cj, price in rows:
            ch=json.loads(cj)
            try: seller=(await bot.fetch_user(int(sid))).display_name
            except: seller="User"
            txt+=f"**ID {lid}** - {ch['full']} Lv.{ch['level']} - {ch['rarity']} - **{price} 🪙** - Seller: {seller}\n"
        txt+="\nBeli: `P!market_buy <ID>`"
        await ctx.send(txt)
    except Exception as e: await ctx.send(f"ERR: {e}")

@bot.command(name="market_buy", aliases=["buy"])
async def market_buy(ctx, listing_id: int = None):
    try:
        if not listing_id: await ctx.send("`P!market_buy 1` - Liat ID di `P!market_list`!"); return
        c=get_db(); cur=c.cursor(); cur.execute("SELECT seller_id, char_json, price FROM market WHERE listing_id=?", (listing_id,)); r=cur.fetchone()
        if not r: await ctx.send("Listing ga ada!"); c.close(); return
        seller_id, cj, price = r; c.close()
        if str(ctx.author.id)==seller_id: await ctx.send("Ga bisa beli barang sendiri!"); return
        buyer=get_user(ctx.author.id)
        if buyer["balance"] < price: await ctx.send(f"Kurang! Butuh {price}, lu cuma {buyer['balance']}!"); return
        seller=get_user(int(seller_id)); ch=json.loads(cj)
        buyer["balance"]-=price; buyer["collection"].append(ch)
        seller["balance"]+=price
        save(buyer); save(seller)
        c=get_db(); c.execute("DELETE FROM market WHERE listing_id=?", (listing_id,)); c.commit(); c.close()
        e=discord.Embed(title=f"✅ Berhasil beli {ch['full']}!", description=f"Harga: {price} 🪙 | Sisa balance: {buyer['balance']} 🪙\nSeller dapet {price} 🪙!", color=0x2ecc71); e.set_image(url=ch["img"])
        await ctx.send(embed=e)
    except Exception as e: await ctx.send(f"ERR buy: {e}")

================= TRADE =================
@bot.command(name="trade")
async def trade_cmd(ctx, member: discord.Member = None, *, my_persona: str = None):
    try:
        if not member or not my_persona: await ctx.send("`P!trade @temen Joker` - Tawar Persona lu, nanti temen lu pilih mau tukar pake apa via tombol!"); return
        u1=get_user(ctx.author.id); found=find_char_in_collection(u1["collection"], my_persona)
        if not found or found=="AMBIGUOUS": await ctx.send("Persona lu ga ketemu!"); return
        u2=get_user(member.id)
        if not u2["collection"]: await ctx.send("Temen lu belum punya Persona!"); return
        # Buat view trade: temen lu pilih Persona dia buat ditukar!
        class TradeView(discord.ui.View):
            def __init__(self):
                super().__init__(timeout=60); self.chosen=None
                for c in u2["collection"][:5]:
                    self.add_item(TradeButton(c))
            async def on_timeout(self): self.stop()
        class TradeButton(discord.ui.Button):
            def __init__(self, char):
                super().__init__(label=f"{char['name']} Lv.{char['level']}", style=discord.ButtonStyle.primary); self.char=char
            async def callback(self, interaction: discord.Interaction):
                if interaction.user.id != member.id: await interaction.response.send_message("Bukan trade lu!", ephemeral=True); return
                self.view.chosen=self.char; self.view.stop(); await interaction.response.send_message(f"Lu pilih {self.char['full']} buat ditukar!", ephemeral=True)
        view=TradeView()
        await ctx.send(f"🔄 **TRADE!** {ctx.author.display_name} nawarin **{found['full']}**!\n{member.display_name}, pilih Persona lu yang mau ditukar (60 detik, max 5 pertama di collection lu)!", view=view)
        await view.wait()
        if not view.chosen: await ctx.send("Trade dibatalin, temen lu ga pilih!"); return
        # Tukar!
        their = view.chosen
        u1["collection"]=[c for c in u1["collection"] if c["id"]!=found["id"]]; u1["collection"].append(their)
        u2["collection"]=[c for c in u2["collection"] if c["id"]!=their["id"]]; u2["collection"].append(found)
        u1["trade_count"]+=1; u2["trade_count"]+=1; save(u1); save(u2)
        await ctx.send(f"✅ **TRADE BERHASIL!**\n{ctx.author.display_name} dapet **{their['full']}**!\n{member.display_name} dapet **{found['full']}**!")
    except Exception as e: log(f"TRADE ERR: {e}"); await ctx.send("❌ Gagal trade!")

================= DUEL - HP SYSTEM + WEAKNESS =================
class SkillView(discord.ui.View):
    def __init__(self, persona, user_id):
        super().__init__(timeout=30); self.chosen=None; self.user_id=user_id
        for s in get_skills_for(persona["name"], persona["level"]):
            self.add_item(SkillButton(s))
    async def on_timeout(self): self.stop()
class SkillButton(discord.ui.Button):
    def __init__(self, skill):
        super().__init__(label=f"{skill[0]} ({skill[1]} - {skill[2]})", style=discord.ButtonStyle.primary); self.skill=skill
    async def callback(self, interaction: discord.Interaction):
        view: SkillView = self.view
        if interaction.user.id != view.user_id: await interaction.response.send_message("Bukan duel lu!", ephemeral=True); return
        view.chosen=self.skill; view.stop(); await interaction.response.send_message(f"Lu pilih **{self.skill[0]}**!", ephemeral=True)

@bot.command(name="duel", aliases=["battle"])
async def duel(ctx, member: discord.Member = None):
    try:
        if not member: await ctx.send("`P!duel @temen`"); return
        if member.id==ctx.author.id: await ctx.send("Ga bisa duel diri sendiri!"); return
        u1=get_user(ctx.author.id); u2=get_user(member.id)
        if not u1["collection"] or not u2["collection"]: await ctx.send("Dua-duanya harus punya Persona!"); return
        def get_sel(u):
            for c in u["collection"]:
                if c["id"]==u["selected"]: return c
            return u["collection"][0]
        p1=get_sel(u1); p2=get_sel(u2)
        # Reset HP kalo 0
        if p1.get("hp",50)<=0: p1["hp"]=p1.get("max_hp",50)
        if p2.get("hp",50)<=0: p2["hp"]=p2.get("max_hp",50)
        async def ask_skill(user, persona):
            skills=get_skills_for(persona["name"], persona["level"]); view=SkillView(persona, user.id)
            try: await user.send(f"⚔️ **DUEL!** Lu pake **{persona['full']} Lv.{persona['level']} HP {persona.get('hp',50)}/{persona.get('max_hp',50)}**! Pilih skill!", view=view)
            except: return skills[0]
            await view.wait(); return view.chosen or skills[0]
        await ctx.send(f"⚔️ **DUEL DIMULAI!** {ctx.author.display_name} ({p1['full']} HP {p1.get('hp',50)}) vs {member.display_name} ({p2['full']} HP {p2.get('hp',50)})!\nGue DM kalian, **klik tombol skill!**")
        skill1, skill2 = await asyncio.gather(ask_skill(ctx.author, p1), ask_skill(member, p2))
        def calc(p, skill, enemy):
            base=skill[2]; mult={"Common":1,"Uncommon":1.2,"Rare":1.5,"Legendary":2,"Mythical":2.5}[p["rarity"]]
            raw = int((base + p["level"]*3 + p.get("iv",50)*0.2) * mult + random.randint(0,20))
            # Weakness: 30% chance kena WEAK x1.5!
            weak = False
            if skill[1] in ["Fire","Ice","Elec","Wind","Psi","Nuke","Bless","Curse"] and random.random()<0.3:
                raw = int(raw*1.5); weak=True
            if skill[1] in ["Heal","Cure"]: return ("HEAL", 30 + p["level"]*2, False)
            if skill[1] in ["Buff","Debuff","Passive"]: return ("BUFF", 20 + p["level"], False)
            return ("DMG", raw, weak)
        t1, v1, w1 = calc(p1, skill1, p2); t2, v2, w2 = calc(p2, skill2, p1)
        # Apply: DMG ngurangin HP musuh, HEAL nambah HP sendiri!
        hp1 = p1.get("hp",50); hp2 = p2.get("hp",50)
        log1=""; log2=""
        if t1=="DMG": hp2-=v1; log1=f"{skill1[0]} -> {v1} dmg! {'⚡ WEAK!' if w1 else ''}"
        elif t1=="HEAL": hp1+=v1; log1=f"{skill1[0]} -> Heal +{v1} HP!"
        else: hp2-= (15+p1["level"]); log1=f"{skill1[0]} -> Buff! Bonus {15+p1['level']} dmg!"
        if t2=="DMG": hp1-=v2; log2=f"{skill2[0]} -> {v2} dmg! {'⚡ WEAK!' if w2 else ''}"
        elif t2=="HEAL": hp2+=v2; log2=f"{skill2[0]} -> Heal +{v2} HP!"
        else: hp1-= (15+p2["level"]); log2=f"{skill2[0]} -> Buff! Bonus {15+p2['level']} dmg!"
        hp1=max(0,hp1); hp2=max(0,hp2)
        # Simpan HP baru ke collection!
        for c in u1["collection"]:
            if c["id"]==p1["id"]: c["hp"]=hp1
        for c in u2["collection"]:
            if c["id"]==p2["id"]: c["hp"]=hp2
        winner = None
        if hp1<=0 and hp2<=0: winner=None
        elif hp1<=0: winner=member
        elif hp2<=0: winner=ctx.author
        else: winner = ctx.author if (hp1>hp2) else member if (hp2>hp1) else None
        # Kalo ga ada yang KO, pemenang dari sisa HP!
        e=discord.Embed(title="⚔️ HASIL DUEL PERSONA! ⚔️", description=f"**{ctx.author.display_name}** - {p1['full']} Lv.{p1['level']}\n{log1}\nHP tersisa: **{hp1}/{p1.get('max_hp',50)}**\n\nVS\n\n**{member.display_name}** - {p2['full']} Lv.{p2['level']}\n{log2}\nHP tersisa: **{hp2}/{p2.get('max_hp',50)}**", color=0xe74c3c)
        e.set_image(url=p1["img"]); e.set_thumbnail(url=p2["img"])
        if winner:
            e.add_field(name="🏆 PEMENANG!", value=f"{winner.display_name}! +300 coins! +30 EXP!")
            w=get_user(winner.id); w["balance"]+=300; w["wins"]+=1; w["total_duels"]+=1
            for c in w["collection"]:
                if c["id"]== (p1["id"] if winner==ctx.author else p2["id"]): c["exp"]+=30
            save(w)
            l=get_user(member.id if winner==ctx.author else ctx.author.id); l["losses"]+=1; l["total_duels"]+=1
            # Update HP loser juga!
            save(l)
            # Save HP winner yang udah di-update di u1/u2? Sync!
            # Simpan ulang HP dari duel ke DB winner/loser via get fresh + update HP
            completed = check_quest(w, "duel_win"); save(w)
            for cm in completed: await ctx.send(cm)
        else: e.add_field(name="🤝 SERI!", value="HP sama!")
        # Save HP kedua player!
        # Kita udah ubah u1/u2, save mereka (tapi hati-hati overwrite wins yang udah di-save di atas, jadi save ulang dari u1/u2 yang udah di-update HP-nya + wins)
        # Simplifikasi: save u1/u2 dengan HP baru, tapi wins udah ke-update di w/l, jadi ambil wins terbaru
        try:
            # Ambil fresh wins
            fresh1=get_user(ctx.author.id); fresh2=get_user(member.id)
            for c in fresh1["collection"]:
                if c["id"]==p1["id"]: c["hp"]=hp1
            for c in fresh2["collection"]:
                if c["id"]==p2["id"]: c["hp"]=hp2
            save(fresh1); save(fresh2)
        except: pass
        await ctx.send(embed=e)
    except Exception as e: log(f"DUEL ERR: {e} {traceback.format_exc()}"); await ctx.send("❌ Gagal duel! Coba lagi! Pastiin DM lu kebuka!")

@bot.command(name="heal", aliases=["revive"])
async def heal_cmd(ctx, *, name: str = None):
    try:
        u=get_user(ctx.author.id)
        if not name: 
            # Heal semua yang selected
            for c in u["collection"]:
                if c["id"]==u["selected"]: c["hp"]=c.get("max_hp",50)
            save(u); await ctx.send("✅ Persona selected lu udah full HP!"); return
        found=find_char_in_collection(u["collection"], name)
        if not found or found=="AMBIGUOUS": await ctx.send("Ga ketemu!"); return
        found["hp"]=found.get("max_hp",50); save(u); await ctx.send(f"✅ {found['full']} udah full HP ({found['max_hp']})!")
    except Exception as e: await ctx.send(f"ERR: {e}")

@bot.command(name="release", aliases=["r"])
async def release(ctx, *, name: str = None):
    try:
        if not name: await ctx.send("`P!release Joker` +100 coins"); return
        u=get_user(ctx.author.id); found = find_char_in_collection(u["collection"], name)
        if found == "AMBIGUOUS": await ctx.send("Ada 2 yang mirip! Ketik lengkap!"); return
        if not found: await ctx.send("Ga punya!"); return
        u["collection"] = [c for c in u["collection"] if c["id"] != found["id"]]; u["balance"]+=100; save(u); await ctx.send(f"Released {found['full']}! +100 coins! Balance: {u['balance']}")
    except Exception as e: await ctx.send(f"ERR: {e}")

@bot.command(name="leaderboard", aliases=["lb","top"])
async def lb(ctx):
    try:
        c=get_db(); rows=c.execute("SELECT user_id, collection, balance, duel_wins FROM users").fetchall(); c.close()
        users=[{"id":r[0],"col":json.loads(r[1]),"bal":r[2],"wins":r[3]} for r in rows]
        users=sorted(users, key=lambda x: len(x["col"]), reverse=True)[:10]
        txt="🏆 **LEADERBOARD** 🏆\n\n"
        for i,u in enumerate(users,1):
            try: n=(await bot.fetch_user(int(u["id"]))).display_name
            except: n="User"
            txt+=f"{i}. **{n}** - {len(u['col'])} Persona | {u['bal']} 🪙 | {u['wins']} Wins\n"
        await ctx.send(txt)
    except Exception as e: await ctx.send(f"ERR: {e}")

@bot.command(name="profile", aliases=["pf"])
async def profile(ctx, member: discord.Member = None):
    try:
        t=member or ctx.author; u=get_user(t.id)
        e=discord.Embed(title=f"👤 Profil {t.display_name}", description=f"🪙 Balance: {u['balance']}\n📦 Persona: {len(u['collection'])}\n🏆 Wins: {u['wins']} | Losses: {u['losses']}\n🔥 Fusion: {u['fusion']} | Trade: {u['trade_count']}\n🎯 Catches: {u['total_catches']} | Duels: {u['total_duels']}\n🎒 Items: {u.get('items',{})}", color=0x9b59b6)
        if u["collection"]:
            sel = next((c for c in u["collection"] if c["id"]==u["selected"]), u["collection"][-1])
            e.set_image(url=sel["img"]); e.add_field(name="⭐ Selected", value=f"{sel['full']} Lv.{sel['level']} HP {sel.get('hp',50)}/{sel.get('max_hp',50)}", inline=False)
        e.set_thumbnail(url=t.display_avatar.url); await ctx.send(embed=e)
    except Exception as e: await ctx.send(f"ERR: {e}")

@bot.command(name="help", aliases=["h"])
async def help_cmd(ctx):
    try:
        await ctx.send("""**🎭 PERSONA RPG V8 - 2000 LINES!**
**TANGKEP:** Chat = spawn! `P!catch <nama>` | `P!spawn [region]` | `P!spawn Tokyo` / `Inaba` / `Tatsumi` / `Sumaru` / `Mikage`
**KOLEKSI:** `P!collection` / `P!collection 2` | `P!info` | `P!select` | `P!release` | `P!profile` | `P!heal`
**LEVELING:** `P!select` dulu, CHAT! EXP x2 kalo punya EXP Booster! Lv1: 105 EXP, Lv10: 1100, Lv30: 6050, Lv50: 15550!
**QUEST:** `P!quest` (20 Quest!) | **DUIT:** `P!balance` | `P!daily`
**SHOP:** `P!shop` | `P!shop buy incense` / `exp_boost` / `revival` / `shiny_charm` / `fusion_stone`
**FUSION:** `P!fusion Joker + Arsene` (butuh Fusion Stone + 500 coins)
**MARKET:** `P!market_sell Joker 1000` | `P!market_list` | `P!market_buy <ID>`
**TRADE:** `P!trade @temen Joker`
**DUEL:** `P!duel @temen` - HP System + Weakness + Pilih skill di DM!
**REGION:** Tokyo (P5) | Tatsumi (P3) | Inaba (P4) | Velvet Room | Sumaru (P2) | Mikage (P1)
**Prefix: `P!` atau `$`**
""")
    except: pass

@bot.command(name="push")
async def push_code(ctx, *, code: str = None):
    try:
        if ctx.author.id != OWNER_ID: await ctx.send("Cuma owner!"); return
        if not code: await ctx.send("`P!push ```python\\nkode\\n``` `"); return
        code = code.replace("```python","").replace("```py","").replace("```","").strip()
        if len(code) < 50: await ctx.send("Kependekan!"); return
        await ctx.send("⏳ Push ke Github...")
        url = f"https://api.github.com/repos/{GITHUB_REPO}/contents/main.py"
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {GITHUB_TOKEN}", "Accept": "application/vnd.github+json"})
        with urllib.request.urlopen(req) as r: sha = json.loads(r.read())["sha"]
        data = json.dumps({"message": f"Update by {ctx.author.name} - V8", "content": base64.b64encode(code.encode()).decode(), "sha": sha, "branch": "main"}).encode()
        req2 = urllib.request.Request(url, data=data, method="PUT", headers={"Authorization": f"Bearer {GITHUB_TOKEN}", "Accept": "application/vnd.github+json", "Content-Type": "application/json"})
        with urllib.request.urlopen(req2) as r: json.loads(r.read())
        await ctx.send("✅ BERHASIL! Railway restart 1-2 menit!")
    except Exception as e: await ctx.send(f"❌ Gagal: {e}")

@bot.command(name="ping")
async def ping_cmd(ctx):
    try: await ctx.send(f"🏓 Pong! {round(bot.latency*1000)}ms | V8 ULTIMATE READY!")
    except: pass

bot.run(TOKEN)
