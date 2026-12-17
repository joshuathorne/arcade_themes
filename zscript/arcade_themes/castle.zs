// CASTLE: Brutal Wolfenstein's menus. Heavy gold lettering with a hard black drop shadow on marbled red
// plates in a dark beveled frame. Worn on Follows Theme in Brutal Wolfenstein. Art: tools/themes/castle.py.
//
// Everything below is an answer to a request; the arcade asks every Service, so nothing here names
// an arcade class and the module loads with or without the arcade.
class ArcadeThemes_Castle : Service
{
	override String GetStringUI(String request, String stringArg, int intArg, double doubleArg,
		Object objectArg, Name nameArg)
	{
		if(request == "theme.name") return "Castle";
		if(request == "theme.skin") return "CASTLE";
		if(request == "theme.for")  return "Wolfenstein";
		if(request == "theme.roles")
			return "set=castle|hud=ATCASTLE|title=hud"
				.. "|ink.white=ATCaText|ink.gold=ATCaGold|ink.gray=ATCaGray|ink.red=ATCaRed"
				.. "|ring=FF3020,FFC030,FFF0A0|wash=802010|bracket=FFE060,D83A20|panels=1|words=csh_knife:BLADE";
		return "";
	}
}
