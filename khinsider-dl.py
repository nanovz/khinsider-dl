import argparse
import pathlib
#from urllib.parse import urlparse, unquote
#import urllib
from bs4 import BeautifulSoup
import cloudscraper
from dataclasses import dataclass

from kh_enums import *

VERSION = 0.2

def get_page_text(url: str):
    scraper = cloudscraper.create_scraper()
    request = scraper.get(url)
    # TODO this is horrible error checking
    if(request):
        return request.text
    scraper.close()


@dataclass
class Song:
    title: str
    type: str
    developer: str
    year: int
    platform: str
    track_number: int = 0
    download_links = {
            'mp3': None,
            'ogg': None,
            'flac': None
    }

# big parsing function
def parse_page(text: str) -> list[Song]:
    soup = BeautifulSoup(text, "html.parser")
    is_song = bool(soup.find('p', id='song-format'))
    is_album = bool(soup.find('table', id='songlist'))

    # we return a list of songs. this is so we can handle
    # albums and single songs just fine, since a song is 
    # simply a list of len 1.
    if(is_song):
        
        
    elif(is_album):
        pass
    else:
        raise RuntimeError("Was not able to determine if html was a song or album page")

@dataclass
class DownloadItem:
    status: KhDownloadItemStatus
    page_url: str
    output_dir: pathlib.PurePath

    async def start_download(self):
        self.status = KhDownloadItemStatus.FETCHING

        parse_page(self.page_url)

    async def stop_download(self):
        pass

@dataclass
class DownloadManager:
    def __init__(self):
        self.__dlitems_list: list[DownloadItem]

    def add_url(self, url: str):
        #text = get_page_text(url)
        dlitem = DownloadItem(
            status=KhDownloadItemStatus.PAUSED,
            page_url=url,
            # TODO proper output dir handling
            output_dir = pathlib.PurePath("./")
            )
        self.__dlitems_list.append(dlitem)
            

    def download_files(self):
        pass


    

parser = argparse.ArgumentParser(
        prog='khinsider-dl',
        description='downloads khinsider files',
        )

args = parser.parse_args()

def main():
    print(f"KHInsider-dl Version {VERSION}")

    #text = load_page_text("https://downloads.khinsider.com/")
    dlman = DownloadManager()
    dlman.add_url("https://downloads.khinsider.com/")
    
    

if __name__ == '__main__':
    main()



