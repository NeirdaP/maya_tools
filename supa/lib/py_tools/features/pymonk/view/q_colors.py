from enum import Enum

from qtpy.QtGui import QColor


class QColors:
    YELLOW = QColor('yellow')
    BLUE = QColor('blue')
    GREEN = QColor('green')
    RED = QColor('red')
    ORANGE = QColor('orange')


class LogColor(Enum):
    DEBUG = QColor('gray')
    INFO = QColor('lime')
    WARNING = QColor('yellow')
    ERROR = QColor('orange')
    CRITICAL = QColor('darkred')
    DEFAULT = QColor('black')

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