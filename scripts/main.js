const MODULE_ID = "gmj-tree-dice";
const SYSTEM = { id: MODULE_ID, name: "GM Jeremy's Christmas Tree Dice" };
const FACES = `modules/${MODULE_ID}/faces`;

/*
 * Christmas tree dice. Each face is its own image (tools/build_faces.py): a
 * close-up of a decorated tree with evergreen needles, a gold tinsel garland,
 * glowing multicolor bulbs and glass baubles, a thin gold bezel, and a centred
 * cream number on a soft shadow. The highest face of each die shows a whole
 * decorated tree in a snowy night-sky window. Deep pine edges. The Dice So
 * Nice! glitter texture is layered under the faces for a glint with realistic
 * lighting on. The d4 uses cream text numbers over a matching garland texture.
 */
const DICE = {
  d6:   { labels: ["1", "2", "3", "4", "5", "6"], color: "tree" },
  d8:   { labels: ["1", "2", "3", "4", "5", "6", "7", "8"], color: "tree" },
  d10:  { labels: ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"], color: "tree" },
  d12:  { labels: ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"], color: "tree" },
  d20:  { labels: Array.from({ length: 20 }, (_, i) => String(i + 1)), color: "tree" },
  d100: { labels: ["10", "20", "30", "40", "50", "60", "70", "80", "90", "00"], color: "tree" }
};
const COLORS = { tree: "#0e341e" };

Hooks.once("diceSoNiceReady", async (dice3d) => {
  dice3d.addSystem(SYSTEM, "default");

  const base = {
    category: "GM Jeremy's Christmas Tree Dice",
    foreground: "#fff6e0",
    outline: "#081a0e",
    edge: "#1a4a2c",
    material: "plastic",
    visibility: "hidden"
  };
  for (const [key, hex] of Object.entries(COLORS)) {
    dice3d.addColorset({ ...base, name: `${MODULE_ID}-${key}`, description: "Christmas Tree Faces",
      background: hex, texture: "glitter" }, "default");
  }

  await dice3d.addTexture(`${MODULE_ID}-d4`, {
    name: "Christmas Tree d4 Pattern",
    composite: "source-over",
    source: `modules/${MODULE_ID}/textures/d4-pattern.png`,
    bump: "",
    material: "plastic"
  });
  dice3d.addColorset({ ...base, name: `${MODULE_ID}-d4`, description: "Christmas Tree d4",
    background: COLORS.tree, texture: `${MODULE_ID}-d4` }, "default");

  await dice3d.addDicePreset({ type: "d4", labels: ["1", "2", "3", "4"], system: SYSTEM.id, colorset: `${MODULE_ID}-d4` });
  for (const [type, { labels, color }] of Object.entries(DICE)) {
    await dice3d.addDicePreset({
      type,
      labels: labels.map(l => `${FACES}/${type}/${l}.png`),
      system: SYSTEM.id,
      colorset: `${MODULE_ID}-${color}`
    });
  }
});
