'''
classes to generate text fields from Qt
'''

import os

from PySide2.QtWidgets import QLineEdit


class TextField(QLineEdit):

    def __init__(self, file=False):

        super(TextField, self).__init__()

        if file:

            self.textChanged.connect(self.check_path)

    def check_path(self):

        if os.path.exists(self.text()):

            self.setStyleSheet("background-color: rgb(0, 150, 0);")

        else:

            self.setStyleSheet("background-color: rgb(150, 0, 0);")
