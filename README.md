# GM Jeremy's Christmas Tree Dice

Christmas tree dice for [Dice So Nice!](https://foundryvtt.com/packages/dice-so-nice) in Foundry VTT.

- Every face is a close-up of a decorated tree: dense evergreen needles, a gold tinsel garland, a string of glowing old-fashioned multicolor bulbs and glass baubles.
- Cream numbers sit centered on a soft shadow so they stay readable over the branches.
- The highest face of each die (6, 8, 10, 12, 20 and 00) shows a whole decorated tree with a star on top and presents underneath, in a snowy night-sky window. It is still the highest result. The d4 keeps the garland and lights, because Dice So Nice! draws its numbers itself.
- Deep pine edges and thin gold bezels. Dice So Nice!'s glitter texture sits under the faces, so with realistic lighting turned on the dice catch a glint.

## Using them

Open the Dice So Nice! settings and choose **GM Jeremy's Christmas Tree Dice** under Dice Presets (Faces). To use them for only some dice, tick "Enable Extra Dice Customization", click a die, and set its preset there.

## Requirements

- Foundry VTT v12 or later (verified on v14)
- Dice So Nice!

## Editing

Faces are drawn by `tools/build_faces.py` (Python with numpy and Pillow): run `python3 tools/build_faces.py .` from the module folder. `tools/render_dice.py` and `tools/render_d4.py` make quick previews.
