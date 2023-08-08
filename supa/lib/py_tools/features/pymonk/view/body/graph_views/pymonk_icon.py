from qtpy import QtSvg

from supa import resources


class PymonkIcon(QtSvg.QGraphicsSvgItem):
    def __init__(self):
        self.file_path = resources.get_icon_path_from_name('pymonk_yellow')
        super(PymonkIcon, self).__init__(self.file_path)
        self.icon_width = 128
        self.icon_height = 128

        self.icon_offset_x = -2 * self.icon_width
        self.icon_offset_y = -2 * self.icon_height

        self.setPos(self.icon_offset_x, self.icon_offset_y)
        self.setOpacity(.25)
