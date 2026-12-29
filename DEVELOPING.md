# Making an arcade theme

An arcade theme is a ZScript `Service` and a set of art. The arcade asks every loaded Service for a theme, so a theme module names no arcade class and loads with or without the arcade. This module's themes are the examples: `zscript/arcade_themes/castle.zs` with its renderer `tools/themes/castle.py`.

## The Service

Answer these requests in `GetStringUI`. The arcade asks only in ui scope.

| Request | Answer |
|---|---|
| `theme.name` | The name in the menu: 20 characters or fewer. `Doom` and `Follows Theme` are taken, and so are the arcade's own `Facet`, `Ghost` and `Praetor`. |
| `theme.for` | Games the theme dresses on Follows Theme, comma-separated: `Doom`, `Heretic`, `Hexen`, `BlooM`, `Doom 64`, `Wolfenstein`, `Ashes`, `Total Chaos`, `Siren`, `Retribution`, `Golden Souls`, `D4D`, `Embers`, `Death Foretold`, `Titan`, `Argent`, `Zion`, `D4V` (`CSH_Game.Label`). Optional. |
| `theme.skin` | PDA themes it follows on Follows Theme, by `pda_skin` name (`GHOST`, `GRIMOIRE`). Optional. |
| `theme.roles` | Its roles, `role=value` joined by `|`. A role left out keeps Doom's. |

```zscript
class MyMod_Ember : Service
{
	override String GetStringUI(String request, String stringArg, int intArg, double doubleArg,
		Object objectArg, Name nameArg)
	{
		if(request == "theme.name")  return "Ember";
		if(request == "theme.roles") return "set=ember|hud=MYEMBER|title=hud|ring=FF4010,FFA040,FFE0B0";
		return "";
	}
}
```

Follows Theme picks the theme whose `theme.skin` names the PDA's current theme, then the one whose `theme.for` names the game, else Doom. A `theme.skin` counts only while a loaded mod offers that PDA theme. A player's choice is stored by name in `csh_theme_choice`; a choice whose theme is not loaded follows as Follows Theme does.

## Roles

| Role | Value | What it changes |
|---|---|---|
| `set` | a folder name | the art below is read from that folder |
| `hud` | a FONTDEFS face | the score card, threat panel, results card and every HUD label |
| `title` | `hud` | the map title in the `hud` face; left out, the title keeps BIGFONT |
| `ink.white`, `ink.gold`, `ink.gray`, `ink.red` | TEXTCOLO range names | the neutral text colors; colors that carry a meaning (elements, rewards, chain heat) keep theirs |
| `decode` | `figures` or `type` | titles and results arrive as figures turning into letters, or typed behind a block cursor (the face's `_`) |
| `motion` | `glitch` | callouts jitter in with an echo |
| `ring` | `hot,mid,cool` as RRGGBB | the chain timer ring as the chain lapses, half lapses, and starts |
| `wash` | RRGGBB | the full-screen tint during slow motion |
| `bracket` | `perfect,cancel` as RRGGBB | the brackets round a canceled attack |
| `panels` | `1` | the set ships the two plates below |
| `words` | `file:WORD` pairs, comma-separated: `csh_knife:CLEAVE,csh_thrown:HURLED` | the callouts whose art reads another word, by file name without `.png`; the arcade's SKILLS pages name those callouts by it |

## Art

Each file replaces the arcade's file of the same name; a file the set lacks falls back to the arcade's.

| Folder | Files |
|---|---|
| `graphics/callouts/<set>/` | the callouts (`csh_overkill.png` and the rest, 200x200) |
| `graphics/comic/<set>/` | the beatdown words, `csh_comic_<word>.png` |
| `graphics/cshicon/<set>/` | the element icons, `csh_el_<element>.png` and the `H` variant for the hot state |
| `graphics/panels/<set>/` | `cshcard.png` 256x256 with a 40-pixel nine-slice border, behind the results card; `cshstrip.png` 160x64 with a 20-pixel border, behind the score card and the threat panel |

The face: a FONTDEFS font with glyphs 65 pixels tall, as the arcade's own. Text colors: a TEXTCOLO lump with the four ranges the `ink.*` roles name. Copy this module's `fontdefs.txt` and `textcolo.txt` for the form.

A theme of yours can draw its art any way, under these names. Or write a renderer and let the arcade's tools draw the whole set: `tools/themes/<set>.py` with the hooks `callout`, `comic`, `glyph` (with `FACE` and `SPACE`), `icon`, `hit` and `plate`, documented in `joshs_arcade_doom/tools/theme_plugin.py`. `tools/themes/castle.py` is the example. A renderer's `WORDS` and its Service's `words` role name the same words; `make_callouts.py` stops when they differ. This module's renderers:

| Renderer | Set | Draws with |
|---|---|---|
| `castle.py` | Castle | `_shared.py`, `_blockface.py` (BLOCK, a pixel face of its own) |
| `wasteland.py` | Wasteland | `_shared.py`, VT323 |
| `decay.py` | Decay | `_shared.py`, Barlow Condensed |
| `hexen.py` | Grimoire | `_relief.py`, Manufacturing Consent, Texturina |
| `bloom.py` | Charnel | `_relief.py`, Voltaire, Charnel's pen-drawn capitals |

`_shared.py` fits a word to a band and paints it; `_relief.py` lights height fields from the upper left with the PDA Grimoire and Charnel themes' helpers, which it reads from `pda_themes/tools`. `tools/fetch_fonts.py` downloads every typeface the renderers read into `ARCADE_THEMES_FONTS` (default `E:/tmp/grim/fonts`). Then:

```
python make_callouts.py --set castle --root ../../arcade_themes
python make_comic.py    --set castle --root ../../arcade_themes
python make_font.py     --set castle --root ../../arcade_themes
python make_themeart.py --set castle --root ../../arcade_themes
```

Run them from `joshs_arcade_doom/tools`, with numpy, scipy, Pillow and fontTools. `--set all --root ../../arcade_themes` draws every set this module holds.

## Rules

- Name no arcade class and read no arcade cvar. The Service is the whole contract.
- Prefix your classes with your mod's name (`ArcadeThemes_Castle`).
- Keep `version "4.12"` and put your scripts under `zscript/<your mod>/`. A folder named like your mod's own folder, one level in, stops GZDoom 4.12.2 at load.
- Reference art by full path with extension; a bare name can hit another archive's lump.

## Checking a theme

1. Load the arcade and your module, open Screen & Sound -> Arcade Theme: your name is in the list.
2. Choose it, start a map, shoot something: the callouts, score card and results card wear it.
3. Set `csh_theme_choice ""` (Follows Theme) and wear the PDA theme your `theme.skin` names, or start a game your `theme.for` names: the arcade picks it.
