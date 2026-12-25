// New Blades: 25 swords for Gothic II

// Common one-hander: Stepped blade / Riveted steel cross / Brown leather / Bronze disc
instance ItMw_NB_Sellsword (C_Item)
{
	name			= "Sellsword";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 400;
	damageTotal		= 45;
	damagetype		= DAM_EDGE;
	range			= 80;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 35;
	visual			= "ItMw_NB_Sellsword.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Scrap short sword: Snapped stub / Bent iron bar / Red rag / Rusted ring
instance ItMw_NB_SnappedBlade (C_Item)
{
	name			= "Snapped Blade";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 5;
	damageTotal		= 10;
	damagetype		= DAM_EDGE;
	range			= 40;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 5;
	visual			= "ItMw_NB_SnappedBlade.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Scrap long sword: Rusted wave / Rusted cross / Ribbed cord / Iron nut
instance ItMw_NB_RustTongue (C_Item)
{
	name			= "Rust Tongue";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 30;
	damageTotal		= 35;
	damagetype		= DAM_EDGE;
	range			= 90;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 35;
	visual			= "ItMw_NB_RustTongue.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Scrap two-hander: Hammered gate bar / Bent iron bar / Tool handle / Hammered cap
instance ItMw_NB_GateIron (C_Item)
{
	name			= "Gate Iron";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_2HD_SWD;
	material		= MAT_METAL;
	value			= 40;
	damageTotal		= 45;
	damagetype		= DAM_EDGE;
	range			= 100;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 50;
	visual			= "ItMw_NB_GateIron.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_TwoHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Common short sword: Clipped knife / Dark disc / Studded leather / Bronze disc
instance ItMw_NB_SkinnersBlade (C_Item)
{
	name			= "Skinner's Blade";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 300;
	damageTotal		= 30;
	damagetype		= DAM_EDGE;
	range			= 50;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 15;
	visual			= "ItMw_NB_SkinnersBlade.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Common one-hander: Falchion / Drooping copper / Dark wool / Fishtail
instance ItMw_NB_DiggersFalchion (C_Item)
{
	name			= "Digger's Falchion";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 350;
	damageTotal		= 45;
	damagetype		= DAM_EDGE;
	range			= 70;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 40;
	visual			= "ItMw_NB_DiggersFalchion.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Common long sword: Broad pale blade / Riveted steel cross / Ochre hide / Silver disc
instance ItMw_NB_MarshLongsword (C_Item)
{
	name			= "Marsh Longsword";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 600;
	damageTotal		= 65;
	damagetype		= DAM_EDGE;
	range			= 90;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 65;
	visual			= "ItMw_NB_MarshLongsword.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Fine short sword: Hollow leaf / Copper S-curve / Bronze filigree / Bronze disc
instance ItMw_NB_Leafblade (C_Item)
{
	name			= "Leafblade";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 800;
	damageTotal		= 55;
	damagetype		= DAM_EDGE;
	range			= 50;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 28;
	visual			= "ItMw_NB_Leafblade.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Fine one-hander: Sabre / Beast bar / Golden braid / Gilded knob
instance ItMw_NB_BaronsSabre (C_Item)
{
	name			= "Baron's Sabre";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 900;
	damageTotal		= 75;
	damagetype		= DAM_EDGE;
	range			= 75;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 65;
	visual			= "ItMw_NB_BaronsSabre.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Fine long sword: Waisted knotwork / Eagle wings / Diamond bands / Winged cap
instance ItMw_NB_EaglesOath (C_Item)
{
	name			= "Eagle's Oath";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 1200;
	damageTotal		= 95;
	damagetype		= DAM_EDGE;
	range			= 95;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 85;
	visual			= "ItMw_NB_EaglesOath.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Fine two-hander: Rune flame / Long parrying cross / Blue-wrapped wood / Silver disc
instance ItMw_NB_RuneFlame (C_Item)
{
	name			= "Rune Flame";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_2HD_SWD;
	material		= MAT_METAL;
	value			= 1400;
	damageTotal		= 110;
	damagetype		= DAM_EDGE;
	range			= 120;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 105;
	visual			= "ItMw_NB_RuneFlame.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_TwoHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Master long sword: Thorned gothic / Dark crescent / Red lattice / Skull-breaker spike
instance ItMw_NB_Blackthorn (C_Item)
{
	name			= "Blackthorn";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 2200;
	damageTotal		= 130;
	damagetype		= DAM_EDGE;
	range			= 100;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 115;
	visual			= "ItMw_NB_Blackthorn.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Fine two-hander: Hollow leaf / Heavy iron cross / Red lattice / Silver disc
instance ItMw_NB_RedLeaf (C_Item)
{
	name			= "Red Leaf";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_2HD_SWD;
	material		= MAT_METAL;
	value			= 1450;
	damageTotal		= 115;
	damagetype		= DAM_EDGE;
	range			= 115;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 110;
	visual			= "ItMw_NB_RedLeaf.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_TwoHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Scrap one-hander: Notched old blade / Broken cross / Wool over cord / Iron ball
instance ItMw_NB_NotchedVeteran (C_Item)
{
	name			= "Notched Veteran";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 20;
	damageTotal		= 28;
	damagetype		= DAM_EDGE;
	range			= 70;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 25;
	visual			= "ItMw_NB_NotchedVeteran.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Scrap two-hander: Notched old blade / Rusted cross / Dark wool / Iron nut
instance ItMw_NB_GraveFind (C_Item)
{
	name			= "Grave Find";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_2HD_SWD;
	material		= MAT_METAL;
	value			= 50;
	damageTotal		= 50;
	damagetype		= DAM_EDGE;
	range			= 110;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 55;
	visual			= "ItMw_NB_GraveFind.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_TwoHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Common two-hander: Plain greatblade / Back-curled steel / Studs over leather / Long dark knob
instance ItMw_NB_RoadWarden (C_Item)
{
	name			= "Road Warden";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_2HD_SWD;
	material		= MAT_METAL;
	value			= 800;
	damageTotal		= 80;
	damagetype		= DAM_EDGE;
	range			= 115;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 80;
	visual			= "ItMw_NB_RoadWarden.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_TwoHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Common one-hander: Broad round-tipped blade / Short iron bar / Studded leather / Lobed iron
instance ItMw_NB_Stonecleft (C_Item)
{
	name			= "Stonecleft";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 400;
	damageTotal		= 50;
	damagetype		= DAM_EDGE;
	range			= 70;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 45;
	visual			= "ItMw_NB_Stonecleft.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Common short sword: Forward-bent blade / Dark collar / Hide over wool / Beaked steel
instance ItMw_NB_PoachersBend (C_Item)
{
	name			= "Poacher's Bend";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 320;
	damageTotal		= 35;
	damagetype		= DAM_EDGE;
	range			= 50;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 20;
	visual			= "ItMw_NB_PoachersBend.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Common long sword: Broad round-tipped blade / Iron V / Wool over cord / Steel almond
instance ItMw_NB_LakesideLongsword (C_Item)
{
	name			= "Lakeside Longsword";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 550;
	damageTotal		= 60;
	damagetype		= DAM_EDGE;
	range			= 90;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 60;
	visual			= "ItMw_NB_LakesideLongsword.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Fine one-hander: Knotwork sabre / Knuckle bow / Red lattice over wire / Beaked steel
instance ItMw_NB_TollmansSabre (C_Item)
{
	name			= "Tollman's Sabre";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 950;
	damageTotal		= 80;
	damagetype		= DAM_EDGE;
	range			= 75;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 70;
	visual			= "ItMw_NB_TollmansSabre.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Fine short sword: Ornamented short blade / Copper plate / Diamonds over studs / Copper drum
instance ItMw_NB_NightWatch (C_Item)
{
	name			= "Night Watch";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 850;
	damageTotal		= 60;
	damagetype		= DAM_EDGE;
	range			= 50;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 32;
	visual			= "ItMw_NB_NightWatch.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Fine two-hander: Great war knife / Carved copper cross / Red lattice over wire / Steel almond
instance ItMw_NB_HarvestDue (C_Item)
{
	name			= "Harvest Due";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_2HD_SWD;
	material		= MAT_METAL;
	value			= 1500;
	damageTotal		= 120;
	damagetype		= DAM_EDGE;
	range			= 115;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 115;
	visual			= "ItMw_NB_HarvestDue.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_TwoHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Master one-hander: Blood-dark blade / Iron V / Studded leather / Black wheel
instance ItMw_NB_OldBlood (C_Item)
{
	name			= "Old Blood";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 2000;
	damageTotal		= 115;
	damagetype		= DAM_EDGE;
	range			= 80;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 95;
	visual			= "ItMw_NB_OldBlood.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Master two-hander: Gothic greatblade / Dark crescent / Diamonds over studs / Skull-breaker spike
instance ItMw_NB_BlackBriar (C_Item)
{
	name			= "Black Briar";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_2HD_SWD;
	material		= MAT_METAL;
	value			= 2600;
	damageTotal		= 150;
	damagetype		= DAM_EDGE;
	range			= 130;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 135;
	visual			= "ItMw_NB_BlackBriar.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_TwoHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};

// Master short sword: Rune short blade / Carved copper cross / Silver-green wire / Bone claw
instance ItMw_NB_Whisper (C_Item)
{
	name			= "Whisper";
	mainflag		= ITEM_KAT_NF;
	flags			= ITEM_SWD;
	material		= MAT_METAL;
	value			= 1700;
	damageTotal		= 85;
	damagetype		= DAM_EDGE;
	range			= 50;
	cond_atr[2]		= ATR_STRENGTH;
	cond_value[2]		= 50;
	visual			= "ItMw_NB_Whisper.3DS";
	description		= name;
	TEXT[2]			= NAME_Damage;		COUNT[2] = damageTotal;
	TEXT[3]			= NAME_Str_needed;	COUNT[3] = cond_value[2];
	TEXT[4]			= NAME_OneHanded;
	TEXT[5]			= NAME_Value;		COUNT[5] = value;
};
