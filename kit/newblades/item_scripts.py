"""Writes the item scripts (Daedalus, the script language of Gothic)."""

from .swords import Sword

GAMES = {1: "Gothic 1", 2: "Gothic II"}

ITEM = """\
// {tier} {kind}: {parts}
instance {item_name} (C_Item)
{{
	name			= "{name}";
	mainflag		= ITEM_KAT_NF;
	flags			= {flags};
	material		= MAT_METAL;
	value			= {value};
	damageTotal		= {damage};
	damagetype		= DAM_EDGE;
	range			= {range};
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= {strength};
	visual			= "{item_name}.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= {hands};
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
}};
"""


def script_name(game: int, language: str) -> str:
    return f"NB_Swords_G{game}_{language}.d"


def write_script(swords: list[Sword], game: int, language: str) -> str:
    """All swords as item instances. `language` is DE or EN."""
    title = f"// New Blades: {len(swords)} swords for {GAMES[game]}\n"
    return "\n".join([title] + [_item(sword, game, language) for sword in swords])


def _item(sword: Sword, game: int, language: str) -> str:
    stats = sword.gothic1 if game == 1 else sword.gothic2
    return ITEM.format(
        tier=sword.tier.capitalize(),
        kind=sword.kind,
        parts=" / ".join((sword.blade, sword.guard, sword.grip, sword.pommel)),
        item_name=sword.item_name,
        name=sword.german_name if language == "DE" else sword.name,
        flags="ITEM_2HD_SWD" if sword.is_two_handed else "ITEM_SWD",
        hands="NAME_TwoHanded" if sword.is_two_handed else "NAME_OneHanded",
        value=stats.value,
        damage=stats.damage,
        range=stats.range,
        strength=stats.strength,
    )
