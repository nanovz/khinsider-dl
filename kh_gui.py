import khinsiderdl as khdl
import asyncio

VERSION = 0.2

async def main():
    print(f"KHInsider-dl Version {VERSION}")
    dlman = khdl.DownloadManager()
    print("Attempting to add url to dlman", khdl.args.url)
    dlman.add_url(khdl.args.url)
    await dlman.start_download_all_files()
    print("Finished downloading.")
    #breakpoint()
    
    
    

if __name__ == '__main__':
    asyncio.run(main())
