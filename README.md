# Chevrolet Caprice for Forza Horizon 6

Turns the 2014 HSV GEN-F GTS into a Chevrolet Caprice in the Steam version of Forza Horizon 6.

![Front of the car](previews/v27/front_day.png)

The pictures here are Blender renders, not game screenshots.

## What you get

- Caprice body with an SS-style front bumper, separate black fog lamp covers, a chrome grille and an oval bonnet emblem
- Five-spoke Camaro rims
- White LED strip in the headlights, no yellow
- Working tail lights and reverse lights
- No rear wing, gold Chevrolet badge on the boot

It is a visual mod. The car still drives, sounds and shows up in menus as the HSV. Other players see a normal HSV.

## Install

You need the Steam version of the game and [Python](https://www.python.org/downloads/) 3.8 or newer.

1. Download this repository (green **Code** button, **Download ZIP**) and unpack it.
2. Close Forza.
3. Open a terminal in the unpacked folder and run this with your own game folder:

```
python install.py "D:\SteamLibrary\steamapps\common\ForzaHorizon6"
```

4. Start the game and pick the 2014 HSV GEN-F GTS.

To take it out again:

```
python install.py "D:\SteamLibrary\steamapps\common\ForzaHorizon6" --remove
```

The original game files are only read, never changed. The mod goes into the game's separate `mediapc` folder. If you already have a mod file there for the same car, it is kept and put back when you remove this one.

If the installer says your car file is a different game version, the game was updated and the mod has to be rebuilt for it. Nothing is installed in that case.

### Reverse gear on the left stick click (experimental)

Add `--reverse-button` to the install command. It adds a "reverse gear" button to the default controller layout. Whether the game accepts it at speed has not been confirmed.

## Before you use it

Modified game files are at your own risk. They may break the game's rules and could get an account banned, above all online.

## What is in here

| Folder | Content |
| --- | --- |
| `install.py` | Installer and remover |
| `mod/` | The differences between the original car file and the finished one, plus the controller change |
| `tools/` | Script that makes the difference file |
| `parts/` | The car parts as NumPy files, split by game part, material and detail level |
| `scripts/` | Working scripts for Blender and Python used along the way |
| `previews/` | Renders of the versions |

The scripts are the real working files, not a one-click build. They expect a work folder at `C:/caprice-work` and an unpacked copy of your own game car.

No complete game files are included. The installer builds the car from the copy in your own game.

## Credits

The car body is by **L95XP** and the rims are by **SKIDZ**. See [CREDITS.md](CREDITS.md).

This is a fan project. It is not connected to General Motors, Chevrolet, Holden, HSV, Microsoft, Xbox or Playground Games. Their names, badges and designs belong to them.
