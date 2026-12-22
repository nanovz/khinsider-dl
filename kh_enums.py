from enum import Enum

class DownloadItemStatus(Enum):
    NONE = 0
    FINISHED = 1
    PAUSED = 2
    ERROR = 3
    COOLDOWN = 4
