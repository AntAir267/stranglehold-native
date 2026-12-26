# Stranglehold native

An unofficial native **Linux** version of **John Woo Presents Stranglehold** (Midway, 2007),
made by static recompilation. The game's own program (Retail-Stranglehold.exe from the GOG
release) and the DLLs it ships with are translated into C on your computer, then built against
a new stand-in for the parts of Windows it uses, on SDL3. Its Direct3D 9 drawing goes to Vulkan
through DXVK.

> **Generally untested.** So far only the menus and the first level have been played, with a
> controller, on one computer (a laptop with AMD graphics). Nothing past that has been
> played. Expect crashes and missing pieces, and please report what you find in Issues.

**Download:** an alpha for Linux is on the
[Releases page](https://github.com/AntAir267/stranglehold-native/releases), one AppImage that sets
the game up from your own GOG copy. Its notes say what it needs and what hasn't been tried.
You can also build it yourself, as below.

**Bring your own game.** This repository holds only the translator, the runtime and tools,
never any of the game's code or data. You need the **GOG release** of Stranglehold (version
1.1 v2); the build checks each file it translates against the GOG files' SHA-256 before
anything is built. The C made from the game stays on your computer (`gen/`, ignored by git).

## What works

- Menus, movies, music and sound, keyboard and mouse. As in the original PC game, Enter passes
  the title screen, and Space or a click chooses in the menus.
- Controllers with the Xbox 360 version's controls: its four controller layouts, its
  Control Config screen (picked automatically while a controller is in use), Xbox button
  pictures in the menus and button prompts, rumble, and Auto Aim starting at level 2 as on the
  360 (Pause > Options > Aim Assist changes it). With keyboard and mouse the PC menus come back.
- Every resolution your screen offers (the PC version only listed 15); a picture of a different
  shape from the screen gets bars instead of being stretched.
- A field of view setting (Settings > Video Options > Field of View): Default is the original
  2007 view, and +5 to +40 degrees show more. Zooms keep their proportion, and cut-scenes with a fixed
  picture shape stay as they were framed. About +15 should match the GOG
  release's normal view (worked out from its patch, not compared side by side).
- Screens wider than 16:9 show more at the sides instead of losing the top and bottom, and use the
  16:9 layout for the menus and on-screen displays, which are still stretched to the screen's width.

What hasn't been checked: anything past the first level, saving and loading over a whole game,
other graphics cards, multiplayer.

## Building

You need 64-bit Linux, about 6 GB of free memory for the translation step and some more for
compiling, and:

- gcc, make, Python 3 with [Capstone](https://www.capstone-engine.org/) 5.0 (a `.venv` in this
  folder is used if present: `python3 -m venv .venv && .venv/bin/pip install capstone==5.0.9`),
  and liblzo2 (the game's packages are LZO-compressed).
- [AntiStatic](https://github.com/AntAir267/AntiStatic-Recomp-Toolkit), the shared recompilation
  toolkit this port is built on, as a submodule: clone with `--recursive`, or run
  `git submodule update --init` after cloning.
- SDL3 3.4.18, built as a shared library into `third_party/sdl3/`.
- DXVK 3.1.1's source in `third_party/dxvk/` (`git clone --recursive --branch v3.1.1
  https://github.com/doitsujin/dxvk third_party/dxvk`); `make dxvk` builds it natively with SDL3
  through the toolkit's script into `third_party/dxvk-native/`, with three of the toolkit's patches
  (soft-shadows, live-options, shader-cache).
  See [third_party/README.md](third_party/README.md).
- The game: unpack the GOG installer (for example with innoextract) so that `Binaries/` and
  `StrangleholdGame/` are in `~/.local/share/stranglehold-native/game`, or pass `GAME=<folder>`.

Then `make` translates the program (a few minutes, about 74,000 functions), compiles the result
(the slow part: half an hour or more), and writes the controller data into your user folder
(`~/.local/share/stranglehold-native`) from your own game files. `make install` puts the game in
`~/.local/opt/stranglehold-native` with an applications-menu entry.

Run `build/stranglehold` (add `--window` for a window). Saves and settings go to the user
folder; `options.txt` there holds the port's few extra settings (display, rumble,
controller_layout, frame_limit, field_of_view).

## How it's made

[DESIGN.md](DESIGN.md) is the full working record: what is translated, every hook into the game
and why, the controller work, the decoded Midway menu format (`tools/screenset.py`), and what
was tried and dropped. Code facts are marked [verified] with their evidence or [guess].

- [AntiStatic](https://github.com/AntAir267/AntiStatic-Recomp-Toolkit) (`third_party/antistatic`,
  pinned to a release): the translator (x86 to C), the CPU core, the Windows, DirectSound and
  DirectInput stand-ins and the Direct3D 9 bridge to DXVK.
- `runtime/`: this game's own code: `port.h` (what the toolkit needs to know about the game), the
  game hooks and controller work (`game.c`), D3DX (`d3dx.c`) and the network and optional
  system parts it does without.
- `tools/`: package and menu tools for the game's files (`upkpatch.py`, `screenset.py`, ...).
- `builds/gog.py`: everything specific to this one build of the game, as addresses only.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Never attach or commit game files.

## Licence

The code here is released into the public domain under the [Unlicense](LICENSE).
AntiStatic is its own repository (Unlicense) linked as a submodule.
`third_party/dr_libs/dr_flac.h` is David Reid's (public domain or MIT-0). SDL3 and DXVK (zlib
licence) are not included; you build them yourself.

Stranglehold is a trademark of its owners. This project is not affiliated with or endorsed by
Midway, Warner Bros. Games, Tiger Hill Entertainment or GOG.
