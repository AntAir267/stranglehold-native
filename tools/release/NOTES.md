# Stranglehold Recompiled 0.1.0-alpha

The first download: John Woo Presents Stranglehold (Midway, 2007) as a native Linux game, with Vulkan graphics and the
Xbox 360 version's controls. You need your own copy of the game from GOG; nothing of the game is in this download.

**How far it has been tried.** One person has played the menus and part of the first level with a controller. Everything
else below comes from scripted runs of the menus and the first few minutes of that level. This download itself has only
been run on NVIDIA cards; on AMD, the same source passed its tests as a normal build. Nobody has played past the first
level, so expect bugs, and please report them.

## What you need
- **GOG's version, 1.1 v2.** Show setup either GOG's installer (setup_stranglehold….exe, with its .bin files in the same
  folder) or the folder the game is installed in. The Steam and disc versions are different and are refused.
- A 64-bit PC with Linux from 2024 or later (glibc 2.38 or newer).
- A graphics card and driver with Vulkan 1.3.
- At least 8 GB of memory; 16 GB is more comfortable. Setup's largest step uses about 6 GB by itself, so close other
  programs first on an 8 GB PC.
- About 17 GB of free disk space. Setup uses up to 16 GB, and about 14 GB stay: nearly all of it is the game's own
  files.

No internet connection is needed. There is no Windows download.

## Setting it up
Make the AppImage executable and run it. The first time, it asks for your copy, copies the game's files and checks them,
and builds the game on your computer, once. That takes about 8 minutes on a fast desktop PC and much longer on a slow
one. Your copy is only read, never changed.

Enter passes the title screen. In the menus, click with the mouse or press **Space** to choose, as in the original PC
game: Enter does nothing on New Game. With a controller it's Start, then A.

Everything is kept in ~/.local/share/stranglehold-native: the game, your saves and your settings. If setup or the game
fails, please send setup.log or last-run.log from that folder with your report.

## What works
- Menus, movies, music and sound, and the start of the first level.
- Keyboard and mouse, and controllers with the Xbox 360 version's four layouts, button pictures and rumble.
- Every resolution your screen offers. Screens wider than 16:9 show more at the sides, but the menus and the health and
  ammunition displays are stretched to the width.
- In Settings > Video Options: anisotropic filtering, and a field of view setting (Default is the original's view).

## Not tried yet
- Setting it up from GOG's installer. Setup has only been run from an installed folder. The program that unpacks the
  installer reads its list of files, and everything setup needs is in it.
- Anything past the first level: later levels, vehicles, boss fights, and saving and loading over a whole game.
- Long play with keyboard and mouse. A script has used them for the menus and the first minutes of the level.
- The zooming abilities with a wider field of view.
- A real screen wider than 16:9 (only a window of that shape).
- The mouse in true full screen (only in a window).
- Graphics cards from Intel.
- Multiplayer. It isn't supported.
