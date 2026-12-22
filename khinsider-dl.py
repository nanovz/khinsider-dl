import argparse
import pathlib
from urllib.parse import urlparse, unquote
from bs4 import BeautifulSoup
import requests
import cloudscraper

from kh_enums import *

VERSION = 0.1



def load_page_text(url):
    scraper = cloudscraper.create_scraper()
    request = scraper.get(url)
    # TODO this is horrible error checking
    if(request):
        return request.text
    scraper.close()
    

def is_song_page(text):
    soup = BeautifulSoup(text, "html.parser")
    song_format_paragraph = soup.find('p', id='song-format')
    if song_format_paragraph:
        return True
    else:
        return False

def is_album_page(text):
    soup = BeautifulSoup(text, "html.parser")
    songlist_table = soup.find('table', id='songlist')
    if songlist_table:
        return True
    else:
        return False


class Song:
    def __init__(self, title, type, developer, year, platform, track_number):
        # song metadata data
        self.title = title
        self.type = type # single, soundtrack, etc
        self.developer = developer
        self.year = year
        self.platform = platform # game console
        self.track_number = track_number
        self.download_links = {
            'mp3': None,
            'ogg': None,
            'flac': None
        }

class DownloadItem:
    def __init__(self):
        self.status = None
        self.__page_url = None

    def __parse_song_page(self):
        pass

    def __parse_album_page(self):
        pass

    def set_page_url(self, url):
        # TODO url verification
        self.__page_url = url

    def start_download(self):
        self.status = "starting"
        if(is_song_page(self.__page_url)):
            pass
        elif(is_album_page(self.__page_url)):
            pass

    def stop_download(self):

        pass

class DownloadManager:
    def __init__(self):
        self.dlitem_list = []

    def add_url(self, url):
        text = load_page_text(url)
        dlitem = DownloadItem()
        dlitem.set_page_url(url)
        self.dlitem_list.append(dlitem)
            

    def download_files(self, url):
        pass


parser = argparse.ArgumentParser(
        prog='khinsider-dl',
        description='downloads khinsider files',
        )

#parser.add_argument('url', help='The URL to khinsider song or album')
#parser.add_argument('-o', '--outputdir', help='Where you want to store the downloaded music', default='.')

# TODO issue with format:
# stuff like: https://downloads.khinsider.com/game-soundtracks/album/off-macos-windows-gamerip-2008
# has mp3 & ogg... but mp3 is the most common for all songs. sometimes there is flac.
# FOR NOW... let's just comment out format option
#parser.add_argument('-f', '--format', help='formats: mp3, all. \'all\' downloads all avaliable formats', choices=['mp3', 'all'], default='mp3')

args = parser.parse_args()

def main():
    print(f"KHInsider-dl Version {VERSION}")

    #text = load_page_text("https://downloads.khinsider.com/")
    dlman = DownloadManager()
    dlman.add_url("https://downloads.khinsider.com/")
    
    

if __name__ == '__main__':
    main()



