import getpass
import inspect
import os
import sys


def source_folder():
    filename   = inspect.getsourcefile(lambda: 0)
    filepath   = os.path.dirname(os.path.abspath(filename))
    folderpath = filepath.replace('\\UI_premade\\rigTests', '')
    sys.path.append(os.path.dirname(os.path.abspath(folderpath)))
source_folder()

import maya.cmds as cmds
from PySide import QtGui
import window_utilities.window_utilities
import general_utilities.general_utilities

wut = window_utilities.window_utilities.window_utilities()
gut = general_utilities.general_utilities.general_utilities()

class rigTest_widget(QtGui.QWidget):
    def __init__(self):
        self.charSaved = []
        super(rigTest_widget, self).__init__(parent=None)
        self.layout_main = wut.create_qvbLayoutWParent(20, [10,10,10,20], self)

        self.char_menu   = wut.create_scrollMenu()
        self.lbl_warning = QtGui.QLabel('[Warning]')
        self.lbl_comment = QtGui.QLabel('[Comment]')

        self.txt_warning = QtGui.QTextEdit()
        self.txt_comment = QtGui.QTextEdit()
        self.txt_warning.setAcceptRichText(False)
        self.txt_comment.setAcceptRichText(False)

        self.lbl_charInf = QtGui.QLabel()
        self.btn_save    = QtGui.QPushButton('SAVE')

        self.layout_main.addWidget(self.char_menu)
        self.layout_main.addWidget(self.lbl_warning)
        self.layout_main.addWidget(self.txt_warning)
        self.layout_main.addWidget(self.lbl_comment)
        self.layout_main.addWidget(self.txt_comment)
        self.layout_main.addWidget(self.lbl_charInf)
        self.layout_main.addWidget(self.btn_save)


        self.btn_save.clicked.connect(self.save_data)
        self.char_menu.currentIndexChanged.connect(self.notice_charSaved)
        self.fill_char_menu()

    def find_folderPath(self):
        test_folderpath = ''
        filename = inspect.getsourcefile(lambda: 0)
        filepath = os.path.dirname(os.path.abspath(filename))
        if getpass.getuser() in os.path.dirname(os.path.abspath(filepath)):
            test_folderpath = 'M:/KABARET_PROJECTS/MINUS/SYSTEM/TOOLS/SETUP/PREF_files/_rig_tests'
        else:
            test_folderpath = filepath.replace('SCRIPTS\\python\\utilities_lib\\window_utilities\\UI_premade\\rigTests', 'PREF_files\\_rig_tests')
            print '\n\nfilepath   == ', filepath
            print 'PATH tests == ', test_folderpath, '\n'
        return test_folderpath

    def fill_char_menu(self):
        folderpath = self.find_folderPath()
        allFolders = gut.get_folders(folderpath)
        wut.fill_comboBox(self.char_menu, allFolders, 0)

    def notice_charSaved(self, addChar=''):
        if addChar and not addChar in self.charSaved:
            self.charSaved.append(addChar)

        if self.char_menu.currentText() in self.charSaved:
            self.lbl_charInf.setText(self.char_menu.currentText() + '  was already saved')

    def save_data(self):
        data_warning = self.txt_warning.toPlainText()
        data_comment = self.txt_comment.toPlainText()
        folderpath   = self.find_folderPath() + '/' + self.char_menu.currentText()
        addCharSaved = 0

        latest_html  = max( gut.get_allFiles(folderpath, 'html') , key = os.path.getctime)
        if not latest_html:
            cmds.error('No rigTest file found for "' + self.char_menu.currentText() + '". You must first pass a rigTest to be able to add warnings and/or commentary about the asset!')

        filename     = (latest_html.split('.')[0]).split('\\')[-1]

        if data_warning:
            file_warning = folderpath + '/' + filename + '_warning.txt'
            self.write_file(mode=self.lbl_warning.text(), data=data_warning, filepath=file_warning)
            addCharSaved = 1
        if data_comment:
            file_comment = folderpath + '/' + filename + '_comment.txt'
            self.write_file(mode=self.lbl_comment.text(), data=data_comment, filepath=file_comment)
            addCharSaved = 1

        if addCharSaved:
            self.notice_charSaved(addChar=self.char_menu.currentText())

    def write_file(self, mode='', data='', filepath=''):
        asset    = self.char_menu.currentText()

        print 'Writing data ', mode, '...'
        print asset

        with open(filepath, 'w') as fileF:
            fileF.write(asset.encode('utf8') + '\n\n')
            fileF.write(mode.encode('utf8') + '\n\n')
            fileF.write(data.encode('utf8') + '\n')
            # fileF.close()
        print '>> Saved file to ', filepath
