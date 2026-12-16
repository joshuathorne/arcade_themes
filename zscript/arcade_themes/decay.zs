// DECAY: Total Chaos. A worn bone serif eaten at the edges, dried blood for the top states, dotted marks and
// grained dark-rust glass. Worn on Follows Theme in Total Chaos. Art: tools/themes/decay.py.
class ArcadeThemes_Decay : Service
{
	override String GetStringUI(String request, String stringArg, int intArg, double doubleArg,
		Object objectArg, Name nameArg)
	{
		if(request == "theme.name") return "Decay";
		if(request == "theme.for")  return "Total Chaos";
		if(request == "theme.roles")
			return "set=decay|hud=ATDECAY|title=hud"
				.. "|ink.white=ATDeBone|ink.gold=ATDeBrass|ink.gray=ATDeAsh|ink.red=ATDeBlood"
				.. "|ring=B0281C,9C6A50,EDE3CC|wash=2A1410|bracket=EDE3CC,B0281C|panels=1";
		return "";
	}
}
