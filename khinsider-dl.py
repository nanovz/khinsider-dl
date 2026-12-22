import argparse
import pathlib
#from urllib.parse import urlparse, unquote
#import urllib
from bs4 import BeautifulSoup, Tag
import cloudscraper
from dataclasses import dataclass
import asyncio
from collections.abc import Iterable
import requests
from kh_enums import *
from urllib.parse import urljoin
from tqdm import tqdm

VERSION = 0.2

parser = argparse.ArgumentParser(
        prog='khinsider-dl',
        description='downloads khinsider files',
        )


# TODO add actual url parsing
parser.add_argument("url", help="Album or song page URL")
parser.add_argument("-o", "--output", help="output directory", default="./")
parser.add_argument("-f", "--format", 
                    help="preferred file format. if the preferred file format isn't found then the next best will be downloaded (flac->mp3->ogg)",
                    default="mp3",
                    choices=["mp3", "flac", "ogg", "all"])


args = parser.parse_args()

FALLBACK_ORDER = ["flac", "mp3", "ogg"]

def pick_format(links: dict[str, str]) -> str | None:
    # preferred format first, then the fallback chain without duplicates
    order = [args.format] + [f for f in FALLBACK_ORDER if f != args.format]
    for fmt in order:
        if links.get(fmt):
            return fmt
    return None

def get_page_text(url: str):
    scraper = cloudscraper.create_scraper()
    request = scraper.get(url)
    # TODO this is horrible error checking
    if(request):
        return request.text
    scraper.close()


@dataclass
class Song:
    def __init__(
        self,
        title: str,
        type: str | None = None,
        developer: str | None = None,
        year: int | None = None,
        platform: str | None = None,
        album: str | None = None,
        track_number: int | None = None,
    ) -> None:
        self.title = title
        self.type = type
        self.developer = developer
        self.year = year
        self.platform = platform
        self.album = album
        self.track_number = track_number
        self.download_links: dict[str, str] = {
            'mp3': "",
            'ogg': "",
            'flac': "",
        }

def extract_hrefs(tags: Iterable[Tag]) -> list[str]:
    hrefs: list[str] = []
    for tag in tags:
        if tag.name == "a":
            anchor = tag
        else:
            anchor = tag.find("a") or tag.find_parent("a")
        if not isinstance(anchor, Tag):
            continue
        href = anchor.get("href")
        if isinstance(href, str):
            hrefs.append(href)
    return hrefs

def get_song_from_song_page(text: str) -> Song:
    soup = BeautifulSoup(text, "html.parser")
    
    # we return a list of songs. this is so we can handle
    # albums and single songs just fine, since a song is 
    # simply a list of len 1.
    song_format_tags = soup.find_all('p', class_='song-format')
    links = extract_hrefs(song_format_tags)

    # get title of song from scraping
    title_tag = soup.find('h2', class_='song-mobile-title')
    if not isinstance(title_tag, Tag):
        raise ValueError("No song title found on page")
    song_title = title_tag.get_text(strip=True)

    # get album
    metadata = soup.find('span', class_='song-metadata')
    album_tag = metadata.find('b') if isinstance(metadata, Tag) else None
    song_album = album_tag.get_text(strip=True) if isinstance(album_tag, Tag) else None

    song = Song(
        title = song_title,
        #title = "song name here",
        type = None,
        album = song_album, #TODO scraping this is annoying since nothing directly tagged
        platform = None,
        track_number = None,
        developer = None,
        year = None
    )
    # see what file formats we have links for
    for i in links:
        if (".mp3" == pathlib.Path(i).suffix):
            song.download_links['mp3'] = i
        if (".ogg" == pathlib.Path(i).suffix):
            song.download_links['ogg'] = i
        if (".flac" == pathlib.Path(i).suffix):
            song.download_links['flac'] = i
    return song

# returns a list of song page URLs
BASE_URL = "https://downloads.khinsider.com"

def get_song_pages_from_album_page(text: str, base_url: str = BASE_URL) -> list[str] | None:
    soup = BeautifulSoup(text, "html.parser")
    urls: list[str] = []
    for cell in soup.find_all("td", class_="album-track-title"):
        link = cell.find("a")
        if not isinstance(link, Tag):
            continue
        href = link.get("href")
        if isinstance(href, str):
            urls.append(urljoin(base_url, href))
    return urls or None
    
    

# TODO making this one big function was horrible
# because albums need to parse pages at some point
def parse_page(text: str) -> list[Song] | None:
    soup = BeautifulSoup(text, "html.parser")
    # TODO is there a better way to do this?
    is_song = bool(soup.find('h2', class_='song-mobile-title'))
    is_album = bool(soup.find('table', id='songlist'))
    # we return a list of songs. this is so we can handle
    # albums and single songs just fine, since a song is 
    # simply a list of len 1.
    if(is_song):
        song = get_song_from_song_page(text)
        return [song]
    elif(is_album):
        song_list: list[Song] = []
        # list of html chunks of song pages
        song_page_urls = get_song_pages_from_album_page(text)
        if song_page_urls is not None:
            for i in song_page_urls:
                song_page_text = get_page_text(i)
                if (song_page_text is not None):
                    song_list.append(get_song_from_song_page(song_page_text))
                    
            return song_list


    else:
        raise RuntimeError("Was not able to determine if html was a song or album page")
    

#TODO like yt-dlp's download class we should probably 
# have progress hooking.... ugh
@dataclass
class DownloadItem:
    status: KhDownloadItemStatus
    page_url: str
    output_dir: pathlib.PurePath

    async def start_download(self):
        self.status = KhDownloadItemStatus.FETCHING
        if(self.page_url):
            page_text = get_page_text(self.page_url)
            if(page_text is not None):
                result = parse_page(page_text)
                if(result is not None):
                    for songs in result:
                        fmt = pick_format(songs.download_links)
                        if fmt is None:
                            print(f"No downloadable format found for {songs.title}")
                            continue
                        r = requests.get(songs.download_links[fmt], stream=True)
                        assert(r.status_code == 200)

                        # Source - https://stackoverflow.com/a/37573701
                        # Posted by leovp, modified by community. See post 'Timeline' for change history
                        # Retrieved 2026-12-22, License - CC BY-SA 4.0
                        # Streaming, so we can iterate over the response.
                        # Sizes in bytes.
                        total_size = int(r.headers.get("content-length", 0))
                        block_size = 1024

                        with tqdm(total=total_size, unit="B", unit_scale=True) as progress_bar:
                            with open(songs.title + "." + fmt, "wb") as file:
                                for data in r.iter_content(block_size):
                                    progress_bar.desc = songs.title + "." + fmt
                                    progress_bar.update(len(data))
                                    file.write(data)

                        if total_size != 0 and progress_bar.n != total_size:
                            raise RuntimeError("Could not download file")
                                


    async def stop_download(self):
        pass

@dataclass
class DownloadManager:
    __dlitems_list: list[DownloadItem]

    def __init__(self):
        self.__dlitems_list = []

    def add_url(self, url: str):
        #text = get_page_text(url)
        dlitem = DownloadItem(
            status=KhDownloadItemStatus.PAUSED,
            page_url=url,
            # TODO proper output dir handling
            output_dir = pathlib.PurePath("./")
            )
        self.__dlitems_list.append(dlitem)

    async def start_download_all_files(self):
        # TODO horrible error check for dlitems list, bad
        if(self.__dlitems_list):
            assert("Dlitems list is invalid")
        for i in self.__dlitems_list:
            await i.start_download()
        pass

async def main():
    print(f"KHInsider-dl Version {VERSION}")
    dlman = DownloadManager()
    print("Attempting to add url to dlman", args.url)
    dlman.add_url(args.url)
    await dlman.start_download_all_files()
    print("Finished downloading.")
    #breakpoint()
    
    
    

if __name__ == '__main__':
    asyncio.run(main())



