import json

def load_prefixes():
    try:
        with open("prefixes.json", "r") as f:
            return json.load(f)
    except:
        return {}

def save_prefixes(d):
    try:
        with open("prefixes.json", "w") as f:
            json.dump(d, f)
    except:
        pass

def get_prefix(bot, message):
    if not message.guild:
        return ["P!", "$", "p!", "P!"]
    prefixes = load_prefixes()
    custom = prefixes.get(str(message.guild.id))
    if custom:
        return [custom, "P!", "p!"]
    return ["P!", "$", "p!", "P!"]
