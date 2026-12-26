# Making videos in Claude Code on the web

The cloud machine does all the work, so your laptop can be off.

## Make a video

Start a session on this repository and say, for example:
*"Run cloud/setup.sh, then make a video: in this town, every time you sneeze, you swap bodies."*
Claude writes the story, voices it, draws it and sends you the MP4. Listen to it before posting.

Nothing here posts to social media. You upload the MP4 yourself.

## What the setup does

`bash cloud/setup.sh` (safe to run again; `settings.json` and `keys.env` are never committed):

| need | how it is met |
|---|---|
| Blender | `bpy` 5.2.6 (official Blender package on PyPI), because download.blender.org is blocked |
| no screen or graphics card | EEVEE drawing in software through Mesa (the EGL warnings are harmless) |
| `blender` command | `cloud/blender_bpy.py`, linked as `.venv/bin/blender` |
| FFmpeg | system package |
| voice | Kokoro, offline, about 340 MB from GitHub on first run |

No paid service and no API key is used. Each new session starts on a fresh machine, so run the setup again.

## Speed

Software drawing is slow. Measured on 4 cores: the final 1080x1920 version of a 15 second video took 71 minutes, and
the low-resolution preview took 36 minutes. The finished file is `bounce/clips/<name>/out.mp4`. The cloud
settings keep full 1080x1920 but use 8 samples and no ray tracing (`final_samples`, `final_quality`).
Long videos take hours; keep cloud videos short, or render them on a computer with a graphics card.

## Licences of what ends up in a video (original mode)

| part | source | licence |
|---|---|---|
| characters | `tools/make_original_cast.py` | this repository (MIT) |
| set pieces | procedural sets, `blender/standins.py` | this repository (MIT) |
| faces | `assets/generated/faces` | part of this repository (MIT) |
| ground textures | ambientCG | CC0 |
| sound effects | Kenney; BigSoundBank | CC0; royalty-free (don't resell the raw files), per `assets/sfx/LICENSES.md` |
| music | made by `audio_tools/mix.py` | this repository (MIT) |
| caption font | Fredoka | SIL OFL |
| voice | Kokoro-82M model, kokoro-onnx | Apache 2.0, MIT |

The licences above are as stated by this repository or the projects themselves; this is not legal advice.

**Not used in original mode:** `assets/avatars_classic`, `assets/models`, `assets/cache`, the "classic" faces and
`assets/cast_lineup.jpg`. These are Roblox items by Roblox and other creators with no licence here for use in your
videos. They are still in the repository. `new_character.py` builds Roblox-item characters, which are only used with
`"assets": "bundled"`. The blocky style is generic; this project is not affiliated with Roblox, so don't present
videos as official.

Original character pictures: `assets/cast_original.jpg`.
