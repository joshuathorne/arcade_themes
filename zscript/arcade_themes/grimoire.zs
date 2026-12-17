// GRIMOIRE: Hexen and Heretic, after the PDA's GRIMOIRE theme. Callouts carved in stone in blackletter small
// letters, a carved serif on the HUD, enamel icons in gilt-bronze cells, stone plates with iron-bossed corner blocks.
// Worn on Follows Theme in Hexen and Heretic, and while the PDA wears its GRIMOIRE theme. Art: tools/themes/hexen.py.
class ArcadeThemes_Grimoire : Service
{
	override String GetStringUI(String request, String stringArg, int intArg, double doubleArg,
		Object objectArg, Name nameArg)
	{
		if(request == "theme.name") return "Grimoire";
		if(request == "theme.for")  return "Hexen,Heretic";
		if(request == "theme.skin") return "GRIMOIRE";
		if(request == "theme.roles")
			return "set=hexen|hud=CSHHEXEN|title=hud|ink.white=CshHxBone|ink.gold=CshHxGilt"
				.. "|ink.gray=CshHxAsh|ink.red=CshHxBlood|ring=C82814,E8A840,F2E4C4|wash=601008"
				.. "|bracket=F8D27A,D2C4AA|panels=1|words=csh_knife:CLEAVE,csh_thrown:HURLED";
		return "";
	}
}
