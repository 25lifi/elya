# EffectCraft in this studio: what was checked, what it cannot do, what we do instead

EffectCraft (github.com/storytold/effectcraft) is an open-source compositor built like After Effects: compositions, layers, keyframes,
effects, expressions. Licence: MIT or Apache-2.0 (its name and logo are trademarks and are not used in any film). It is **not** After
Effects and it is young: version 0.26.0, first commit in October 2026, and its own documents call it alpha and say it "isn't yet
recommended for production client work". So nothing here is assumed: every line below was run on this machine on 2026-12-21
(Linux x86_64, 4 processor cores, no graphics card, so EffectCraft renders on the processor).

Installed by `bash tools/setup.sh` from the official release, checked against the release's published SHA-256.
Checked any time with `python3 studio.py doctor`.

## How the studio drives it

| Way | What for | Where |
|---|---|---|
| **MCP** (`effectcraft-cli mcp`, JSON-RPC over stdio, 27 tools over 766 engine commands) | building a film command by command, looking at single frames while building | `core/ec.py` (`Session`) |
| **CLI render queue** (`effectcraft-cli render project.ecproj --comp Main --out f_[#####].png`) | the final frames | `core/ec.py` (`render`) |
| **CLI one-shots** (`info`, `commands`, `exec`, `run steps.json`, `script file.jsx`, `props`, `render-frame`) | inspection, AE-style scripts | by hand |

`.mcp.json` in this folder registers the same server for an MCP client that opens this folder.

## Checked and working

* Headless start, MCP handshake, saving and re-opening `.ecproj`, 16 bits a channel.
* **Arabic text**: joined letters, right-to-left, Arabic and Latin in one line, the variable Alexandria font at every weight,
  a different colour and weight for part of a line (`layer.setText` with a character range).
* Text animators: opacity, blur and position driven by a range selector that works **by words** (the line arrives word by word, right to left).
* PNG sequences with transparency (16-bit), stills, nested compositions, parenting to a keyframed null, blend modes, track mattes,
  adjustment layers, expressions, layer motion blur (with the composition's motion-blur switch on).
* Shape layers: rectangles, ellipses, drawn paths, Trim Paths (a line that draws itself).
* Effects used in films: 4-Color Gradient, Fractal Noise, Tint, Gaussian Blur, Directional Blur, Fast Radial Blur (zoom blur),
  Radial Blur, Glow, Unsharp Mask, Levels, Linear Wipe, Light Sweep, Drop Shadow, Curves, Vignette, Add Grain, Particle Emitter 3D.
* Classic 3D: a layer turned in depth seen through a camera layer.
* Speed at 2160×3840, 16 bits: a plain frame under 1 s, a full film frame (plate, glow, text, grade, grain) 2 to 5 s, a zoom-blur transition frame about 14 s (two layers blurred).

## What it cannot do here, and the way round

| Limit (found or stated by the project) | The way round in this studio |
|---|---|
| Alpha software; how close its picture is to After Effects is not measured | Every film is looked at frame by frame while it is built (`cine --look`), then passes the gates on the finished file; the project file is kept so a film can be rendered again |
| No `.aep` import, no After Effects plug-ins (no Element 3D, no Trapcode) | 3D comes from Blender (Cycles); particles and light effects from EffectCraft's own effects |
| No graphics card on this machine: the "GPU acceleration" switch does nothing headless | The processor renderer; films are planned around its speed |
| Encoders are pure Rust and young (its notes call HEVC/AV1 inefficient); no FFmpeg inside | EffectCraft writes a PNG sequence; FFmpeg makes the delivery file and carries the sound |
| Some effects are very slow on the processor at 2160×3840: Directional Blur about 16 s a frame, Fast Radial Blur 17 to 28 s | Gaussian Blur in one direction (0.5 s) for streaks; Radial Blur of the Zoom kind (5 s) for zoom transitions. `effectcraft-cli bench` (in Python: `ec.bench(project, comp, t)`) names the slowest layer and effect of a frame: run it on a normal moment and on a transition before any long render |
| Add Grain at a visible strength makes the delivered file several times larger (at 1080×1920: strength 0.42 → 70 Mbps, 0.12 → 12 Mbps, none → 5 Mbps, same quality setting) | The grade's grain is 0.12 by default (enough against banding); a brief can set `"grain"` |
| The PNG frames of a film are large (about 15 MB each at 2160×3840) | Check the free disk before a render (7 GB for 15 s); `cine` deletes the frames once the gates pass |
| The render queue numbers the files by the composition's frame number (`f_00030.png` for second 1.0 at 30 fps) | `cine` reads the first number on disk and hands it to FFmpeg |
| MCP `render_frame` answers with a small preview unless told | `ec.frame()` always sends `max_side` |
| Effect parameter names differ from After Effects' and cannot be guessed | `ec.fx()` applies the effect, then finds each parameter by its real name; a wrong name is an error that lists the real ones |
| Keyframe times are layer time by default | `ec.keys()` always sends `timeBase: comp` |
| File access checks the real path: a linked footage folder is "outside the automation roots" | `ec.Session` adds the real path of every folder in `footage/` |
| `shape.newPath` draws into the selected shape layer, not a new one | `ec.path()` makes the layer first |
| No command that measures a line of text | `core/cine.py` measures with the same font through Pillow (with Raqm shaping) and shrinks a line that would not fit |
| A sequence imports only the frames that are on disk at that moment | `cine` refuses to start a film while a hero is still rendering (except `--look --draft`) |
| Light Sweep lights the whole layer, floor included | The end card's glint is a soft bar in Add mode seen through a luma matte made from the still itself (Levels), so only the bright object catches it |
| A blend mode inside a nested composition acts only inside it (as in After Effects) | Text scrims are transparent gradients (a solid with a feathered Linear Wipe), not Multiply layers |
| A multi-layer EXR shows black until a layer is picked with EXtractoR | Heroes are 16-bit PNG with transparency (EXR works, with EXtractoR) |
| A Blender model (glTF) can be imported and lit, and a camera made from the file's camera, but the picture is a simple real-time one and the camera's framing did not match Blender's | Not used for finished pictures. Blender renders the hero with Cycles; labels follow 3D parts through `tracks.json` (the screen position of each part for every frame, written by Blender, keyed onto a null in EffectCraft) |
| `camera.exportBlender` (a tracked camera sent to Blender) | Not tested: no film here starts from tracked live footage |
| Its own sound tools | Not tested: the studio's mixer (`core/sound.py`) places the effects and FFmpeg muxes them |
| `api.github.com` is closed for this repository from this environment | Releases and the source are read from `github.com` directly |

## 4K, honestly

Text, backgrounds, air, labels, transitions and the grade are drawn by EffectCraft at 2160×3840.
A Cycles frame at 2160×3840 costs 80 to 150 s on this machine's four cores, so moving heroes are rendered at 1080×1920 and enlarged ×2
in EffectCraft (with a light sharpening), and the frame the film ends on is rendered once at the full 2160×3840 and takes over for the
end card. `report.json` of every film says which is which. With a graphics card, set `"scale": 100` in the shot files and nothing is enlarged.

Two lessons from building cards over MCP: a composition's name must be unique in the project (a sub comp named like its beat's comp,
`B3_code` inside beat `B3_code`, silently empties the beat), and sub comps are built before the beat's own comp is opened, because the
beat comp is the one that receives the layers that follow.
