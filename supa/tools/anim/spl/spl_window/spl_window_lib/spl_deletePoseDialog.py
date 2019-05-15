from PySide import QtCore, QtGui

from spl_window.spl_utilities_lib.spl_generalUtilities import spl_generalUt       as gen
from spl_window.spl_utilities_lib.spl_globalVariables  import spl_globalVariables as var


class spl_deletePoseDialog(QtGui.QDialog):
    def __init__(self, parent, pose, filePath):
        self.parent   = parent
        self.pose     = pose
        self.filePath = filePath

        super(spl_deletePoseDialog, self).__init__(parent)
        self.setWindowTitle("Supa Pose Library - Confirm Delete File")
        self.setModal(True)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.setFixedSize(300, 100)
        self.setWindowFlags(QtCore.Qt.Tool)

        mainLayout = QtGui.QVBoxLayout()

        confirmLbl = QtGui.QLabel('Do you want to delete this file ?\n' + self.pose)
        confirmLbl.setAlignment(QtCore.Qt.AlignCenter)

        buttonLyt = QtGui.QHBoxLayout()
        confBtn = QtGui.QPushButton('Confirm')
        cancelBtn = QtGui.QPushButton('CANCEL')
        buttonLyt.addWidget(confBtn)
        buttonLyt.addWidget(cancelBtn)

        mainLayout.addWidget(confirmLbl)
        mainLayout.addLayout(buttonLyt)

        self.setLayout(mainLayout)

        ## Commands
        confBtn.connect(confBtn, QtCore.SIGNAL("clicked()"), lambda: self.deleteFile())
        cancelBtn.connect(cancelBtn, QtCore.SIGNAL("clicked()"), lambda: self.accept())

    def deleteFile(self):
        print '%s Deleted files:' % (var().balise_spl(),)
        for extention in ['.json', '.png']:
            file = self.filePath + extention
            gen().delete_file(file)
            print '%s       %s' % (var().balise_spl(), file)
        self.accept()