// WASTELAND: Ashes. Thin wide-spaced cyan capitals that glow, red for the top states, terminal-green monospace and
// translucent navy panels with hairline borders; text types in like a transmission and callouts glitch in. Worn on
// Follows Theme in both Ashes episodes, and while the PDA wears its WASTELAND theme. Art: tools/themes/wasteland.py.
class ArcadeThemes_Wasteland : Service
{
	override String GetStringUI(String request, String stringArg, int intArg, double doubleArg,
		Object objectArg, Name nameArg)
	{
		if(request == "theme.name") return "Wasteland";
		if(request == "theme.skin") return "WASTELAND";
		if(request == "theme.for")  return "Ashes";
		if(request == "theme.roles")
			return "set=wasteland|hud=ATWASTE|title=hud"
				.. "|ink.white=ATWaText|ink.gold=ATWaAmber|ink.gray=ATWaSteel|ink.red=ATWaRed"
				.. "|decode=type|motion=glitch"
				.. "|ring=FF3C50,FFC860,60E0FF|wash=0A2040|bracket=FF5060,60E0FF|panels=1";
		return "";
	}
}
