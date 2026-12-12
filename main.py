import discord, os, asyncio
from discord.ext import commands
from prefix import get_prefix

TOKEN = os.getenv("DISCORD_TOKEN")
OWNER_ID = 958208855974768690

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix=get_prefix, intents=intents, help_command=None)

COGS = [
    "cogs.catching",
    "cogs.battling",
    "cogs.trading",
    "cogs.economy",
    "cogs.profile",
    "cogs.guild",
    "cogs.quest",
    "cogs.velvet",
]

@bot.command(name="prefix", aliases=["setprefix"])
async def prefix_cmd(ctx, new_prefix: str = None):
    from prefix import load_prefixes, save_prefixes
    if not ctx.author.guild_permissions.manage_guild and ctx.author.id != OWNER_ID:
        await ctx.send("Cuma admin server / owner yang bisa ganti prefix!")
        return
    if not new_prefix:
        prefixes = load_prefixes()
        cur = prefixes.get(str(ctx.guild.id), "P!")
        e = discord.Embed(title="Prefix", description=f"Prefix sekarang: `{cur}`\n\nCara ganti: `P!prefix !` / `P!prefix ?` / `P!prefix P!`\nMax 3 karakter!", color=0x2b2d31)
        await ctx.send(embed=e)
        return
    if len(new_prefix) > 3:
        await ctx.send("Prefix max 3 karakter!")
        return
    prefixes = load_prefixes()
    prefixes[str(ctx.guild.id)] = new_prefix
    save_prefixes(prefixes)
    await ctx.send(f"Prefix diganti jadi `{new_prefix}`! Coba `{new_prefix}help`!")

@bot.command(name="resetprefix")
async def resetprefix_cmd(ctx):
    from prefix import load_prefixes, save_prefixes
    if not ctx.author.guild_permissions.manage_guild and ctx.author.id != OWNER_ID:
        await ctx.send("Cuma admin / owner!")
        return
    prefixes = load_prefixes()
    prefixes.pop(str(ctx.guild.id), None)
    save_prefixes(prefixes)
    await ctx.send("Prefix di-reset ke `P!`!")

async def load_all():
    for cog in COGS:
        try:
            await bot.load_extension(cog)
            print(f"Loaded {cog}")
        except Exception as e:
            print(f"Gagal load {cog}: {e}")

@bot.event
async def on_ready():
    print(f"READY! {bot.user}")
    await bot.change_presence(activity=discord.Game(name="P!help | Persona V20K"))

async def main():
    async with bot:
        await load_all()
        await bot.start(TOKEN)

if __name__ == "__main__":
    asyncio.run(main())
