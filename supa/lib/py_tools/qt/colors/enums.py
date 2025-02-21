from enum import Enum

from qtpy.QtCore import Qt
from qtpy.QtGui import QColor

from smks_core.src.colors.enums import RGBColor


class BaseQColor:
    BLACK = QColor(Qt.black)
    GRAY = QColor(Qt.gray)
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


class LogQColor(Enum):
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


class StyleColor:
    MAYA_WINDOW = QColor(*RGBColor.MAYA_WINDOW.value)
    MAYA_WINDOW_TEXT = QColor(*RGBColor.MAYA_WINDOW_TEXT.value)
    MAYA_BASE = QColor(*RGBColor.MAYA_BASE.value)
    MAYA_ALTERNATE_BASE = QColor(*RGBColor.MAYA_ALTERNATE_BASE.value)
    MAYA_TEXT = QColor(*RGBColor.MAYA_TEXT.value)
    MAYA_BUTTON = QColor(*RGBColor.MAYA_BUTTON.value)
    MAYA_BUTTON_TEXT = QColor(*RGBColor.MAYA_BUTTON_TEXT.value)
    MAYA_HIGHLIGHT = QColor(*RGBColor.MAYA_HIGHLIGHT.value)
    MAYA_HIGHLIGHTED_TEXT = QColor(*RGBColor.MAYA_HIGHLIGHTED_TEXT.value)


    DARK_GREY = QColor(*RGBColor.DARK_GREY.value)
    YELLOW = QColor(*RGBColor.YELLOW.value)
    LIGHT_YELLOW = QColor(*RGBColor.LIGHT_YELLOW.value)
    GREEN = QColor(*RGBColor.GREEN.value)
    BLUE = QColor(*RGBColor.BLUE.value)
    LIGHT_BLUE = QColor(*RGBColor.LIGHT_BLUE.value)
    RED = QColor(*RGBColor.RED.value)
    ORANGE = QColor(*RGBColor.ORANGE.value)


class NiceQColor:
    # Custom UI-friendly color palette
    YELLOW = QColor(*RGBColor.SOFT_YELLOW.value)
    BLUE = QColor(*RGBColor.COOL_BLUE.value)
    GREEN = QColor(*RGBColor.MODERN_GREEN.value)
    RED = QColor(*RGBColor.WARM_RED.value)
    ORANGE = QColor(*RGBColor.REDDISH_ORANGE.value)
