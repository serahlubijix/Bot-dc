# FILE: main.py - PERSONAE V4 MUDAE STYLE - FINAL
# REQUIREMENTS: discord.py>=2.3.0
import discord, os, random, json, time, sqlite3, urllib.request, urllib.parse
from discord.ext import commands

TOKEN = os.getenv("DISCORD_TOKEN")
DB_PATH = os.getenv("DB_PATH", "database.db")
# Prefix Mudae Style: P! dan $ bisa dua-duanya!
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix=["P!", "p!", "$", "k!"], intents=intents, help_command=None, case_insensitive=True)

# ================= GAMBAR - API FANDOM =================
def get_img(char):
    filename = char.get("img","").split("/")[-1]
    try:
        api = f"https://megamitensei.fandom.com/api.php?action=query&titles=File:{urllib.parse.quote(filename)}&prop=imageinfo&iiprop=url&format=json"
        with urllib.request.urlopen(api, timeout=5) as r:
            data = json.load(r)
            for p in data.get("query", {}).get("pages", {}).values():
                if "imageinfo" in p:
                    return p["imageinfo"][0]["url"]
    except: pass
    if "Persona 5" in char.get("series",""):
        return "https://upload.wikimedia.org/wikipedia/en/3/3b/Persona_5_cover_art.jpg"
    if "Persona 4" in char.get("series",""):
        return "https://upload.wikimedia.org/wikipedia/en/5/5e/Persona_4_cover.jpg"
    if "Persona 3" in char.get("series",""):
        return "https://upload.wikimedia.org/wikipedia/en/6/6c/Persona_3_cover.jpg"
    return "https://upload.wikimedia.org/wikipedia/en/0/0a/Persona_2_Innocent_Sin_cover.jpg"

# ================= DATABASE SQLITE =================
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""CREATE TABLE IF NOT EXISTS users (
        user_id TEXT PRIMARY KEY, harem TEXT, likes TEXT, wishlist TEXT,
        dislikes TEXT, married TEXT, custom_names TEXT,
        kakera INTEGER DEFAULT 100, rolls INTEGER DEFAULT 0, claims INTEGER DEFAULT 0,
        bio TEXT DEFAULT 'Belum ada bio!', last_roll REAL DEFAULT 0, votes INTEGER DEFAULT 0, last_claim TEXT
    )""")
    conn.commit()
    return conn

def get_user_dict(uid):
    uid = str(uid)
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE user_id=?", (uid,))
    row = cur.fetchone()
    if not row:
        cur.execute("INSERT INTO users (user_id, harem, likes, wishlist, dislikes, married, custom_names) VALUES (?,?,?,?,?,?,?)",
                    (uid, "[]", "[]", "[]", "[]", "[]", "{}"))
        conn.commit()
        cur.execute("SELECT * FROM users WHERE user_id=?", (uid,))
        row = cur.fetchone()
    conn.close()
    return {"user_id": row[0], "harem": json.loads(row[1]), "likes": json.loads(row[2]),
            "wishlist": json.loads(row[3]), "dislikes": json.loads(row[4]), "married": json.loads(row[5]),
            "custom_names": json.loads(row[6]), "kakera": row[7], "rolls": row[8],
            "claims": row[9], "bio": row[10], "last_roll": row[11], "votes": row[12],
            "last_claim": json.loads(row[13]) if len(row)>13 and row[13] else None}

def save_user(u):
    conn = get_db()
    conn.execute("""UPDATE users SET harem=?, likes=?, wishlist=?, dislikes=?, married=?, custom_names=?,
        kakera=?, rolls=?, claims=?, bio=?, last_roll=?, votes=?, last_claim=? WHERE user_id=?""",
        (json.dumps(u["harem"]), json.dumps(u["likes"]), json.dumps(u["wishlist"]),
         json.dumps(u["dislikes"]), json.dumps(u["married"]), json.dumps(u["custom_names"]),
         u["kakera"], u["rolls"], u["claims"], u["bio"], u["last_roll"], u["votes"],
         json.dumps(u.get("last_claim")) if u.get("last_claim") else None, str(u["user_id"])))
    conn.commit(); conn.close()

def get_all_users():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT user_id, harem, kakera, claims FROM users")
    rows = cur.fetchall(); conn.close()
    return [{"user_id": r[0], "harem": json.loads(r[1]), "kakera": r[2], "claims": r[3]} for r in rows]

CHARACTERS = [
    {"name": "Naoya Todo", "series": "Persona 1", "gender": "Male", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/8/8e/Naoya_Toudou.png", "desc": "Protagonis Persona 1"},
    {"name": "Maki Sonomura", "series": "Persona 1", "gender": "Female", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/9/9e/Maki_Sonomura.png", "desc": "Gadis yang terbaring sakit"},
    {"name": "Yuka Ayase", "series": "Persona 1", "gender": "Female", "rarity": "⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/3/3e/Yuka_Ayase.png", "desc": "Si ceria"},
    {"name": "Eriko Kirishima", "series": "Persona 1", "gender": "Female", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/2/2e/Eriko_Kirishima.png", "desc": "Model"},
    {"name": "Hidehiko Uesugi", "series": "Persona 1", "gender": "Male", "rarity": "⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/4/4e/Hidehiko_Uesugi.png", "desc": "Si bad boy"},
    {"name": "Reiji Kido", "series": "Persona 1", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/0/0c/Reiji_Kido.png", "desc": "Si dingin"},
    {"name": "Kei Nanjo", "series": "Persona 1", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/1/1c/Kei_Nanjo.png", "desc": "Anak konglomerat"},
    {"name": "Tatsuya Suou", "series": "Persona 2: Innocent Sin", "gender": "Male", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/5/5e/Tatsuya_Suou.png", "desc": "Protagonis P2 IS"},
    {"name": "Maya Amano", "series": "Persona 2: Eternal Punishment", "gender": "Female", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/1/1e/Maya_Amano.png", "desc": "Protagonis P2 EP, reporter"},
    {"name": "Eikichi Mishina", "series": "Persona 2: Innocent Sin", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/6/6e/Eikichi_Mishina.png", "desc": "Leader band"},
    {"name": "Lisa Silverman", "series": "Persona 2: Innocent Sin", "gender": "Female", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/7/7e/Lisa_Silverman.png", "desc": "Gaijin, naksir Tatsuya"},
    {"name": "Jun Kurosu", "series": "Persona 2: Innocent Sin", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/8/8e/Jun_Kurosu.png", "desc": "Joker"},
    {"name": "Ulala Serizawa", "series": "Persona 2: Eternal Punishment", "gender": "Female", "rarity": "⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/9/9e/Ulala_Serizawa.png", "desc": "Teman Maya"},
    {"name": "Baofu", "series": "Persona 2: Eternal Punishment", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/2/2c/Baofu.png", "desc": "Hacker"},
    {"name": "Katsuya Suou", "series": "Persona 2: Eternal Punishment", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/3/3c/Katsuya_Suou.png", "desc": "Kakak Tatsuya"},
    {"name": "Makoto Yuki", "series": "Persona 3 Reload", "gender": "Male", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/0/0e/Makoto_Yuki_P3R.png", "desc": "Protagonis P3, pemimpin SEES"},
    {"name": "Kotone Shiomi", "series": "Persona 3 Portable", "gender": "Female", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/1/1e/Kotone_Shiomi.png", "desc": "Protagonis cewek P3P"},
    {"name": "Yukari Takeba", "series": "Persona 3 Reload", "gender": "Female", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/2/2e/Yukari_Takeba_P3R.png", "desc": "Pemanah"},
    {"name": "Junpei Iori", "series": "Persona 3 Reload", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/3/3e/Junpei_Iori_P3R.png", "desc": "Si kocak"},
    {"name": "Akihiko Sanada", "series": "Persona 3 Reload", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/4/4e/Akihiko_Sanada_P3R.png", "desc": "Boxer"},
    {"name": "Mitsuru Kirijo", "series": "Persona 3 Reload", "gender": "Female", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/5/5e/Mitsuru_Kirijo_P3R.png", "desc": "Ketua SEES"},
    {"name": "Fuuka Yamagishi", "series": "Persona 3 Reload", "gender": "Female", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/6/6e/Fuuka_Yamagishi_P3R.png", "desc": "Navigator"},
    {"name": "Aigis", "series": "Persona 3 Reload", "gender": "Female", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/7/7e/Aigis_P3R.png", "desc": "Robot anti-Shadow"},
    {"name": "Koromaru", "series": "Persona 3 Reload", "gender": "Male", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/8/8e/Koromaru_P3R.png", "desc": "Anjing setia"},
    {"name": "Ken Amada", "series": "Persona 3 Reload", "gender": "Male", "rarity": "⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/9/9e/Ken_Amada_P3R.png", "desc": "Bocil dewasa"},
    {"name": "Shinjiro Aragaki", "series": "Persona 3 Reload", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/a/ae/Shinjiro_Aragaki_P3R.png", "desc": "Si dingin"},
    {"name": "Elizabeth", "series": "Persona 3 Reload", "gender": "Female", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/b/be/Elizabeth_P3R.png", "desc": "Penjaga Velvet Room"},
    {"name": "Theodore", "series": "Persona 3 Portable", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/c/ce/Theodore_P3P.png", "desc": "Adik Elizabeth"},
    {"name": "Ryoji Mochizuki", "series": "Persona 3 Reload", "gender": "Male", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/d/de/Ryoji_Mochizuki.png", "desc": "Anak transfer misterius"},
    {"name": "Chidori Yoshino", "series": "Persona 3 Reload", "gender": "Female", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/e/ee/Chidori_Yoshino.png", "desc": "Gadis Strega"},
    {"name": "Yu Narukami", "series": "Persona 4 Golden", "gender": "Male", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/d/de/Yu_Narukami.png", "desc": "Protagonis P4"},
    {"name": "Yosuke Hanamura", "series": "Persona 4 Golden", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/e/ee/Yosuke_Hanamura.png", "desc": "Best friend Yu"},
    {"name": "Chie Satonaka", "series": "Persona 4 Golden", "gender": "Female", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/f/fe/Chie_Satonaka.png", "desc": "Tomboy, suka daging"},
    {"name": "Yukiko Amagi", "series": "Persona 4 Golden", "gender": "Female", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/0/0f/Yukiko_Amagi.png", "desc": "Penerus penginapan"},
    {"name": "Kanji Tatsumi", "series": "Persona 4 Golden", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/1/1f/Kanji_Tatsumi.png", "desc": "Berandalan suka jahit"},
    {"name": "Rise Kujikawa", "series": "Persona 4 Golden", "gender": "Female", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/2/2f/Rise_Kujikawa.png", "desc": "Idol"},
    {"name": "Naoto Shirogane", "series": "Persona 4 Golden", "gender": "Female", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/3/3f/Naoto_Shirogane.png", "desc": "Detektif jenius"},
    {"name": "Teddie", "series": "Persona 4 Golden", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/4/4f/Teddie.png", "desc": "Beruang maskot"},
    {"name": "Marie", "series": "Persona 4 Golden", "gender": "Female", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/5/5f/Marie_P4G.png", "desc": "Gadis misterius"},
    {"name": "Tohru Adachi", "series": "Persona 4 Golden", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/6/6f/Tohru_Adachi.png", "desc": "Polisi"},
    {"name": "Nanako Dojima", "series": "Persona 4 Golden", "gender": "Female", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/7/7f/Nanako_Dojima.png", "desc": "Adik sepupu Yu"},
    {"name": "Margaret", "series": "Persona 4 Golden", "gender": "Female", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/8/8f/Margaret_P4G.png", "desc": "Penjaga Velvet Room P4"},
    {"name": "Joker / Ren Amamiya", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/7/7f/Joker_P5R.png", "desc": "Protagonis P5, leader Phantom Thieves"},
    {"name": "Ryuji Sakamoto", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/8/8f/Ryuji_Sakamoto_P5R.png", "desc": "Best friend Joker"},
    {"name": "Ann Takamaki", "series": "Persona 5 Royal", "gender": "Female", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/9/9f/Ann_Takamaki_P5R.png", "desc": "Panther, model"},
    {"name": "Yusuke Kitagawa", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/a/af/Yusuke_Kitagawa_P5R.png", "desc": "Seniman, Fox"},
    {"name": "Makoto Niijima", "series": "Persona 5 Royal", "gender": "Female", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/b/bf/Makoto_Niijima_P5R.png", "desc": "Queen, ketua OSIS"},
    {"name": "Futaba Sakura", "series": "Persona 5 Royal", "gender": "Female", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/c/cf/Futaba_Sakura_P5R.png", "desc": "Hacker jenius"},
    {"name": "Haru Okumura", "series": "Persona 5 Royal", "gender": "Female", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/d/df/Haru_Okumura_P5R.png", "desc": "Noir"},
    {"name": "Morgana", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/e/ef/Morgana_P5R.png", "desc": "Kucing, Mona"},
    {"name": "Goro Akechi", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/f/ff/Goro_Akechi_P5R.png", "desc": "Detektif, Crow"},
    {"name": "Kasumi Yoshizawa", "series": "Persona 5 Royal", "gender": "Female", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/0/0a/Kasumi_Yoshizawa_P5R.png", "desc": "Violet, pesenam"},
    {"name": "Takuto Maruki", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/1/1a/Takuto_Maruki.png", "desc": "Konselor"},
    {"name": "Sophia", "series": "Persona 5 Strikers", "gender": "Female", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/2/2a/Sophia_P5S.png", "desc": "AI"},
    {"name": "Zenkichi Hasegawa", "series": "Persona 5 Strikers", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/3/3a/Zenkichi_Hasegawa.png", "desc": "Polisi, Wolf"},
    {"name": "Lavenza", "series": "Persona 5 Royal", "gender": "Female", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/4/4a/Lavenza_P5R.png", "desc": "Penjaga Velvet Room P5"},
    {"name": "Igor", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/5/5a/Igor_P5R.png", "desc": "Master Velvet Room"},
    {"name": "Toshiro Kasukabe", "series": "Persona 5 Tactica", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/6/6c/Toshiro_Kasukabe.png", "desc": "Politisi Tactica"},
    {"name": "Erina", "series": "Persona 5 Tactica", "gender": "Female", "rarity": "⭐⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/7/7c/Erina_P5T.png", "desc": "Leader revolusi"},
    {"name": "Sae Niijima", "series": "Persona 5 Royal", "gender": "Female", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/8/8c/Sae_Niijima.png", "desc": "Kakak Makoto, jaksa"},
    {"name": "Tae Takemi", "series": "Persona 5 Royal", "gender": "Female", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/9/9c/Tae_Takemi.png", "desc": "Dokter"},
    {"name": "Hifumi Togo", "series": "Persona 5 Royal", "gender": "Female", "rarity": "⭐⭐⭐⭐", "type": "Human", "img": "https://static.wikia.nocookie.net/megamitensei/images/a/ac/Hifumi_Togo.png", "desc": "Pemain Shogi"},
    {"name": "Arsene", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/6/6a/Arsene_P5R.png", "desc": "Persona awal Joker"},
    {"name": "Orpheus", "series": "Persona 3 Reload", "gender": "Male", "rarity": "⭐⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/7/7a/Orpheus_P3R.png", "desc": "Persona awal Makoto"},
    {"name": "Izanagi", "series": "Persona 4 Golden", "gender": "Male", "rarity": "⭐⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/8/8a/Izanagi_P4G.png", "desc": "Persona awal Yu"},
    {"name": "Thanatos", "series": "Persona 3 Reload", "gender": "Male", "rarity": "⭐⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/9/9a/Thanatos_P3R.png", "desc": "Dewa kematian"},
    {"name": "Satanael", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/a/aa/Satanael_P5R.png", "desc": "Ultimate Persona Joker"},
    {"name": "Jack Frost", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/b/ba/Jack_Frost.png", "desc": "Hee-ho!"},
    {"name": "Pixie", "series": "Persona 5 Royal", "gender": "Female", "rarity": "⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/c/ca/Pixie_P5R.png", "desc": "Peri kecil"},
    {"name": "Mara", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/d/da/Mara_P5R.png", "desc": "Demon ikonik"},
    {"name": "Alice", "series": "Persona 5 Royal", "gender": "Female", "rarity": "⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/e/ea/Alice_P5R.png", "desc": "Gadis Wonderland"},
    {"name": "Messiah", "series": "Persona 3 Reload", "gender": "Male", "rarity": "⭐⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/f/fa/Messiah_P3R.png", "desc": "Ultimate Persona Makoto"},
    {"name": "Yoshitsune", "series": "Persona 4 Golden", "gender": "Male", "rarity": "⭐⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/0/0b/Yoshitsune_P4G.png", "desc": "Samurai Hassou Tobi"},
    {"name": "Kaguya", "series": "Persona 4 Golden", "gender": "Female", "rarity": "⭐⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/1/1b/Kaguya_P4G.png", "desc": "Putri bulan"},
    {"name": "Cerberus", "series": "Persona 3 Reload", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/2/2b/Cerberus.png", "desc": "Anjing kepala 3"},
    {"name": "Surt", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/3/3b/Surt.png", "desc": "Raksasa api"},
    {"name": "Thor", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/4/4b/Thor.png", "desc": "Dewa petir"},
    {"name": "Loki", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/5/5b/Loki_P5R.png", "desc": "Persona Akechi"},
    {"name": "Shiva", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/6/6b/Shiva.png", "desc": "Dewa penghancur"},
    {"name": "Metatron", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/7/7b/Metatron.png", "desc": "Malaikat tertinggi"},
    {"name": "Anubis", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/8/8b/Anubis.png", "desc": "Dewa kematian Mesir"},
    {"name": "Ishtar", "series": "Persona 5 Royal", "gender": "Female", "rarity": "⭐⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/9/9b/Ishtar.png", "desc": "Dewi cinta"},
    {"name": "Hecate", "series": "Persona 5 Royal", "gender": "Female", "rarity": "⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/a/ab/Hecate.png", "desc": "Dewi sihir"},
    {"name": "Black Frost", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/b/bb/Black_Frost.png", "desc": "Jack Frost jahat"},
    {"name": "King Frost", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/c/cb/King_Frost.png", "desc": "Raja Frost"},
    {"name": "Jack-o-Lantern", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/d/db/Jack-o-Lantern.png", "desc": "Labu Halloween"},
    {"name": "Mothman", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/e/eb/Mothman.png", "desc": "Cryptid"},
    {"name": "Nekomata", "series": "Persona 5 Royal", "gender": "Female", "rarity": "⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/f/fb/Nekomata.png", "desc": "Kucing ekor dua"},
    {"name": "Succubus", "series": "Persona 5 Royal", "gender": "Female", "rarity": "⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/0/0d/Succubus.png", "desc": "Demon penggoda"},
    {"name": "Incubus", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/1/1d/Incubus.png", "desc": "Demon cowok"},
    {"name": "Arahabaki", "series": "Persona 4 Golden", "gender": "Male", "rarity": "⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/2/2d/Arahabaki.png", "desc": "Dewa tanah"},
    {"name": "Take-Mikazuchi", "series": "Persona 4 Golden", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/3/3d/Take-Mikazuchi.png", "desc": "Persona Kanji"},
    {"name": "Tomoe Gozen", "series": "Persona 4 Golden", "gender": "Female", "rarity": "⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/4/4d/Tomoe_Gozen.png", "desc": "Persona Chie"},
    {"name": "Konohana Sakuya", "series": "Persona 4 Golden", "gender": "Female", "rarity": "⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/5/5d/Konohana_Sakuya.png", "desc": "Persona Yukiko"},
    {"name": "Himiko", "series": "Persona 4 Golden", "gender": "Female", "rarity": "⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/6/6d/Himiko.png", "desc": "Persona Rise"},
    {"name": "Sukuna-Hikona", "series": "Persona 4 Golden", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/7/7d/Sukuna-Hikona.png", "desc": "Persona Naoto"},
    {"name": "Kintoki-Douji", "series": "Persona 4 Golden", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/8/8d/Kintoki-Douji.png", "desc": "Persona Teddie"},
    {"name": "Captain Kidd", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/9/9d/Captain_Kidd.png", "desc": "Persona Ryuji"},
    {"name": "Carmen", "series": "Persona 5 Royal", "gender": "Female", "rarity": "⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/a/ad/Carmen.png", "desc": "Persona Ann"},
    {"name": "Goemon", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/b/bd/Goemon.png", "desc": "Persona Yusuke"},
    {"name": "Johanna", "series": "Persona 5 Royal", "gender": "Female", "rarity": "⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/c/cd/Johanna.png", "desc": "Persona Makoto Niijima"},
    {"name": "Necronomicon", "series": "Persona 5 Royal", "gender": "Female", "rarity": "⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/d/dd/Necronomicon.png", "desc": "Persona Futaba"},
    {"name": "Milady", "series": "Persona 5 Royal", "gender": "Female", "rarity": "⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/e/ed/Milady.png", "desc": "Persona Haru"},
    {"name": "Zorro", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/f/fd/Zorro.png", "desc": "Persona Morgana"},
    {"name": "Robin Hood", "series": "Persona 5 Royal", "gender": "Male", "rarity": "⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/0/0e/Robin_Hood.png", "desc": "Persona Akechi"},
    {"name": "Cendrillon", "series": "Persona 5 Royal", "gender": "Female", "rarity": "⭐⭐⭐⭐⭐", "type": "Persona", "img": "https://static.wikia.nocookie.net/megamitensei/images/1/1e/Cendrillon.png", "desc": "Persona Kasumi"},
]

# Simpan roll terakhir per channel buat $claim ala Mudae
LAST_ROLLS = {}

class ClaimView(discord.ui.View):
    def __init__(self, char):
        super().__init__(timeout=60); self.char=char; self.claimed=False
    @discord.ui.button(label="❤️ Claim", style=discord.ButtonStyle.danger)
    async def claim(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.claimed:
            await interaction.response.send_message("Udah di-claim! Telat!", ephemeral=True); return
        user=get_user_dict(interaction.user.id)
        if any(h["name"]==self.char["name"] for h in user["harem"]):
            await interaction.response.send_message(f"Lu udah punya {self.char['name']}!", ephemeral=True); return
        user["harem"].append(self.char); user["claims"]+=1; user["kakera"]+=50; user["last_claim"]=self.char; save_user(user)
        self.claimed=True
        for c in self.children: c.disabled=True
        await interaction.response.edit_message(content=f"🎉 **{interaction.user.display_name}** claim **{self.char['name']}** dari **{self.char['series']}**! +50 💎", view=self)
    @discord.ui.button(label="⭐ Like", style=discord.ButtonStyle.primary)
    async def like(self, interaction: discord.Interaction, button: discord.ui.Button):
        user=get_user_dict(interaction.user.id)
        if self.char["name"] not in [x["name"] for x in user["likes"]]:
            user["likes"].append(self.char); save_user(user)
            await interaction.response.send_message(f"Like {self.char['name']}!", ephemeral=True)
        else: await interaction.response.send_message("Udah lu like!", ephemeral=True)
    @discord.ui.button(label="💔 Wishlist", style=discord.ButtonStyle.secondary)
    async def wishlist(self, interaction: discord.Interaction, button: discord.ui.Button):
        user=get_user_dict(interaction.user.id)
        if self.char["name"] not in [x["name"] for x in user["wishlist"]]:
            user["wishlist"].append(self.char); save_user(user)
            await interaction.response.send_message(f"{self.char['name']} masuk wishlist!", ephemeral=True)
        else: await interaction.response.send_message("Udah di wishlist!", ephemeral=True)
    @discord.ui.button(label="👎 Dislike", style=discord.ButtonStyle.secondary)
    async def dislike(self, interaction: discord.Interaction, button: discord.ui.Button):
        user=get_user_dict(interaction.user.id)
        user["dislikes"].append(self.char); save_user(user)
        await interaction.response.send_message(f"Lu dislike {self.char['name']}!", ephemeral=True)

@bot.event
async def on_ready():
    print("LOGIN "+str(bot.user)); await bot.change_presence(activity=discord.Game("$k untuk gacha Persona! | $help"))

def weighted_pick(pool):
    def w(c):
        s = c["rarity"].count("⭐")
        if s <= 2: return 40
        if s == 3: return 30
        if s == 4: return 20
        return 10
    return random.choices(pool, weights=[w(c) for c in pool], k=1)[0]

def make_embed(char, author_name):
    warna=0xff69b4 if char["gender"]=="Female" else 0x3498db
    emoji="💖" if char["gender"]=="Female" else "💙"
    embed=discord.Embed(title=f"{emoji} {char['name']}", description=f"**Series:** {char['series']}\n**Type:** {char['type']} | **Gender:** {char['gender']}\n**Rarity:** {char['rarity']}\n**Desc:** {char.get('desc','')}\n\nReact ❤️ atau klik Claim sebelum 60 detik!", color=warna)
    embed.set_image(url=get_img(char)); embed.set_footer(text=f"Di-roll oleh {author_name} | $k p3 / p5 / persona / waifu / husbando | Total: {len(CHARACTERS)}")
    return embed

# ================= GACHA MUDAE STYLE =================
@bot.command(name="roll", aliases=["r","gacha","waifu","husbando","k","w","h"])
@commands.cooldown(1, 30, commands.BucketType.user)
async def roll(ctx, *args):
    pool=CHARACTERS
    if args:
        arg=" ".join(args).lower()
        if "human" in arg: pool=[c for c in CHARACTERS if c["type"]=="Human"]
        elif "persona" in arg or "demon" in arg: pool=[c for c in CHARACTERS if c["type"]=="Persona"]
        elif "p1" in arg: pool=[c for c in CHARACTERS if "Persona 1" in c["series"]]
        elif "p2" in arg: pool=[c for c in CHARACTERS if "Persona 2" in c["series"]]
        elif "p3" in arg: pool=[c for c in CHARACTERS if "Persona 3" in c["series"]]
        elif "p4" in arg: pool=[c for c in CHARACTERS if "Persona 4" in c["series"]]
        elif "p5" in arg: pool=[c for c in CHARACTERS if "Persona 5" in c["series"]]
        elif "female" in arg or "waifu" in arg: pool=[c for c in CHARACTERS if c["gender"]=="Female"]
        elif "male" in arg or "husbando" in arg: pool=[c for c in CHARACTERS if c["gender"]=="Male"]
    user=get_user_dict(ctx.author.id)
    pool_filtered=[c for c in pool if c["name"] not in [x["name"] for x in user["dislikes"]]]
    if pool_filtered: pool=pool_filtered
    char=weighted_pick(pool)
    user["rolls"]+=1; user["last_roll"]=time.time(); save_user(user)
    LAST_ROLLS[ctx.channel.id] = char
    msg = await ctx.send(embed=make_embed(char, ctx.author.display_name), view=ClaimView(char))
    try: await msg.add_reaction("❤️")
    except: pass

@bot.command(name="claim", aliases=["c"])
async def claim_cmd(ctx):
    char = LAST_ROLLS.get(ctx.channel.id)
    if not char: await ctx.send("Ga ada roll terbaru di channel ini! Roll dulu pake `$k`!"); return
    user=get_user_dict(ctx.author.id)
    if any(h["name"]==char["name"] for h in user["harem"]):
        await ctx.send(f"Lu udah punya {char['name']}!"); return
    user["harem"].append(char); user["claims"]+=1; user["kakera"]+=50; user["last_claim"]=char; save_user(user)
    await ctx.send(f"🎉 **{ctx.author.display_name}** claim **{char['name']}**! +50 💎")

@bot.command(name="poke")
async def poke(ctx, *, name: str = None):
    if not name: await ctx.send("Cara pake: `$poke Joker`"); return
    user=get_user_dict(ctx.author.id)
    for h in user["harem"]:
        if name.lower() in h["name"].lower():
            await ctx.send(random.choice([f"{h['name']}: 'Halo {ctx.author.display_name}! Kangen ya?'", f"{h['name']}: 'Jangan poke-poke terus! Malu tau! >///< '", f"{h['name']}: 'Ada apa? Mau jalan bareng?'", f"{h['name']}: '*tersenyum* Kamu selalu bikin aku semangat!'"])); return
    await ctx.send(f"Lu ga punya {name}! Claim dulu pake `$k`!")

@bot.command(name="profile", aliases=["pf","me"])
async def profile(ctx, member: discord.Member = None):
    t=member or ctx.author; user=get_user_dict(t.id)
    embed=discord.Embed(title=f"🎭 Profil {t.display_name}", description=f"**Bio:** {user['bio']}\n\n💎 Kakera: {user['kakera']}\n💖 Harem: {len(user['harem'])}\n⭐ Likes: {len(user['likes'])}\n💔 Wishlist: {len(user['wishlist'])}\n💍 Married: {len(user['married'])}\n🎲 Rolls: {user['rolls']} | Claims: {user['claims']}", color=0x9b59b6)
    if user["harem"]:
        last = user["harem"][-1]
        embed.add_field(name="Karakter Terbaru", value=last["name"], inline=False)
        embed.set_image(url=get_img(last))
    embed.set_thumbnail(url=t.display_avatar.url)
    await ctx.send(embed=embed)

@bot.command(name="bio")
async def bio(ctx, *, text: str = None):
    if not text: await ctx.send("Cara pake: `$bio Aku adalah Phantom Thief!`"); return
    user=get_user_dict(ctx.author.id); user["bio"]=text; save_user(user); await ctx.send(f"Bio lu diganti jadi: {text}")

@bot.command(name="search", aliases=["s","find"])
async def search(ctx, *, q: str = None):
    if not q: await ctx.send("Cara pake: `$search Joker`"); return
    res=[c for c in CHARACTERS if q.lower() in c["name"].lower() or q.lower() in c["series"].lower()]
    if not res: await ctx.send(f"Ga ketemu {q}!"); return
    txt=f"**Hasil search '{q}' ({len(res)}):**\n\n"
    for c in res[:15]: txt+=f"• **{c['name']}** - {c['series']} {c['rarity']}\n"
    await ctx.send(txt)

@bot.command(name="series")
async def series_cmd(ctx, *, name: str = None):
    if not name: await ctx.send("**SERIES:** Persona 1, Persona 2, Persona 3 Reload, Persona 4 Golden, Persona 5 Royal\nCara pake: `$series Persona 5 Royal`"); return
    res=[c for c in CHARACTERS if name.lower() in c["series"].lower()]
    if not res: await ctx.send("Ga ada series itu!"); return
    txt=f"**{res[0]['series']}** ({len(res)} karakter):\n\n"
    for c in res: txt+=f"• {c['name']} ({c['type']}) {c['rarity']}\n"
    if len(txt)>1900: txt=txt[:1900]+"..."
    await ctx.send(txt)

@bot.command(name="harem", aliases=["mm","m"])
async def harem(ctx, member: discord.Member = None):
    t=member or ctx.author; user=get_user_dict(t.id)
    if not user["harem"]: await ctx.send(f"{t.display_name} belum punya karakter! `$k` dulu!"); return
    txt=f"**Harem {t.display_name}** ({len(user['harem'])}) 💎 {user['kakera']}\n\n"
    for i,h in enumerate(user["harem"][:20],1):
        nick=user["custom_names"].get(h["name"], h["name"])
        txt+=f"{i}. **{nick}** - {h['series']} {h['rarity']}\n"
    if len(user["harem"])>20: txt+=f"\n... dan {len(user['harem'])-20} lainnya"
    await ctx.send(txt)

@bot.command(name="first")
async def first(ctx):
    user=get_user_dict(ctx.author.id)
    if not user["harem"]: await ctx.send("Lu belum punya karakter!"); return
    c=user["harem"][0]; await ctx.send(f"**Pertama lu:** {c['name']} - {c['series']} {c['rarity']}")

@bot.command(name="last")
async def last(ctx):
    user=get_user_dict(ctx.author.id)
    if not user["harem"]: await ctx.send("Lu belum punya karakter!"); return
    c=user["harem"][-1]
    embed=discord.Embed(title=f"Terakhir lu: {c['name']}", description=f"{c['series']} {c['rarity']}", color=0x9b59b6)
    embed.set_image(url=get_img(c)); await ctx.send(embed=embed)

@bot.command(name="random", aliases=["rand"])
async def random_cmd(ctx):
    all_harem=[]
    for u in get_all_users():
        for h in u["harem"]: all_harem.append((u["user_id"],h))
    if not all_harem: await ctx.send("Belum ada yang punya karakter!"); return
    uid,h=random.choice(all_harem)
    try: name=(await bot.fetch_user(int(uid))).display_name
    except: name="Someone"
    embed=discord.Embed(title=f"Random: {h['name']}", description=f"Punya {name} | {h['series']}", color=0x9b59b6)
    embed.set_image(url=get_img(h)); await ctx.send(embed=embed)

@bot.command(name="like", aliases=["likes"])
async def like_cmd(ctx, *, name: str = None):
    user=get_user_dict(ctx.author.id)
    if name:
        for c in CHARACTERS:
            if name.lower() in c["name"].lower():
                if c["name"] not in [x["name"] for x in user["likes"]]:
                    user["likes"].append(c); save_user(user); await ctx.send(f"Like {c['name']}!"); return
                else: await ctx.send("Udah lu like!"); return
        await ctx.send("Ga ketemu!"); return
    if not user["likes"]: await ctx.send("Belum like siapa-siapa!"); return
    txt=f"**Likes {ctx.author.display_name}:**\n\n"
    for h in user["likes"]: txt+=f"⭐ **{h['name']}** - {h['series']}\n"
    await ctx.send(txt)

@bot.command(name="likeall")
async def likeall(ctx, *, series: str = None):
    if not series: await ctx.send("Cara pake: `$likeall Persona 5 Royal`"); return
    user=get_user_dict(ctx.author.id); added=0
    for c in CHARACTERS:
        if series.lower() in c["series"].lower() and c["name"] not in [x["name"] for x in user["likes"]]:
            user["likes"].append(c); added+=1
    save_user(user); await ctx.send(f"Berhasil like {added} karakter dari {series}!")

@bot.command(name="dislike")
async def dislike_cmd(ctx, *, name: str = None):
    user=get_user_dict(ctx.author.id)
    if not name:
        if not user["dislikes"]: await ctx.send("Belum dislike siapa-siapa!"); return
        txt="**Dislike lu:**\n\n"
        for h in user["dislikes"]: txt+=f"👎 **{h['name']}**\n"
        await ctx.send(txt); return
    for c in CHARACTERS:
        if name.lower() in c["name"].lower():
            user["dislikes"].append(c); save_user(user); await ctx.send(f"Lu dislike {c['name']}!"); return
    await ctx.send("Ga ketemu!")

@bot.command(name="wishlist", aliases=["wl"])
async def wishlist_cmd(ctx):
    user=get_user_dict(ctx.author.id)
    if not user["wishlist"]: await ctx.send("Wishlist kosong!"); return
    txt=f"**Wishlist {ctx.author.display_name}:**\n\n"
    for h in user["wishlist"]: txt+=f"💔 **{h['name']}** - {h['series']}\n"
    await ctx.send(txt)

@bot.command(name="wish")
async def wish(ctx, *, name: str = None):
    if not name: await ctx.send("Cara pake: `$wish Joker`"); return
    user=get_user_dict(ctx.author.id)
    for c in CHARACTERS:
        if name.lower() in c["name"].lower():
            if c["name"] not in [x["name"] for x in user["wishlist"]]:
                user["wishlist"].append(c); save_user(user); await ctx.send(f"{c['name']} masuk wishlist!"); return
            else: await ctx.send("Udah di wishlist!"); return
    await ctx.send("Ga ketemu!")

@bot.command(name="divorce", aliases=["cerai","div"])
async def divorce(ctx, *, name: str = None):
    if not name: await ctx.send("Cara pake: `$divorce Joker`"); return
    user=get_user_dict(ctx.author.id)
    for h in list(user["harem"]):
        if name.lower() in h["name"].lower():
            user["harem"].remove(h); user["kakera"]+=20; save_user(user); await ctx.send(f"Lu cerai sama {h['name']}! +20 💎"); return
    await ctx.send(f"Lu ga punya {name}!")

@bot.command(name="marry", aliases=["nikah","merry"])
async def marry(ctx, *, name: str = None):
    if not name: await ctx.send("Cara pake: `$marry Ann Takamaki` - Butuh 500 kakera!"); return
    user=get_user_dict(ctx.author.id)
    for h in user["harem"]:
        if name.lower() in h["name"].lower():
            if h["name"] in [x["name"] for x in user["married"]]: await ctx.send("Udah lu nikahin!"); return
            if user["kakera"]<500: await ctx.send(f"Kurang kakera! Lu punya {user['kakera']}, butuh 500!"); return
            user["kakera"]-=500; user["married"].append(h); save_user(user)
            embed=discord.Embed(title=f"💍 SELAMAT! Lu nikah sama {h['name']}!", description="-500 💎", color=0xff69b4)
            embed.set_image(url=get_img(h)); await ctx.send(embed=embed); return
    await ctx.send(f"Lu ga punya {name}! Claim dulu!")

@bot.command(name="give", aliases=["kasih"])
async def give(ctx, member: discord.Member = None, *, name: str = None):
    if not member or not name: await ctx.send("Cara pake: `$give @temen Joker`"); return
    user=get_user_dict(ctx.author.id); target=get_user_dict(member.id)
    for h in list(user["harem"]):
        if name.lower() in h["name"].lower():
            user["harem"].remove(h); target["harem"].append(h); save_user(user); save_user(target); await ctx.send(f"Lu kasih **{h['name']}** ke {member.display_name}!"); return
    await ctx.send(f"Lu ga punya {name}!")

@bot.command(name="trade")
async def trade(ctx, member: discord.Member = None, *, names: str = None):
    if not member or not names: await ctx.send("Cara pake: `$trade @temen Joker | Ann`"); return
    if "|" not in names: await ctx.send("Pake `|` ya! Contoh: `$trade @temen Joker | Ann`"); return
    my_name, their_name = [x.strip() for x in names.split("|")]
    user=get_user_dict(ctx.author.id); target=get_user_dict(member.id)
    my_char=None; their_char=None
    for h in user["harem"]:
        if my_name.lower() in h["name"].lower(): my_char=h; break
    for h in target["harem"]:
        if their_name.lower() in h["name"].lower(): their_char=h; break
    if not my_char: await ctx.send(f"Lu ga punya {my_name}!"); return
    if not their_char: await ctx.send(f"{member.display_name} ga punya {their_name}!"); return
    user["harem"].remove(my_char); target["harem"].remove(their_char)
    user["harem"].append(their_char); target["harem"].append(my_char); save_user(user); save_user(target)
    await ctx.send(f"🔄 **TRADE BERHASIL!**\n{ctx.author.display_name} kasih {my_char['name']} -> {member.display_name}\n{member.display_name} kasih {their_char['name']} -> {ctx.author.display_name}")

@bot.command(name="gift", aliases=["kasihkakera"])
async def gift(ctx, member: discord.Member = None, amount: int = 0):
    if not member or amount<=0: await ctx.send("Cara pake: `$gift @temen 100`"); return
    user=get_user_dict(ctx.author.id); target=get_user_dict(member.id)
    if user["kakera"]<amount: await ctx.send("Kakera lu ga cukup!"); return
    user["kakera"]-=amount; target["kakera"]+=amount; save_user(user); save_user(target); await ctx.send(f"Lu gift {amount} 💎 ke {member.display_name}!")

@bot.command(name="top", aliases=["leaderboard","lb"])
async def top(ctx):
    users=get_all_users(); sorted_users=sorted(users, key=lambda x: len(x["harem"]), reverse=True)[:10]
    txt="**🏆 TOP SULTAN PERSONA 🏆**\n\n"
    for i,u in enumerate(sorted_users,1):
        try: name=(await bot.fetch_user(int(u["user_id"]))).display_name
        except: name=f"User {u['user_id'][:5]}"
        txt+=f"{i}. **{name}** - {len(u['harem'])} karakter | {u['kakera']} 💎 | {u['claims']} claims\n"
    await ctx.send(txt)

@bot.command(name="kakera", aliases=["bal","duit","fragment","kag","kakeras"])
async def kakera(ctx, member: discord.Member = None):
    t=member or ctx.author; user=get_user_dict(t.id)
    await ctx.send(f"💎 **{t.display_name}** punya **{user['kakera']}** Twilight Fragment!\nRoll: {user['rolls']} | Claims: {user['claims']} | Harem: {len(user['harem'])} | Married: {len(user['married'])}")

@bot.command(name="rolls", aliases=["rollleft"])
async def rolls_cmd(ctx):
    await ctx.send("Roll lu unlimited, tapi cooldown 30 detik per roll! Ketik `$tu` buat cek cooldown!")

@bot.command(name="tu", aliases=["timeup"])
async def tu(ctx):
    user=get_user_dict(ctx.author.id)
    elapsed=time.time()-user.get("last_roll",0)
    if elapsed>=30: await ctx.send("✅ Roll lu udah bisa! Gas `$k`!")
    else: await ctx.send(f"⏳ Tunggu {int(30-elapsed)} detik lagi buat roll!")

@bot.command(name="daily", aliases=["dk"])
@commands.cooldown(1, 86400, commands.BucketType.user)
async def daily(ctx):
    user=get_user_dict(ctx.author.id); user["kakera"]+=200; save_user(user); await ctx.send(f"Daily! +200 💎! Sekarang {user['kakera']} 💎")

@bot.command(name="vote")
async def vote(ctx):
    user=get_user_dict(ctx.author.id); user["kakera"]+=100; user["votes"]+=1; save_user(user); await ctx.send(f"Makasih udah vote! +100 💎! Total vote lu: {user['votes']}")

@bot.command(name="shop")
async def shop(ctx):
    await ctx.send("**🛒 SHOP TWILIGHT**\n\n`$buy roll` - Beli 1 roll extra - 100 💎\n`$buy marry` - Cincin nikah - 500 💎\n`$buy rename` - Ganti nama - 50 💎")

@bot.command(name="buy")
async def buy(ctx, *, item: str = None):
    if not item: await ctx.send("Cara pake: `$buy roll` / `$buy marry` - Liat `$shop`!"); return
    user=get_user_dict(ctx.author.id)
    if "roll" in item.lower():
        if user["kakera"]<100: await ctx.send("Kurang kakera!"); return
        user["kakera"]-=100
        char=weighted_pick(CHARACTERS); user["harem"].append(char); user["claims"]+=1; save_user(user)
        embed=discord.Embed(title=f"Lu beli roll! Dapet {char['name']}", description=f"{char['series']} {char['rarity']} | -100 💎", color=0x9b59b6)
        embed.set_image(url=get_img(char)); await ctx.send(embed=embed)
    elif "marry" in item.lower():
        await ctx.send("Buat nikah pake `$marry [nama]` aja! Butuh 500 💎!")
    else: await ctx.send("Item ga ada! Cek `$shop`!")

@bot.command(name="rename")
async def rename(ctx, *, args: str = None):
    if not args or "|" not in args: await ctx.send("Cara pake: `$rename Joker | Jojo`"); return
    old, new = [x.strip() for x in args.split("|")]
    user=get_user_dict(ctx.author.id)
    for h in user["harem"]:
        if old.lower() in h["name"].lower():
            user["custom_names"][h["name"]]=new; save_user(user); await ctx.send(f"Nama {h['name']} diganti jadi **{new}**!"); return
    await ctx.send(f"Lu ga punya {old}!")

@bot.command(name="info", aliases=["char"])
async def info(ctx, *, name: str = None):
    if not name: await ctx.send("Cara pake: `$info Joker`"); return
    for c in CHARACTERS:
        if name.lower() in c["name"].lower():
            embed=discord.Embed(title=c["name"], description=f"Series: {c['series']}\nType: {c['type']}\nGender: {c['gender']}\nRarity: {c['rarity']}\nDesc: {c.get('desc','')}", color=0x9b59b6)
            embed.set_image(url=get_img(c)); await ctx.send(embed=embed); return
    await ctx.send(f"Ga ketemu {name}!")

@bot.command(name="list")
async def list_chars(ctx):
    txt=f"**Total {len(CHARACTERS)} karakter!**\n\n"
    for s in ["Persona 1","Persona 2","Persona 3","Persona 4","Persona 5"]:
        chars=[c for c in CHARACTERS if s in c["series"]]
        txt+=f"**{s}** ({len(chars)}): "+", ".join([c["name"] for c in chars[:8]])+"\n\n"
    txt+="`$info [nama]` buat detail! `$series Persona 5 Royal` buat list full!"
    await ctx.send(txt)

@bot.command(name="help", aliases=["h","commands"])
async def help_cmd(ctx):
    await ctx.send("""**🎭 PERSONAE - MUDAE VERSI PERSONA! 🎭**
**Prefix: `P!` atau `$` - Sama aja!**
**GACHA MUDAE:** `$k` - Roll | `$k waifu` / `$k husbando` / `$k human` / `$k persona` / `$k p1` / `$k p2` / `$k p3` / `$k p4` / `$k p5` | `$tu` | `$rolls` | `$claim`
**RNG:** ⭐⭐ 40% | ⭐⭐⭐ 30% | ⭐⭐⭐⭐ 20% | ⭐⭐⭐⭐⭐ 10% LANGKA!
**KOLEKSI:** `$mm` / `$harem` | `$profile` | `$bio [teks]` | `$first` / `$last` | `$random` | `$like [nama]` | `$likeall [series]` | `$dislike [nama]` | `$wishlist` / `$wish [nama]` | `$divorce [nama]` | `$marry [nama]` | `$rename [lama] | [baru]` | `$poke [nama]` | `$info [nama]` | `$search [nama]` | `$series [nama]` | `$list`
**SOSIAL:** `$give @temen [nama]` | `$trade @temen [punya lu] | [punya dia]` | `$gift @temen [jumlah]`
**EKONOMI:** `$kag` / `$kakera` | `$daily` | `$vote` | `$shop` / `$buy roll` | `$top`
**DATABASE: Data kesimpen di SQLite, aman pindah server!**
**Cooldown: 30 detik! Claim: 60 detik!**
""")

@roll.error
async def roll_error(ctx, error):
    if isinstance(error, commands.CommandOnCooldown):
        await ctx.send(f"Cooldown! Tunggu {int(error.retry_after)} detik lagi! Cek `$tu`!")

bot.run(TOKEN)
