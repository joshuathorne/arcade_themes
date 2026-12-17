// CHARNEL: BlooM, after the PDA's CHARNEL theme. Dripping pen-drawn capitals in gore paint, worn lettering on the HUD,
// wet-tissue icons in a rim of clotted blood, plates of brass pipe, meat and a blood gutter. Worn on Follows Theme in
// BlooM, and while the PDA wears its CHARNEL theme. Art: tools/themes/bloom.py.
class ArcadeThemes_Charnel : Service
{
	override String GetStringUI(String request, String stringArg, int intArg, double doubleArg,
		Object objectArg, Name nameArg)
	{
		if(request == "theme.name") return "Charnel";
		if(request == "theme.for")  return "BlooM";
		if(request == "theme.skin") return "CHARNEL";
		if(request == "theme.roles")
			return "set=bloom|hud=CSHBLOOM|title=hud|ink.white=CshBlChalk|ink.gold=CshBlBile"
				.. "|ink.gray=CshBlSlate|ink.red=CshBlGore|ring=DC1810,D2BE46,ECE8E0|wash=3A4A10"
				.. "|bracket=E8D060,C43C2C|panels=1|words=csh_knife:SKEWERED,csh_thrown:TNT";
		return "";
	}
}
