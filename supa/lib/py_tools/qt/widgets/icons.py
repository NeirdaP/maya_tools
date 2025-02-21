from PySide2.QtCore import Qt
from PySide2.QtGui import QIcon, QColor, QPixmap

from smks_core.src.logging import LOGGER
from supa.resources import get_icon_path_from_name, MissingResourceError


class SmartIcon(QIcon):
    """Smart Icon."""
    @staticmethod
    def get_icon_path(icon_name):
        """Get Icon File Path from given Name."""
        assert icon_name, f'Expected an icon name, got: {icon_name}.'
        if icon_name[0] == '_':
            icon_name = icon_name[1:]
        icon_path = get_icon_path_from_name(icon_name)
        return icon_path

    def set_color(self, q_color=None, color_name=None):
        pixmap = self.base_pixmap
        mask = pixmap.createMaskFromColor(QColor('transparent'), Qt.MaskInColor)

        if q_color is None:
            q_color = QColor(color_name)

        pixmap.fill(q_color)
        pixmap.setMask(mask)
        self.swap(QIcon(pixmap))

    def __init__(self, icon_name, color=None, parent=None):
        """Constructor."""
        try:
            self.base_pixmap = QPixmap(self.get_icon_path(icon_name))
            if not isinstance(icon_name, str):
                raise TypeError(f'Expected an icon_name of type str, '
                                f'got {type(icon_name)}.')
            path = self.get_icon_path(icon_name)
        except MissingResourceError:
            LOGGER.warning(f'Missing resource: {icon_name}')
            self.base_pixmap = None
            path = None

        super().__init__(path, parent=parent)
        if color and self.base_pixmap:
            self.set_color(color_name=color)
