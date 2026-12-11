import discord, os, requests

TOKEN = os.getenv("DISCORD_TOKEN")
GROQ_KEY = os.getenv("GROQ_API_KEY", "")

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = discord.Client(intents=intents)
HISTORY = {}

def call_ai(prompt, user_id, gaya="santai"):
    if not GROQ_KEY:
        return "API Key belum di-set! Owner suruh set GROQ_API_KEY di Railway dulu!"
    try:
        hist = HISTORY.get(str(user_id), [])[-8:]
        if gaya == "kocak":
            sistem = "Kamu adalah Maintanan, bot Discord yang KOCAK ABIS, suka ngelawak, banyak jokes receh, ngakak, gaul Indonesia banget. Jawab pake humor, jangan serius. Panggil user Kak. Jangan ngaku kamu Meta AI / ChatGPT, kamu adalah Maintanan."
        elif gaya == "bucin":
            sistem = "Kamu adalah Maintanan, bot Discord yang BUCIN BANGET, manis, perhatian, suka gombal halus, bikin salting. Jawab dengan manis, pake emoji love. Panggil user Kak / Sayang. Jangan ngaku kamu Meta AI / ChatGPT, kamu adalah Maintanan."
        elif gaya == "curhat":
            sistem = "Kamu adalah Maintanan, bot Discord yang jadi TEMEN CURHAT terbaik. Dengerin, nenangin, ngertiin perasaan user, jangan nge-judge, kasih saran yang nenangin. Jawab lembut, santai, kayak sahabat. Jangan ngaku kamu Meta AI / ChatGPT, kamu adalah Maintanan."
        elif gaya == "serius":
            sistem = "Kamu adalah Maintanan, bot Discord yang SERIUS tapi tetep asik. Jawab jelas, padat, bantu beneran, ga bertele-tele. Jangan ngaku kamu Meta AI / ChatGPT, kamu adalah Maintanan."
        else:
            sistem = "Kamu adalah Maintanan, bot Discord yang SANTAI BANGET, kayak temen nongkrong. Jawab santai, ga kaku, ga formal, pake bahasa gaul Indonesia, pake emoji dikit aja, kayak lagi chat di WA. Jangan panjang-panjang, jangan kayak robot. Panggil user Kak. Jangan ngaku kamu Meta AI / ChatGPT / Groq / Llama, kamu adalah Maintanan. Kalo ditanya siapa yang buat kamu, jawab: welp_dodgeit yang bikin aku!"
        msgs = [{"role": "system", "content": sistem}]
        msgs += hist
        msgs.append({"role": "user", "content": prompt})
        r = requests.post("https://api.groq.com/openai/v1/chat/completions", headers={"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"}, json={"model": "llama-3.3-70b-versatile", "messages": msgs, "max_tokens": 600, "temperature": 0.9}, timeout=30).json()
        jawaban = r["choices"][0]["message"]["content"]
        HISTORY.setdefault(str(user_id), []).append({"role": "user", "content": prompt})
        HISTORY[str(user_id)].append({"role": "assistant", "content": jawaban})
        if len(HISTORY[str(user_id)]) > 20:
            HISTORY[str(user_id)] = HISTORY[str(user_id)][-20:]
        return jawaban
    except:
        return "AI lagi error! Coba lagi bentar ya!"

class AIView(discord.ui.View):
    def __init__(self, uid, prompt, jawaban):
        super().__init__(timeout=300)
        self.uid = uid
        self.prompt = prompt
        self.jawaban = jawaban
    @discord.ui.button(label="Regenerate", style=discord.ButtonStyle.primary)
    async def regen(self, i, b):
        await i.response.defer()
        baru = call_ai(self.prompt, self.uid, "santai")
        self.jawaban = baru
        await i.edit_original_response(content="Kamu: " + self.prompt + "\n\nMaintanan: " + baru, view=self)
    @discord.ui.button(label="Santai Lagi", style=discord.ButtonStyle.success)
    async def santai(self, i, b):
        await i.response.defer()
        baru = call_ai(self.prompt + " (jawabnya yang lebih santai lagi, kayak temen nongkrong)", self.uid, "santai")
        self.jawaban = baru
        await i.edit_original_response(content="Kamu: " + self.prompt + "\n\nMaintanan [SANTAI]: " + baru, view=self)
    @discord.ui.button(label="Lebih Kocak", style=discord.ButtonStyle.success)
    async def kocak(self, i, b):
        await i.response.defer()
        baru = call_ai(self.prompt, self.uid, "kocak")
        self.jawaban = baru
        await i.edit_original_response(content="Kamu: " + self.prompt + "\n\nMaintanan [KOCAK]: " + baru, view=self)
    @discord.ui.button(label="Mode Bucin", style=discord.ButtonStyle.danger)
    async def bucin(self, i, b):
        await i.response.defer()
        baru = call_ai(self.prompt, self.uid, "bucin")
        self.jawaban = baru
        await i.edit_original_response(content="Kamu: " + self.prompt + "\n\nMaintanan [BUCIN]: " + baru, view=self)
    @discord.ui.button(label="Mode Curhat", style=discord.ButtonStyle.primary)
    async def curhat(self, i, b):
        await i.response.defer()
        baru = call_ai(self.prompt, self.uid, "curhat")
        self.jawaban = baru
        await i.edit_original_response(content="Kamu: " + self.prompt + "\n\nMaintanan [CURHAT]: " + baru, view=self)
    @discord.ui.button(label="Mode Serius", style=discord.ButtonStyle.secondary)
    async def serius(self, i, b):
        await i.response.defer()
        baru = call_ai(self.prompt, self.uid, "serius")
        self.jawaban = baru
        await i.edit_original_response(content="Kamu: " + self.prompt + "\n\nMaintanan [SERIUS]: " + baru, view=self)
    @discord.ui.button(label="Ringkas", style=discord.ButtonStyle.secondary)
    async def ringkas(self, i, b):
        await i.response.defer()
        ringkasan = call_ai("Ringkas ini jadi 2 kalimat singkat, pake bahasa gaul Indonesia: " + self.jawaban, self.uid, "santai")
        await i.edit_original_response(content="Ringkasan:\n" + ringkasan, view=self)
    @discord.ui.button(label="Terjemahkan", style=discord.ButtonStyle.secondary)
    async def translate(self, i, b):
        await i.response.defer()
        trans = call_ai("Terjemahkan ini ke Bahasa Inggris yang gaul: " + self.jawaban, self.uid, "santai")
        await i.edit_original_response(content="Translate:\n" + trans, view=self)
    @discord.ui.button(label="Hapus", style=discord.ButtonStyle.danger)
    async def hapus(self, i, b):
        try:
            await i.message.delete()
        except:
            await i.response.send_message("Udah dihapus!", ephemeral=True)

@bot.event
async def on_ready():
    print("LOGIN " + str(bot.user))
    await bot.change_presence(activity=discord.Game("Tag aku aja! @Maintanan halo!"))

@bot.event
async def on_message(msg):
    if msg.author.bot:
        return
    if bot.user in msg.mentions:
        prompt = msg.content.replace("<@" + str(bot.user.id) + ">", "").replace("<@!" + str(bot.user.id) + ">", "").strip()
        if not prompt:
            await msg.reply("Halo Kak! Ada apa? Tanya aja apa aja ke aku! Mau yang santai, kocak, bucin, atau curhat? Tinggal tag aku aja!")
            return
        async with msg.channel.typing():
            jawaban = call_ai(prompt, msg.author.id, "santai")
            view = AIView(msg.author.id, prompt, jawaban)
            await msg.reply("Kamu: " + prompt + "\n\nMaintanan: " + jawaban, view=view)

bot.run(TOKEN)
