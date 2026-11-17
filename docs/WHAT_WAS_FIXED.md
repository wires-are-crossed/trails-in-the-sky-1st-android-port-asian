# What was wrong and how it was fixed

A plain-words account. The technical version, with the evidence, is in nx2android's pull request
[#411](https://github.com/shirai91/nx2android/pull/411).

## 1. The 3D scene was black

The menus drew, the world did not. Two causes:

- The game builds its fog out of small 3D textures that one part of the renderer writes and another reads. It asks the
  graphics library where a texture's memory is, to make the second view of it. nx2android did not answer that
  question, so the reading side looked at empty memory.
- The game's renderer keeps part of its picture information as whole numbers. The translated shaders were writing
  decimal numbers into those buffers, which Vulkan does not define; on the Turnip driver the result was zeros.

## 2. Furniture, grass and cliff walls missing or flickering

Before drawing, the game runs a small program on the GPU that decides which copies of each object are visible. Three
things were wrong with its translated version:

- It threw away every object after the "is something in front of it?" test, whatever the test found. Rooms had no
  furniture.
- It asks for more shared working memory than an Adreno GPU has (44 KB against 32 KB). Outdoors, with many objects,
  what did not fit was corrupted, and pieces of the scenery came and went from frame to frame. The Eden emulator
  project had already named this cause for this game.
- When the camera walked into an object's bounding box, a calculation produced a "not a number" value and the object
  vanished for a few frames.

## 3. Tree crowns disappearing for a moment

When an object switches between its near and far versions, the game fades one into the other by skipping pixels in a
dither pattern. On the Switch a skipped pixel still helps its neighbours pick the right texture detail level. In the
translated shaders it did not, the neighbours read the leaves' smallest and almost transparent texture level, and the
whole crown was gone for about a third of a second at every switch.

## 4. Extras

- **Resolution row**: the game draws its 3D scene at 1600x900 even docked. The row lets it draw at 1920x1080 (or
  1280x720 for weaker devices).
- **Detail distance row**: the visibility program above also decides at what distance an object switches to its simpler
  version. The row multiplies those distances.

## 5. Objects blown out by the glow (2026-11-17)

Trees, fences, walls, signs or a whole street turned white with a strong glow, on other objects after every change of
area or of save, and came back to normal after a restart
([issue 1](https://github.com/G0zsilva/trails-in-the-sky-1st-android-port/issues/1)).

The game gives every material a number and keeps a table with each number's settings, the strength of its glow among
them. To find a free number it tries one and, if that one is taken, goes on to the next. nx2android rewrites that piece
of the game's code for Android, and its copy had one branch wrong: "this number is taken" went where "this number is now
yours" goes. Two materials then shared one number, and an object was drawn with the other one's settings, glow included.
The fix is one line in nx2android's rewriter (pull request
[#423](https://github.com/shirai91/nx2android/pull/423)); it is not specific to this game.

## 6. The 3D scene almost black on the stock Qualcomm driver (2026-11-16)

With the device's own driver instead of Turnip the world was almost black and the menus were right. The game's automatic
exposure reads back the brightness it kept from the frame before, as whole numbers out of a texture that holds decimal
ones. Turnip handed over the bits as they are; Qualcomm's driver did not, and the exposure stayed far too low. The
game's profile now asks nx2android for a view of that texture in the right kind. Only one street was run on that driver.

## What is still open

- The fix for the visibility program is tied to the exact output of nx2android's shader translator. If the translator
  changes, the fix refuses to apply and says so in the build log.
- One of the game's 6,602 shaders does not translate. Nothing in the tested areas asked for it.
- Two shaders exist only while the game runs, which is why the install has a second pass.
