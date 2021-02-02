'''
icon class
'''
import os
from PySide2.QtGui import QIcon

ICON_FOLDER_PATH = \
    os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icons')


class Icon(QIcon):
    """docstring for Icon"""
    def __init__(self, icon_type='', *args, **kwargs):

        self.icon_path = ''
        self._get_icon_path(icon_type)

        super(Icon, self).__init__(self.icon_path, *args, **kwargs)

    def _get_icon_path(self, icon_type):

        '''
        method to get icon path from icon keyword

        icon: str, icon name
        '''

        self.icon_path = \
            os.path.join(ICON_FOLDER_PATH, '{}.png'.format(icon_type))
