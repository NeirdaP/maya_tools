import os
from . import text_field
from . import button
from PySide2.QtWidgets import QFileDialog
from PySide2.QtWidgets import QWidget
from PySide2.QtWidgets import QVBoxLayout
from PySide2.QtGui import QPalette
from PySide2.QtGui import QIcon
from PySide2.QtGui import QPixmap
from PySide2.QtCore import QObject
from PySide2.QtCore import SIGNAL
from PySide2.QtCore import QSize

ICONS_FOLDER = r'E:\Work\scripts\rbLib\UI\icons/'
class SaveFile(QWidget):
    def __init__(self):
        super(SaveFile, self).__init__()
        
        self.box_layout = QVBoxLayout()

        self.setLayout(self.box_layout)

        self.folder_button = button.Button(icon='folder', icon_size=100)
        
        self.folder_button.clicked.connect(self.openFileDialog)
        
        self.text_field = text_field.TextField(file=True)
       
        self.print_button = QPushButton('Save')
        
        
        self.box_layout.addWidget(self.folder_button)
        self.box_layout.addWidget(self.text_field)
        self.box_layout.addWidget(self.print_button)
            
        
    def saveFileDialog(self):

        fileName, filter = QFileDialog.getSaveFileName(parent=self, caption='Select output file', dir='.', filter='Weight Files (*.wts)')
        
        if fileName:
            self.lineEdit.setText(fileName)

    def openFileDialog(self):

        file_name, filter = QFileDialog.getOpenFileName(parent=self, caption='Select output file', dir='.', filter='Weight Files (*.wts)')
        
        if file_name:
            self.text_field.setText(file_name)

        
       


    
    