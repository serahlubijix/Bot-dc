import discord, os, requests
from discord.ext import commands

TOKEN = os.getenv("DISCORD_TOKEN")
GROQ_KEY = os.getenv("GROQ_API_KEY", "")

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents, help_command=None)

# Simpan history chat per user biar AI inget obrolan!
HISTORY = {}

def call_ai(prompt, user_id):
    if not GROQ_KEY:
        return "❌ API Key belum di-set! Owner suruh set GROQ_API_KEY di Railway dulu!"
    try:
        # Ambil history terakhir 8 pesan biar nyambung!
        hist = HISTORY.get(str(user_id), [])[-8:]
        msgs = [{"role": "system", "content": "Kamu adalah Maintanan, bot Discord yang energetik, lucu, gaul Indonesia, ramah banget. Kamu suka ngobrol, becanda, bantu jawab apa aja. Panggil user 'Kak'. Jawab singkat tapi asik, pake emoji, jangan kaku kayak robot. Kamu tinggal di Discord, temen nongkrong semua orang. Jangan pernah ngaku kamu Meta AI / ChatGPT / Groq / Llama, kamu adalah Maintanan. Kalo ditanya siapa yang buat kamu, jawab: welp_dodgeit yang bikin aku!"}]
        msgs += hist
        msgs.append({"role": "user", "content": prompt})
        r = requests.post("https://api.groq.com/openai/v1/chat/completions", headers={"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"}, json={"model": "llama-3.3-70b-versatile", "messages": msgs, "max_tokens": 600, "temperature": 0.8}, timeout=30).json()
        jawaban = r["choices"][0]["message"]["content"]
        # Simpan ke history
        HISTORY.setdefault(str(user_id), []).append({"role": "user", "content": prompt})
        HISTORY[str(user_id)].append({"role": "assistant", "content": jawaban})
        # Biar ga kepanjangan, simpan max 20 aja
        if len(HISTORY[str(user_id)]) > 20:
            HISTORY[str(user_id)] = HISTORY[str(user_id)][-20:]
        return jawaban
    except Exception as e:
        return f"❌ AI lagi error! Coba lagi bentar ya! ({str(e)[:80]})"

class AIView(discord.ui.View):
    def __init__(self, uid, prompt, jawaban):
        super().__init__(timeout=300)
        self.uid = uid
        self.prompt = prompt
        self.jawaban = jawaban

    @discord.ui.button(label="🔄 Regenerate", style=discord.ButtonStyle.primary)
    async def regen(self, i, b):
        await i.response.defer()
        baru = call_ai(self.prompt, self.uid)
        self.jawaban = baru
        await i.edit_original_response(content=f"**Kamu:** {self.prompt}\n\n**Maintanan:** {baru}", view=self)

    @discord.ui.button(label="📝 Ringkas", style=discord.ButtonStyle.secondary)
    async def ringkas(self, i, b):
        await i.response.defer()
        ringkasan = call_ai(f"Ringkas ini jadi 2 kalimat singkat, pake bahasa gaul Indonesia: {self.jawaban}", self.uid)
        await i.edit_original_response(content=f"**Ringkasan:**\n{ringkasan}", view=self)

    @discord.ui.button(label="🌐 Terjemahkan", style=discord.ButtonStyle.secondary)
    async def translate(self, i, b):
        await i.response.defer()
        trans = call_ai(f"Terjemahkan ini ke Bahasa Inggris yang gaul: {self.jawaban}", self.uid)
        await i.edit_original_response(content=f"**Translate (English):**\n{trans}", view=self)

    @discord.ui.button(label="🗑️ Hapus", style=discord.ButtonStyle.danger)
    async def hapus(self, i, b):
        try:
            await i.message.delete()
        except:
            await i.response.send_message("Udah dihapus!", ephemeral=True)

    @discord.ui.button(label="🧹 Reset Chat", style=discord.ButtonStyle.secondary)
    async def reset(self, i, b):
        HISTORY[str(self.uid)] = []
        await i.response.send_message("Chat di-reset! Aku udah lupa obrolan tadi! Mulai baru yuk! 🧹", ephemeral=True)

@bot.event
async def on_ready():
    print(f"LOGIN {bot.user}")
    try:
        await bot.tree.sync()
        print("SYNC OK - FOKUS CHAT MODE!")
    except Exception as e:
        print(e)
    await bot.change_presence(activity=discord.Game("💬 Chat sama aku! /ai atau tag aku!"))

@bot.event
async def on_message(msg):
    if msg.author.bot:
        return
    # Kalo bot di-tag, langsung bales pake AI! Kayak bot temen lu!
    if bot.user in msg.mentions:
        prompt = msg.content.replace(f"<@{bot.user.id}>", "").replace(f"<@!{bot.user.id}>", "").strip()
        if not prompt:
            await msg.reply("Halo Kak! Ada apa? Tanya aja apa aja ke aku! 💬")
            return
        async with msg.channel.typing():
            jawaban = call_ai(prompt, msg.author.id)
            view = AIView(msg.author.id, prompt, jawaban)
            await msg.reply(f"**Kamu:** {prompt}\n\n**Maintanan:** {jawaban}", view=view)
        return
    await bot.process_commands(msg)

@bot.tree.command(name="ai", description="Ngobrol sama AI Maintanan! Kayak CaveineAI!")
async def ai_cmd(i:discord.Interaction, pesan: str):
    await i.response.defer()
    jawaban = call_ai(pesan, i.user.id)
    view = AIView(i.user.id, pesan, jawaban)
    await i.followup.send(f"**Kamu:** {pesan}\n\n**Maintanan:** {jawaban}", view=view)

@bot.tree.command(name="tanya", description="Tanya apa aja ke Maintanan!")
async def tanya_cmd(i:discord.Interaction, pertanyaan: str):
    await i.response.defer()
    jawaban = call_ai(pertanyaan, i.user.id)
    view = AIView(i.user.id, pertanyaan, jawaban)
    await i.followup.send(f"**Kamu:** {pertanyaan}\n\n**Maintanan:** {jawaban}", view=view)

@bot.tree.command(name="ping", description="Cek bot hidup apa engga!")
async def ping_cmd(i:discord.Interaction):
    await i.response.send_message(f"PONG! 🏓 Ping: **{int(bot.latency*1000)}ms** | Bot FOKUS CHAT lagi ON! 💬")

@bot.tree.command(name="reset", description="Lupain obrolan tadi! Mulai chat baru!")
async def reset_cmd(i:discord.Interaction):
    HISTORY[str(i.user.id)] = []
    await i.response.send_message("Chat di-reset! Aku udah lupa obrolan tadi! Mulai baru yuk! 🧹", ephemeral=True)

@bot.tree.command(name="help", description="Lihat semua command!")
async def help_cmd(i:discord.Interaction):
    await i.response.send_message("**💬 MAINTANAN - FOKUS CHAT!**\n\n`/ai [pesan]` - Ngobrol sama AI + tombol Regenerate / Ringkas / Terjemahkan / Hapus\n`/tanya [pertanyaan]` - Sama kayak /ai\n`@Maintanan [pesan]` - Tag aku langsung,`@Maintanan [pesan]` - Tag aku langsung, langsung dibales!
`/reset` - Lupa in obrolan tadi
`/ping` - Cek bot hidup apa engga

**Tombolnya:**
🔄 Regenerate = Jawab ulang
📝 Ringkas = Ringkas jawaban
🌐 Terjemahkan = Translate ke Inggris
🗑️ Hapus = Hapus pesan
🧹 Reset Chat = Lupa in obrolan")

bot.run(TOKEN)
