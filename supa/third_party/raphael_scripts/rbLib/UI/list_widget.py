'''
derived class from Qt
'''
from PySide2.QtWidgets import QListWidget

class ListWidget(QListWidget):

    """derived class from QListWidget"""

    def __init__(self, rgb=(50, 50, 50), color_name=''):
        super(ListWidget, self).__init__()

        if not color_name:

            self.setStyleSheet("background-color: rgb{}".format(rgb))
