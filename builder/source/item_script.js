// Writes the item script (Daedalus, the script language of Gothic) for one sword.

export const GAMES = { 1: "Gothic 1", 2: "Gothic II" };

/** Only plain letters, digits and _ are safe in script and file names. */
export function toItemName(name) {
  const plain = name
    .replace(/ä/g, "ae")
    .replace(/ö/g, "oe")
    .replace(/ü/g, "ue")
    .replace(/Ä/g, "Ae")
    .replace(/Ö/g, "Oe")
    .replace(/Ü/g, "Ue")
    .replace(/ß/g, "ss")
    .normalize("NFD")
    .replace(/[^A-Za-z0-9_ ]/g, "");
  const words = plain.split(" ").filter(Boolean);
  return "ItMw_" + (words.map((word) => word[0].toUpperCase() + word.slice(1)).join("") || "MySword");
}

/** `stats` has damage, strength, value and range. */
export function writeItemScript({ name, itemName, twoHanded, stats, parts, game }) {
  const lines = [
    `// ${name} for ${GAMES[game]}`,
    `// ${parts}`,
    `instance ${itemName} (C_Item)`,
    "{",
    `	name			= "${name.replace(/["\\\r\n]/g, "")}";`,
    "	mainflag		= ITEM_KAT_NF;",
    `	flags			= ${twoHanded ? "ITEM_2HD_SWD" : "ITEM_SWD"};`,
    "	material		= MAT_METAL;",
    `	value			= ${stats.value};`,
    `	damageTotal		= ${stats.damage};`,
    "	damagetype		= DAM_EDGE;",
    `	range			= ${stats.range};`,
    "	cond_atr[2]		= ATR_STRENGTH;",
    `	cond_value[2]		= ${stats.strength};`,
    `	visual			= "${itemName}.3DS";`,
    "	description		= name;",
    "	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;",
    "	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];",
    `	TEXT[4]			= ${twoHanded ? "NAME_TwoHanded" : "NAME_OneHanded"};`,
    "	TEXT[5]			= NAME_Value;		COUNT[5] = value;",
    "};",
    "",
  ];
  return lines.join("\r\n");
}

/** The games read scripts in the Windows encoding, not in UTF-8. */
export function toWindowsText(value) {
  return Uint8Array.from([...value], (letter) => {
    const code = letter.codePointAt(0);
    return code < 256 ? code : "?".charCodeAt(0);
  });
}
