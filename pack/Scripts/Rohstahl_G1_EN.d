// Rohstahl: 42 swords for Gothic 1

// Common one-hander: Stepped blade / Riveted steel cross / Brown leather / Bronze disc
instance ItMw_RS_Sellsword (C_Item)
{
	name			= "Sellsword";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 555;
	damageTotal		= 37;
	damagetype		= DAM_EDGE;
	range			= 110;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 16;
	visual			= "ItMw_RS_Sellsword.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Scrap short sword: Snapped stub / Bent iron bar / Red rag / Rusted ring
instance ItMw_RS_SnappedBlade (C_Item)
{
	name			= "Snapped Blade";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 8;
	damageTotal		= 9;
	damagetype		= DAM_EDGE;
	range			= 70;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 5;
	visual			= "ItMw_RS_SnappedBlade.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Scrap long sword: Rusted wave / Rusted cross / Ribbed cord / Iron nut
instance ItMw_RS_RustTongue (C_Item)
{
	name			= "Rust Tongue";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 140;
	damageTotal		= 30;
	damagetype		= DAM_EDGE;
	range			= 120;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 24;
	visual			= "ItMw_RS_RustTongue.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Scrap two-hander: Hammered gate bar / Bent iron bar / Tool handle / Hammered cap
instance ItMw_RS_GateIron (C_Item)
{
	name			= "Gate Iron";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_2HD_SWD;
	material		= MAT_METAL;
	value			= 200;
	damageTotal		= 48;
	damagetype		= DAM_EDGE;
	range			= 140;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 28;
	visual			= "ItMw_RS_GateIron.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_TwoHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Common short sword: Clipped knife / Dark disc / Studded leather / Bronze disc
instance ItMw_RS_SkinnersBlade (C_Item)
{
	name			= "Skinner's Blade";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 105;
	damageTotal		= 17;
	damagetype		= DAM_EDGE;
	range			= 70;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 9;
	visual			= "ItMw_RS_SkinnersBlade.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Common one-hander: Falchion / Drooping copper / Dark wool / Fishtail
instance ItMw_RS_DiggersFalchion (C_Item)
{
	name			= "Digger's Falchion";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 92;
	damageTotal		= 28;
	damagetype		= DAM_EDGE;
	range			= 100;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 12;
	visual			= "ItMw_RS_DiggersFalchion.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Common long sword: Broad pale blade / Riveted steel cross / Ochre hide / Silver disc
instance ItMw_RS_MarshLongsword (C_Item)
{
	name			= "Marsh Longsword";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 740;
	damageTotal		= 43;
	damagetype		= DAM_EDGE;
	range			= 120;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 18;
	visual			= "ItMw_RS_MarshLongsword.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Fine short sword: Hollow leaf / Copper S-curve / Bronze filigree / Bronze disc
instance ItMw_RS_Leafblade (C_Item)
{
	name			= "Leafblade";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 240;
	damageTotal		= 24;
	damagetype		= DAM_EDGE;
	range			= 70;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 11;
	visual			= "ItMw_RS_Leafblade.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Fine one-hander: Sabre / Beast bar / Golden braid / Gilded knob
instance ItMw_RS_BaronsSabre (C_Item)
{
	name			= "Baron's Sabre";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 585;
	damageTotal		= 38;
	damagetype		= DAM_EDGE;
	range			= 100;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 16;
	visual			= "ItMw_RS_BaronsSabre.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Fine long sword: Waisted knotwork / Eagle wings / Diamond bands / Winged cap
instance ItMw_RS_EaglesOath (C_Item)
{
	name			= "Eagle's Oath";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 1100;
	damageTotal		= 52;
	damagetype		= DAM_EDGE;
	range			= 120;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 24;
	visual			= "ItMw_RS_EaglesOath.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Fine two-hander: Rune flame / Long parrying cross / Blue-wrapped wood / Silver disc
instance ItMw_RS_RuneFlame (C_Item)
{
	name			= "Rune Flame";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_2HD_SWD;
	material		= MAT_METAL;
	value			= 2200;
	damageTotal		= 74;
	damagetype		= DAM_EDGE;
	range			= 150;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 48;
	visual			= "ItMw_RS_RuneFlame.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_TwoHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Master long sword: Thorned gothic / Dark crescent / Red lattice / Skull-breaker spike
instance ItMw_RS_Blackthorn (C_Item)
{
	name			= "Blackthorn";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 1760;
	damageTotal		= 66;
	damagetype		= DAM_EDGE;
	range			= 130;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 35;
	visual			= "ItMw_RS_Blackthorn.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Fine two-hander: Hollow leaf / Heavy iron cross / Red lattice / Silver disc
instance ItMw_RS_RedLeaf (C_Item)
{
	name			= "Red Leaf";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_2HD_SWD;
	material		= MAT_METAL;
	value			= 2420;
	damageTotal		= 78;
	damagetype		= DAM_EDGE;
	range			= 150;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 53;
	visual			= "ItMw_RS_RedLeaf.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_TwoHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Scrap one-hander: Notched old blade / Broken cross / Wool over cord / Iron ball
instance ItMw_RS_NotchedVeteran (C_Item)
{
	name			= "Notched Veteran";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 80;
	damageTotal		= 18;
	damagetype		= DAM_EDGE;
	range			= 100;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 17;
	visual			= "ItMw_RS_NotchedVeteran.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Scrap two-hander: Notched old blade / Rusted cross / Dark wool / Iron nut
instance ItMw_RS_GraveFind (C_Item)
{
	name			= "Grave Find";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_2HD_SWD;
	material		= MAT_METAL;
	value			= 220;
	damageTotal		= 50;
	damagetype		= DAM_EDGE;
	range			= 150;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 30;
	visual			= "ItMw_RS_GraveFind.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_TwoHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Common two-hander: Plain greatblade / Back-curled steel / Brown leather / Long dark knob
instance ItMw_RS_RoadWarden (C_Item)
{
	name			= "Road Warden";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_2HD_SWD;
	material		= MAT_METAL;
	value			= 1840;
	damageTotal		= 68;
	damagetype		= DAM_EDGE;
	range			= 150;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 38;
	visual			= "ItMw_RS_RoadWarden.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_TwoHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Common one-hander: Broad round-tipped blade / Short iron bar / Studded leather / Lobed iron
instance ItMw_RS_Stonecleft (C_Item)
{
	name			= "Stonecleft";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 97;
	damageTotal		= 30;
	damagetype		= DAM_EDGE;
	range			= 100;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 12;
	visual			= "ItMw_RS_Stonecleft.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Common short sword: Forward-bent blade / Dark collar / Wound antler / Antler hook
instance ItMw_RS_PoachersBend (C_Item)
{
	name			= "Poacher's Bend";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 140;
	damageTotal		= 19;
	damagetype		= DAM_EDGE;
	range			= 70;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 10;
	visual			= "ItMw_RS_PoachersBend.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Common long sword: Broad round-tipped blade / Iron V / Ribbed cord / Steel almond
instance ItMw_RS_LakesideLongsword (C_Item)
{
	name			= "Lakeside Longsword";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 660;
	damageTotal		= 41;
	damagetype		= DAM_EDGE;
	range			= 120;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 18;
	visual			= "ItMw_RS_LakesideLongsword.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Fine one-hander: Knotwork sabre / Knuckle bow / Silver-green wire / Beaked steel
instance ItMw_RS_TollmansSabre (C_Item)
{
	name			= "Tollman's Sabre";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 640;
	damageTotal		= 40;
	damagetype		= DAM_EDGE;
	range			= 100;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 17;
	visual			= "ItMw_RS_TollmansSabre.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Fine short sword: Ornamented short blade / Copper plate / Dark wool / Copper drum
instance ItMw_RS_NightWatch (C_Item)
{
	name			= "Night Watch";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 290;
	damageTotal		= 26;
	damagetype		= DAM_EDGE;
	range			= 70;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 11;
	visual			= "ItMw_RS_NightWatch.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Fine two-hander: Great war knife / Carved copper cross / Red lattice / Steel almond
instance ItMw_RS_HarvestDue (C_Item)
{
	name			= "Harvest Due";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_2HD_SWD;
	material		= MAT_METAL;
	value			= 2680;
	damageTotal		= 82;
	damagetype		= DAM_EDGE;
	range			= 150;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 59;
	visual			= "ItMw_RS_HarvestDue.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_TwoHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Master one-hander: Blood-dark blade / Iron V / Studded leather / Black wheel
instance ItMw_RS_OldBlood (C_Item)
{
	name			= "Old Blood";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 1660;
	damageTotal		= 64;
	damagetype		= DAM_EDGE;
	range			= 100;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 32;
	visual			= "ItMw_RS_OldBlood.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Master two-hander: Gothic greatblade / Dark crescent / Dark wool / Skull-breaker spike
instance ItMw_RS_BlackBriar (C_Item)
{
	name			= "Black Briar";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_2HD_SWD;
	material		= MAT_METAL;
	value			= 3660;
	damageTotal		= 94;
	damagetype		= DAM_EDGE;
	range			= 160;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 72;
	visual			= "ItMw_RS_BlackBriar.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_TwoHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Master short sword: Rune short blade / Carved copper cross / Silver-green wire / Bone claw
instance ItMw_RS_Whisper (C_Item)
{
	name			= "Whisper";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 530;
	damageTotal		= 36;
	damagetype		= DAM_EDGE;
	range			= 70;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 15;
	visual			= "ItMw_RS_Whisper.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Master one-hander: Scale-backed sabre / Striking viper / Red temple leather / Rattle
instance ItMw_RS_VipersBite (C_Item)
{
	name			= "Viper's Bite";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 1300;
	damageTotal		= 57;
	damagetype		= DAM_EDGE;
	range			= 100;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 27;
	visual			= "ItMw_RS_VipersBite.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Master one-hander: Winding blade / Stone viper / Dark temple leather II / Stone tail
instance ItMw_RS_StoneSerpent (C_Item)
{
	name			= "Stone Serpent";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 1400;
	damageTotal		= 59;
	damagetype		= DAM_EDGE;
	range			= 90;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 29;
	visual			= "ItMw_RS_StoneSerpent.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Master one-hander: Obsidian teeth / Temple sleeve / Dark temple leather / Temple stone
instance ItMw_RS_ObsidianTooth (C_Item)
{
	name			= "Obsidian Tooth";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 1610;
	damageTotal		= 63;
	damagetype		= DAM_EDGE;
	range			= 90;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 32;
	visual			= "ItMw_RS_ObsidianTooth.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Master long sword: Grave blade / Skeleton hand / Spine / Grave iron cap
instance ItMw_RS_DeadMansHand (C_Item)
{
	name			= "Dead Man's Hand";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 1500;
	damageTotal		= 61;
	damagetype		= DAM_EDGE;
	range			= 120;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 30;
	visual			= "ItMw_RS_DeadMansHand.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Fine one-hander: Marsh sabre / Marsh tendrils / Marsh cord / Marsh bud
instance ItMw_RS_MarshTendril (C_Item)
{
	name			= "Marsh Tendril";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 860;
	damageTotal		= 46;
	damagetype		= DAM_EDGE;
	range			= 110;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 20;
	visual			= "ItMw_RS_MarshTendril.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Fine one-hander: Miner's blade / Crawler jaws / Miner's cord / Crawler tail
instance ItMw_RS_CrawlersBite (C_Item)
{
	name			= "Crawler's Bite";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 800;
	damageTotal		= 44;
	damagetype		= DAM_EDGE;
	range			= 100;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 18;
	visual			= "ItMw_RS_CrawlersBite.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Common one-hander: Slag blade / Bent-back iron bar / Brown strap / Worn iron nut
instance ItMw_RS_ColdSlag (C_Item)
{
	name			= "Cold Slag";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 610;
	damageTotal		= 39;
	damagetype		= DAM_EDGE;
	range			= 90;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 17;
	visual			= "ItMw_RS_ColdSlag.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Fine one-hander: Straight horn / Horn socket / Worn cord / Rusty iron nut
instance ItMw_RS_ShadowHorn (C_Item)
{
	name			= "Shadow Horn";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 680;
	damageTotal		= 42;
	damagetype		= DAM_EDGE;
	range			= 90;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 18;
	visual			= "ItMw_RS_ShadowHorn.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Fine long sword: Steel-fanged blade / Drooping steel bar / Banded dark leather / Steel cone
instance ItMw_RS_WolfFang (C_Item)
{
	name			= "Wolf Fang";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 1010;
	damageTotal		= 50;
	damagetype		= DAM_EDGE;
	range			= 110;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 22;
	visual			= "ItMw_RS_WolfFang.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Fine short sword: Short claw blade / Lurker claws / Lurker hide / Iron cone
instance ItMw_RS_LurkerClaw (C_Item)
{
	name			= "Lurker Claw";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 340;
	damageTotal		= 28;
	damagetype		= DAM_EDGE;
	range			= 70;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 12;
	visual			= "ItMw_RS_LurkerClaw.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Scrap long sword: Wrecked blade / Rusted-off bar / Sea rope / Salt-eaten nut
instance ItMw_RS_Wreckage (C_Item)
{
	name			= "Wreckage";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 155;
	damageTotal		= 34;
	damagetype		= DAM_EDGE;
	range			= 120;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 26;
	visual			= "ItMw_RS_Wreckage.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Scrap one-hander: Salt-eaten sabre / Rusty knuckle bow / Salt-stained leather / Salt-eaten cap
instance ItMw_RS_SaltSabre (C_Item)
{
	name			= "Salt Sabre";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 115;
	damageTotal		= 24;
	damagetype		= DAM_EDGE;
	range			= 90;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 22;
	visual			= "ItMw_RS_SaltSabre.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Common one-hander: Hewing blade / Leather collar / Broad strap / Plain iron ring
instance ItMw_RS_Hewer (C_Item)
{
	name			= "Hewer";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 111;
	damageTotal		= 33;
	damagetype		= DAM_EDGE;
	range			= 80;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 13;
	visual			= "ItMw_RS_Hewer.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Fine long sword: Open blade / Long steel bar / Blue-grey leather / Steel wheel
instance ItMw_RS_OldVow (C_Item)
{
	name			= "Old Vow";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 1240;
	damageTotal		= 55;
	damagetype		= DAM_EDGE;
	range			= 120;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 26;
	visual			= "ItMw_RS_OldVow.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Fine long sword: Twin-slot blade / Drooping steel bar / Dark red leather / Small steel wheel
instance ItMw_RS_SecondVow (C_Item)
{
	name			= "Second Vow";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 1190;
	damageTotal		= 54;
	damagetype		= DAM_EDGE;
	range			= 110;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 25;
	visual			= "ItMw_RS_SecondVow.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Fine two-hander: Tall open blade / Great steel bar / Banded dark leather / Steel cone
instance ItMw_RS_HeavyVow (C_Item)
{
	name			= "Heavy Vow";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_2HD_SWD;
	material		= MAT_METAL;
	value			= 2920;
	damageTotal		= 86;
	damagetype		= DAM_EDGE;
	range			= 140;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 64;
	visual			= "ItMw_RS_HeavyVow.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_TwoHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Common one-hander: Mended blade / Mender's bar / Dark slanted leather / Iron pear
instance ItMw_RS_MendedBlade (C_Item)
{
	name			= "Mended Blade";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 90;
	damageTotal		= 27;
	damagetype		= DAM_EDGE;
	range			= 90;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 12;
	visual			= "ItMw_RS_MendedBlade.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};
