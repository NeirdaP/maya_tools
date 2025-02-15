from enum import Enum

from qtpy.QtCore import Qt
from qtpy.QtGui import QColor


class BaseQColor:
    BLACK = QColor(Qt.black)
    GRAY = QColor(Qt.gray)
    WHITE = QColor(Qt.white)
    BLUE = QColor(Qt.blue)
    GREEN = QColor(Qt.green)
    DARK_GREEN = QColor(Qt.darkGreen)
    YELLOW = QColor(Qt.yellow)
    DARK_YELLOW = QColor(Qt.darkYellow)
    RED = QColor(Qt.red)
    DARK_RED = QColor('darkred')
    ORANGE = QColor('orange')
    LIME = QColor('lime')


class NiceQColor:
    # Custom UI-friendly color palette
    YELLOW = QColor(244, 208, 63)   #F4D03F - "Soft Yellow"
    BLUE = QColor(52, 152, 219)  #3498DB - "Cool Blue"
    GREEN = QColor(46, 204, 113)  # #2ECC71 - "Modern Green"
    RED = QColor(211, 84, 84)  #D35454 - "Warm UI Red"
    ORANGE = QColor(230, 126, 34)  #E67E22 - "Reddish Orange"


class LogColor(Enum):
    DEBUG = BaseQColor.GRAY
    INFO = BaseQColor.LIME
    WARNING = BaseQColor.YELLOW
    ERROR = BaseQColor.ORANGE
    CRITICAL = BaseQColor.DARK_RED
    DEFAULT = BaseQColor.BLACK

    @classmethod
    def from_level(cls, level: str) -> QColor:
        """
        Return the QColor associated with the given level, or DEFAULT if the
        level is invalid.
        """
        try:
            return cls[level].value
        except KeyError:
            return cls.DEFAULT.value
