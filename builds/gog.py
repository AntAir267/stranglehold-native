"""Per-build knowledge for Stranglehold PC, GOG 1.1 v2 (Retail-Stranglehold.exe linked 2007-11-13).

Addresses only: no code or data from the game lives in this repository.
"""
NAME = 'gog-1.1v2'

# The modules translated together, the program first: (name as imported, file, sha256).
# All ship in the game's Binaries folder. msvcr80.dll and msvcp80.dll are Microsoft's Visual C++
# 2005 runtime; binkw32.dll plays the movies.
# Not translated: d3dx9_28.dll (the program uses only D3DXMatrixInverse, D3DXCompileShader and
# D3DXDisassembleShader: the runtime answers them), dinput8.dll in the folder (GOG's
# patch loader for Binaries/patches/main.patch; the real DirectInput is the runtime's),
# wxmsw262u.dll (wxWidgets 2.6.2: the program runs its own loop when its command line has
# -nowxwindows, WinMain 0x401ae2 [verified: disassembly], so the runtime passes that and only
# answers wx's imports with stubs).
MODULES = [
    ('Retail-Stranglehold.exe', 'Binaries/Retail-Stranglehold.exe', '59b9f06a30560ed1a635ea80c027972bd5203a98dd45b2bfbdb31ac85b2758d6'),
    ('MSVCR80.dll', 'Binaries/msvcr80.dll', '02bdde38e4c6bd795a092d496b8d6060cdbe71e22ef4d7a204e3050c1be44fa9'),
    ('MSVCP80.dll', 'Binaries/msvcp80.dll', '2026f3c4f830dff6883b88e2647272a52a132f25eb42c0d423e36b3f65a94d08'),
    ('binkw32.dll', 'Binaries/binkw32.dll', 'feeb17a6f9a8287061fe350c08ff017d8d92bec46773448101ef1e771c9a0118'),
    # Double Fusion in-game advertising: translated so the program gets the real object it calls
    # without checking (0x45e6a7 stores CreateDFEngine's result, 0x45e794 calls through it
    # [verified: disassembly]); its network calls fail in the runtime, so no ads are fetched.
    ('DFEngine.dll', 'Binaries/DFEngine.dll', 'b88e12a3fa79f102f7bef1bea7e3fb0cadc0db5f26ab4be19b9dd8013ed47344'),
]

# DFEngine's own copy of __CxxFrameHandler3 (a static C runtime, so not found as an import): its
# 75 FuncInfos are read through it, and the 4 functions there that catch an error and go on get
# their place to go on at [verified: the stubs' `mov eax, FuncInfo; jmp`, e.g. 0x61073a0f; its body
# takes eax and passes 8 arguments on, as MSVCR80's does]
CXX_FRAME_HANDLERS = [0x61059746]

# Functions discovery turned away. 0xb89650: a virtual method (vtable pointers at 0xd5f638 and
# three more, all relocated) with an SEH prologue, rejected as "inside the code of another
# function" (the preceding function's bounded-by-scan jump table runs into it) [verified: the
# translated program called it, 0xb8e776]. The other 50 relocated pointers rejected that way
# point into functions (exception handlers' continuations, catch blocks) [verified: their bytes];
# the 833 padded starts nothing references are dead library code (every pointer here is
# relocated, and direct calls are followed) [verified: work/why_rejected.py].
EXTRA_ENTRIES = [0xb89650]
NOT_ENTRIES = []
JUMP_TABLES = {}
NONLOCAL_JUMPS = []
NORETURN_IMPORTS = ['ExitProcess', 'ExitThread', 'TerminateProcess', 'FatalExit', 'FatalAppExitA']

# Calls through a pointer whose callee changes the x87 stack (the translator assumes they don't and
# checks at run time): call-site address -> effect, or None when it depends on the callee (the
# function then keeps the x87 stack in the CPU record, right for any depth)
ICALL_FPU = {
    # a forwarder (0x40be60: this->vtable[+0x10c](float, int), then ret 8; itself a virtual method
    # shared by 17 vtables, identical code folded) whose callee returns a float in some classes and
    # nothing in others [verified: fpu_depth_fail at 0x40be75 with top 1, and with top 0 once
    # declared +1, in the market level with a pad]
    0x40be75: None,
}

# Code changed before translation (tools/recomp.py): address -> (original bytes, new bytes).
CODE_PATCHES = {
    # the Video Options resolution list keeps only 15 sizes (a chain of width/height compares,
    # 0x6d5690-0x6d57b8: 640x480/400, 800x600, 1024x768, 1280x1024/800/720, 1600x1200,
    # 2560x1600, 1920x1200/1080, 1680x1050, 1440x900, 1152x720, 1360x768, 848x480) [verified:
    # disassembly]: no 2560x1440 (a 16:9 monitor showed the 16:10 2560x1600 with bars). Every
    # size the display offers is accepted, as GOG's loader did ("Unlock all resolutions" in
    # Binaries/patches/main.patch: the same bytes): the first compare's jne goes, and the 640
    # branch jumps to the accept code 0x6d57ba
    0x6d56a4: ('75 1D 81 F9 E0 01 00 00 0F 84 08 01 00 00', '90 90 81 F9 E0 01 00 00 E9 09 01 00 00 90'),
}

MEM_OVERRIDES = {}
# Functions the runtime may hook (hook_<name>, run at the function's entry; returns 1 if it did the
# call itself). Hooks with no handler set cost nothing.
HOOKS = {
    # (this = the engine info; &out FString, action index, layout column): out = the
    # ControllerSettings key of the button bound to an action, ButtonMappings[ControllerLayouts[
    # [[this+0x294] + idx*28 + 0x18] + [this+0x1bc] + column]] (ret 0xc) [verified: disassembly]:
    # the Xbox names while a controller is in use (game.c)
    0x6d1000: 'button_name',
    # the profile's control config pushed by name, always "PCConfig" on PC [verified: the ANSI
    # string 0xdf8404 pushed there, then MwyInputHandler 0x4a3130]: the layout choice (game.c)
    0x6a7240: 'load_profile_config',
    # Localize (cdecl: &out FString, section, key, package, 0, 0; returns &out) [verified: the calls
    # at 0x6bdd4f, 0x6d417b]: the few PC-only strings with keyboard keys written in get the Xbox
    # buttons while a controller is in use (game.c)
    0x6f85c0: 'localize',
    # (this, bool wide): sets the viewport client's widescreen flag (+0x1b8) and, when it changes,
    # tells [[[GEngine 0x10ae0e8]+0x2d8] -> 0x6419d0 -> +0xe4]+0x38 (two 0x7fa notifications); with
    # that chain empty it reads address 0x38 and the game crashed (a play session: 20 s after
    # switching to 2560x1600 in the menus) [verified: disassembly of 0x659620 and the crash
    # backtrace 0x8f5100 -> 0x663100 -> 0x662380 -> 0x659620]: the hook skips the notification then
    0x659620: 'widescreen_flag',
    # the screen engine's GetVar (thiscall: id, x; ret 8) [verified: disassembly, then the engine's
    # variable store 0x9b6990]: id 9999 (undeclared in the game) answers "a pad is in use" for the
    # patched Settings menus (tools/screenset.py controlconfig-pad) (game.c)
    0x6a5250: 'screen_var',
    # the screen engine's variable store: get (thiscall: a, id, x; ret 0xc) and set (a, id, value,
    # x; ret 0x10), under every screen-var read and write (GetVar 0x6a5250, SetVar 0x6a52a0, the
    # widgets) [verified: disassembly of both and their callers 0x6a528a / 0x6a52d9]: var 9998, the
    # Video Options Anisotropic Filtering row (tools/screenset.py video-aniso), is option
    # anisotropic (game.c)
    # (tests) a callee inside 0x718e90's C++ try (states 0..3, catch (const TCHAR*) at 0x718fd0 logs
    # and returns 0) [verified: its FuncInfo 0xf3f2ec, magic 0x19930522; the call at 0x718ef8 is in
    # state 0]: with SHOLD_TEST_THROW the call from there throws, to check a real UE3 catch goes on
    # (game.c try_throw)
    0x7180a0: 'try_throw',
    # (tests) MSVCP80's num_put::put(long), called inside `ostream << int`'s try (0x7c4421f3)
    # [verified: disassembly]: game.c test_io_throw throws from it, to check a catch there goes on
    0x7c4283b3: 'io_put',
    0x9b6990: 'var_get',
    0x9b6a40: 'var_set',
    # the variable store's list getter (thiscall: a, id, node, &texts, x; ret 0x14): returns how many
    # texts a LIST row has and points texts at an array of wide strings [verified: disassembly, and
    # the LIST widget's init 0x9bd6a0]: the Field of View row's choices (game.c)
    0x9b6af0: 'var_list',
    # APlayerCamera's field of view (thiscall, returns degrees in ST0: calls the script's
    # GetFOVAngle), asked only by the view setup 0x8495b0, which builds the projection, the culling
    # frustum and the level-of-detail factor from it and widens it to the screen's shape
    # [verified: disassembly, call graph]: option field_of_view (game.c)
    0x728be0: 'camera_fov',
    # (this: width +4, height +8; &x scale, &y scale; ret 8) the 2D screens' scale: 1/1280 and 1/720
    # when the shape is within 0.01 of 16:10 or 16:9, else 1/640 and 1/480, the 4:3 layout
    # [verified: disassembly]; and (this = the viewport) the widescreen flag by the same shapes:
    # wider screens get the 16:9 layout too, as GOG's loader did ("16:9 HUD layout" in
    # Binaries/patches/main.patch) (game.c)
    0x6d9a30: 'hud_scale',
    0x662380: 'viewport_shape',
    # FWindowsViewport's resize (thiscall: width, height, full screen, x, y): tests give it a size
    0x8f41b0: 'viewport_resize',
}
