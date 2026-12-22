# khinsider-dl
This mass downloads khinsider stuff. Albums and individual songs.
You can use the -f argument to pick flac/mp3/ogg format to download. No longer blocked by cloudflare thankfully

# Usage
khinsider-dl [options] URL
Argument	Description	Default
URL	Album or song page URL (can appear anywhere on the command line)	required
-o, --output DIR	Output directory	./
-f, --format {mp3,flac,ogg}	Preferred file format. If it isn't available, the next best is used in the order flac -> mp3 -> ogg
-h, --help	Show help and exit	

Examples

khinsider-dl https://downloads.khinsider.com/game-soundtracks/album/minecraft
khinsider-dl -f flac https://downloads.khinsider.com/game-soundtracks/album/minecraft
khinsider-dl -o ~/Music -f ogg https://downloads.khinsider.com/game-soundtracks/album/minecraft

# Todo (please read this if you're bolder then i am)
- If this can be a part of youtube-dl itself i would be extremely happy. so if you're reading this, you can try that or else i'll have to. 
