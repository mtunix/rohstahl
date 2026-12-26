// Makes a small mod for players: an archive for the Data folder that brings the swords into the game.
//
// It needs Ninja by szapp, which adds scripts to the game while it starts. A weapon trader sells the swords.

import { writeConvertedModel } from "./converted_model.js";
import { averageColour, writeConvertedTexture } from "./converted_texture.js";
import { writeGameArchive } from "./game_archive.js";
import { toItemName, toWindowsText } from "./item_script.js";
import { writeSwordScript } from "./package.js";
import { writePlayerReadme } from "./readme.js";
import { buildSword } from "./sword.js";

/** Ninja finds the scripts by the name of the archive. It may only have letters and digits. */
export const MOD_NAME = "Rohstahl";

const TRADERS = { 1: "STT_311_Fisk", 2: "VLK_407_Hakon" };

/**
 * Returns paths and contents (Uint8Array) of the download: an archive for each game and a README.
 *
 * `pictureOf` gives the pixels of a sheet: { width, height, data }. `address` is where the builder is on the web,
 * if it is there. `rest` is called between the textures; packing many of them takes a while.
 */
export async function collectPlayerFiles(swords, options) {
  const { data, pictureOf, address = null, language = "en", date = new Date(), rest = () => {} } = options;
  const models = swords.map((sword) => ({ itemName: toItemName(sword.name), triangles: buildSword(sword.design, data) }));
  const sheets = new Set(models.flatMap(({ triangles }) => triangles.map((triangle) => triangle.sheet)));
  const sheetFacts = {};
  const textures = {};
  for (const sheet of sheets) {
    const picture = pictureOf(sheet);
    sheetFacts[sheet] = { width: picture.width, height: picture.height, colour: averageColour(picture) };
    if (data.sheetsInTheGames.includes(sheet)) continue;
    textures[`_work/Data/Textures/_compiled/${sheet}-C.TEX`] = writeConvertedTexture(picture);
    await rest();
  }

  const download = {};
  for (const game of [1, 2]) {
    const files = {
      [`Ninja/${MOD_NAME}/Content_G${game}.src`]: toWindowsText("Swords.d\r\nTrader.d\r\n"),
      [`Ninja/${MOD_NAME}/Swords.d`]: toWindowsText(swords.map((sword) => writeSwordScript(sword, game)).join("\r\n")),
      [`Ninja/${MOD_NAME}/Trader.d`]: toWindowsText(writeTraderScript(models.map((model) => model.itemName), game)),
    };
    for (const { itemName, triangles } of models) {
      files[`_work/Data/Meshes/_compiled/${itemName}.MRM`] = writeConvertedModel(triangles, sheetFacts, game);
    }
    const archive = writeGameArchive({ ...files, ...textures }, "Rohstahl: swords from the sword builder", date);
    download[`Gothic ${game}/Data/${MOD_NAME}.vdf`] = archive;
  }
  download["README.txt"] = writePlayerReadme(swords, { modName: MOD_NAME, address, language });
  return download;
}

/**
 * The trader gets every sword once. The game asks for the condition whenever somebody talks to him, in new and
 * in old savegames. It is never true, so nothing shows in the conversation.
 */
function writeTraderScript(itemNames, game) {
  const lines = [
    "// Gives the swords to a weapon trader, each of them once.",
    "",
    ...itemNames.map((itemName) => `var int ${MOD_NAME}_Has_${itemName};`),
    "",
    `func int ${MOD_NAME}_Trader_Condition()`,
    "{",
    ...itemNames.flatMap((itemName) => [
      `	if (${MOD_NAME}_Has_${itemName} == 0)`,
      "	{",
      `		CreateInvItem(self, ${itemName});`,
      `		${MOD_NAME}_Has_${itemName} = 1;`,
      "	};",
    ]),
    "	return 0;",
    "};",
    "",
    `func void ${MOD_NAME}_Trader_Info()`,
    "{",
    "};",
    "",
    `instance ${MOD_NAME}_Trader (C_INFO)`,
    "{",
    `	npc			= ${TRADERS[game]};`,
    "	nr			= 990;",
    `	condition	= ${MOD_NAME}_Trader_Condition;`,
    `	information	= ${MOD_NAME}_Trader_Info;`,
    "	permanent	= 1;",
    '	description	= "Rohstahl";',
    "};",
    "",
  ];
  return lines.join("\r\n");
}
