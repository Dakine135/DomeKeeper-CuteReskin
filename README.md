# Cute Reskin

A Dome Keeper 5 mod that makes the game cute. Still new, so expect a rough edge here and there.

**[Get it on the Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3865534727)**

![The six layers of rock](workshop/cover.png)

- A theme for every layer of rock: meadow, strawberry cake, candy shop, under the sea, night sky and chocolate
- Iron is gold, water is diamonds and cobalt is hearts
- Cave plants are colourful flowers
- 13 outfits in four colours each, next to the keepers' other outfits:
  - Engineer: princess
  - Assessor: fairy, bunny, princess, cupcake
  - Infiltrator: magical girl, kitty, princess, strawberry
  - Beastmaster: forest princess, bear, princess, ice cream
- Every enemy is a cute animal: puppies, foxes, bears, bumblebees, unicorns, a crowned elephant and more
- Silly enemies, a switch that is off at first: ninja turtles, sparky mice, grinning aliens and plumbers instead
- The laser throws confetti
- Purple world and menus
- **Options > Cute** switches the rock themes, purple colours, flowers, treasures, enemies, silly enemies and confetti on or off, also in the middle of a run

Works on its own; no other mods needed. Visual only: it changes no game rules, replaces no game scripts and contains none of the game's art. All enemies are drawn for this mod; the silly ones are fan-made parodies, not connected with the owners of the characters they poke fun at.

![The cute enemies](screenshots/enemies-cute.png)

![The silly enemies](screenshots/enemies-silly.png)

![The new outfits](screenshots/outfits.png)

![The settings](screenshots/settings.png)

More pictures are in [screenshots](screenshots).

## Install

Dome Keeper 5 currently loads mods only on its staging version: in Steam, right-click the game > Properties > Betas > `staging`.

Then subscribe on the [Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3865534727), or by hand:

1. Run `python build.py`.
2. Create a `mods` folder beside `domekeeper.exe` and put `dist/Dakine135-CuteTest.zip` in it, still zipped.
3. Start the game, enable the mod in the Modding menu, and restart if asked.

In online co-op every player needs the same mods and versions enabled, but each chooses their own settings.
Turn this mod off to play Prestige.

## Known limits

- An outfit may have to be picked again each time you start the game.
- Not changed yet: other weapons and upgrade icons that show ore.

## Change it

The code is in `mods-unpacked/Dakine135-CuteTest`:

- `layers.gd`: the rock themes (`THEMES`) and the pictures in the rock (`BITS`)
- `gems.gd`: gold, diamonds and hearts
- `flowers.gd`: cave plants
- `princess.gd`: the engineer's dress
- `outfits.gd`: the other keepers' outfits, put together from shared heads, hats and bodies
- `settings.gd`: the switches and their page in the options
- `monsters.gd`, `monsters/`: the enemies. The pictures are drawn by `art/monsters.py`, with the animals in `art/cute.py`, the silly ones in `art/silly.py` and the puppy from `art/draw_puppy.py`
- `confetti.gd`: laser confetti (`COLOURS`)
- `pink.gd`: the purple world and menu colours

## Licence

MIT, see [LICENSE](LICENSE).

See also [Player Labels](https://github.com/Dakine135/DomeKeeper-PlayerLabels) and [Resource Arrows](https://github.com/Dakine135/DomeKeeper-ResourceArrows).
