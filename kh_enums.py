from enum import Enum

class KhDownloadItemStatus(Enum):
    NONE = 0
    FINISHED = 1
    PAUSED = 2
    ERROR = 3
    FETCHING = 4
    DOWNLOADING = 5
