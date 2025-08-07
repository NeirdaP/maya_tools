'''
'''

from PySide2.QtWidgets import QFileDialog

class FileDialog(QFileDialog):

    """
    docstring for FileDialog
    """
    def __init__(self, action='save'):
        super(FileDialog, self).__init__()

        self.action = action

        if self.action == 'save':

            self._show_save_dialog()

        elif self.action == 'load':

            self._show_open_dialog()

        def _show_save_dialog():

            self.getSaveFileName(caption='Select output file')

        def _show_open_dialog():

            self.getOpenFileName(caption='Select output file')
