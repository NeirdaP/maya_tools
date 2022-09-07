import os
import json

from qtpy import QtCore, QtGui, QtWidgets

from stl_window_lib.stl_generalUtilities import stl_generalUtilities as gut


class stl_textEdit(QtWidgets.QWidget):
    def __init__(self, *args):
        self.path = args[0]
        self.filepath = str(self.path) + '/stl_files_lib/text/text_library.json'

        super(stl_textEdit, self).__init__()
        self.setWindowFlags(QtCore.Qt.Tool)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.width, self.height = 300, 160
        self.setMinimumSize(self.width, self.height)
        self.resize(self.width, self.height)

        self.layout_main = QtGui.QVBoxLayout()
        self.layout_main.setContentsMargins(5,0,5,5)
        self.layout_main.setSpacing(10)

        self.text_enter  = QtWidgets.QTextEdit()
        self.text_enter.setMinimumHeight(self.height - 40)
        self.font        = QtGui.QFont()
        self.font.setPixelSize(14)
        self.text_enter.setFont(self.font)

        self.layout_btn  = QtGui.QHBoxLayout()
        self.layout_btn.setSpacing(20)
        self.menu        = self.create_comboBox()
        self.menu.setFixedWidth((self.width)/2-20)
        self.btn_confirm = QtGui.QPushButton('Confirm')
        self.layout_btn.addWidget(self.menu)
        self.layout_btn.addWidget(self.btn_confirm)

        self.layout_main.addWidget(self.text_enter)
        self.layout_main.addLayout(self.layout_btn)

        self.setLayout(self.layout_main)

        self.btn_confirm.clicked.connect(self.modify_data)


    def return_text(self, emot_asked):
        text = str(self.text_enter.toPlainText())
        emot = self.get_emot()

        if emot == emot_asked:
            if not text:
                print('Write something !')
            else:
                print('Added to ' + emot_asked.upper() + ' quotes :\n', text)
            return text
        else:
            return ''

    def create_comboBox(self):
        menu = QtWidgets.QComboBox()
        menu.setEditable(True)
        menu.lineEdit().setReadOnly(True)
        menu.lineEdit().setAlignment(QtCore.Qt.AlignCenter)

        menu.addItem('HAPPY')
        menu.addItem('SAD')
        return menu

    def get_emot(self):
        return self.menu.currentText().lower()

    def add_text(self, list_ori, emot):
        text = self.return_text(emot)
        if text and not text in list_ori:
            list_ori.append(text)
        return list_ori

    def modify_data(self):
        if os.path.isfile(self.filepath):
            data = gut().read_JsonText(self.filepath)
        else:
            gut().write_JsonText(self.default_values(), self.filepath)
            data = gut().read_JsonText(self.filepath)

        data_sad   = data['sad']
        data_happy = data['happy']
        add_sad    = self.add_text(data_sad, 'sad')
        add_happy  = self.add_text(data_happy, 'happy')

        data_new = {'sad':add_sad, 'happy':add_happy}

        gut().write_JsonText(data_new, self.filepath)

        self.text_enter.clear()

    def default_values(self):
        return {'sad': [], 'happy':[]}

    def define_pathText(self):
        return self.filepath
