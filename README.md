# Cute Reskin (Test)

A Dome Keeper 5 mod that makes the game cute. An early test version, so expect rough edges.

**[Get it on the Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3865534727)**

![The six layers of rock](workshop/cover.png)

- A theme for every layer of rock: meadow, strawberry cake, candy shop, under the sea, night sky and chocolate
- Iron is gold, water is diamonds and cobalt is hearts
- Cave plants are colourful flowers
- A princess dress for the engineer, in four colours: pick it with the other outfits
- Walkers are puppies
- The laser throws confetti
- Purple world and menus

Works on its own; no other mods needed. Visual only: it changes no game rules, replaces no game scripts and contains none of the game's art.

![Puppies at the dome](screenshots/above-ground.png)

More pictures are in [screenshots](screenshots).

## Install

Dome Keeper 5 currently loads mods only on its staging version: in Steam, right-click the game > Properties > Betas > `staging`.

Then subscribe on the [Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3865534727), or by hand:

1. Run `python build.py`.
2. Create a `mods` folder beside `domekeeper.exe` and put `dist/Dakine135-CuteTest.zip` in it, still zipped.
3. Start the game, enable the mod in the Modding menu, and restart if asked.

In online co-op every player needs the same mods and versions enabled.
Turn this mod off to play Prestige.

## Known limits

- The dress may have to be picked again each time you start the game.
- Not changed yet: other enemies, other weapons, and upgrade icons that show ore.

## Change it

The code is in `mods-unpacked/Dakine135-CuteTest`:

- `layers.gd`: the rock themes (`THEMES`) and the pictures in the rock (`BITS`)
- `gems.gd`: gold, diamonds and hearts
- `flowers.gd`: cave plants
- `princess.gd`: the dress
- `puppy.gd`, `puppy.png`: the puppies, drawn by `art/draw_puppy.py`
- `confetti.gd`: laser confetti (`COLOURS`)
- `pink.gd`: the purple world and menu colours

## Licence

MIT, see [LICENSE](LICENSE).

See also [Player Labels](https://github.com/Dakine135/DomeKeeper-PlayerLabels) and [Resource Arrows](https://github.com/Dakine135/DomeKeeper-ResourceArrows).
