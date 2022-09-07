from qtpy import QtCore, QtWidgets

from ..spl_utilities_lib.spl_generalUtilities import spl_generalUt       as gen
from supa.tools.anim.spl.spl_globals import spl_globalVariables as var


class spl_deletePoseDialog(QtWidgets.QDialog):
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

        mainLayout = QtWidgets.QVBoxLayout()

        confirmLbl = QtWidgets.QLabel('Do you want to delete this file ?\n' + self.pose)
        confirmLbl.setAlignment(QtCore.Qt.AlignCenter)

        buttonLyt = QtWidgets.QHBoxLayout()
        confBtn = QtWidgets.QPushButton('Confirm')
        cancelBtn = QtWidgets.QPushButton('CANCEL')
        buttonLyt.addWidget(confBtn)
        buttonLyt.addWidget(cancelBtn)

        mainLayout.addWidget(confirmLbl)
        mainLayout.addLayout(buttonLyt)

        self.setLayout(mainLayout)

        ## Commands
        confBtn.connect(confBtn, QtCore.SIGNAL("clicked()"), lambda: self.deleteFile())
        cancelBtn.connect(cancelBtn, QtCore.SIGNAL("clicked()"), lambda: self.accept())

    def deleteFile(self):
        print('%s Deleted files:' % (var().balise_spl(),))
        for extention in ['.json', '.png']:
            file = self.filePath + extention
            gen().delete_file(file)
            print('%s       %s' % (var().balise_spl(), file))
        self.accept()