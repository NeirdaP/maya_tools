from qtpy import QtCore, QtGui
from maya_tools.supa.lib.py_tools.spl import spl_windowUtilities
from maya_tools.supa.lib.py_tools.spl import spl_generalUtilities
from maya_tools.supa.lib.py_tools.spl import parameters

# from spl_window.spl_utilities_lib.spl_windowUtilities import spl_windowUt \
# as wut
# from spl_window.spl_utilities_lib.spl_generalUtilities import spl_generalUt \
# as gut
# from spl_window.spl_utilities_lib.parameters import \
# parameters as var


class spl_copyFileDialog(QtWidgets.QDialog):
    def __init__(self, parent, filepath, poseParts):
        super(spl_copyFileDialog, self).__init__(parent)
        self.parent = parent

        self.wut = spl_windowUtilities.SplWindowUt()
        self.gut = spl_generalUtilities.SplGeneralUt()
        self.var = parameters.Parameters()
        self.filesrc = filepath
        self.poseParts = poseParts
        self.userPose = self.poseParts[1]
        self.namePose = ('_'.join(self.poseParts[2:])).split('.')[0]

        self.w = 300
        self.h = 100
        self.setWindowTitle("Supa Pose Library - Copy File")
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.resize(self.w, self.h)

        layout_1 = QtWidgets.QHBoxLayout()
        layout_2 = QtWidgets.QHBoxLayout()
        self.lbl_warning = QtWidgets.QLabel()

        self.layout_main = QtWidgets.QVBoxLayout(self)

        self.layout_main.addLayout(layout_1)
        self.layout_main.addWidget(self.lbl_warning)
        self.layout_main.addLayout(layout_2)

        self.menu_user = self.wut.create_scrollMenu()
        self.name_pose = QtWidgets.QLineEdit()
        self.menu_user.setMinimumWidth(150)
        layout_1.addWidget(self.menu_user)
        layout_1.addWidget(self.name_pose)

        self.btn_copy = QtWidgets.QPushButton('COPY FILE')
        self.btn_cancel = QtWidgets.QPushButton('CANCEL')
        layout_2.addWidget(self.btn_copy)
        layout_2.addWidget(self.btn_cancel)

        self.update_with_basename()
        self.btn_copy.clicked.connect(
            lambda: self.check_copy_file(do_copy_file=True))
        self.btn_cancel.clicked.connect(self.close)
        self.menu_user.currentIndexChanged.connect(
            lambda: self.check_copy_file(do_copy_file=False))
        self.name_pose.textChanged.connect(
            lambda: self.check_copy_file(do_copy_file=False))
        self.check_copy_file()

    def update_with_basename(self):
        self.fill_user()
        self.fill_name()

    def fill_user(self):
        self.menu_user.clear()
        data = self.gut.read_JSONParameter(self.var.path_usersPrefs(), 'Users')
        if data:
            self.wut.fill_comboBox(
                self.menu_user, '-- Choose User --', data, self.userPose)

    def fill_name(self):
        self.name_pose.setText(self.namePose)

    def check_copy_file(self, do_copy_file=False):
        parts = self.filesrc.split('/')

        extension = '.json'
        new_name = '_'.join(
            [
                self.poseParts[0], self.menu_user.currentText(),
                self.name_pose.text()
            ]
        ) + extension
        new_file = '/'.join(parts[:-1] + [new_name])

        if self.filesrc == new_file or self.menu_user.currentIndex() == 0:
            self.print_label_message(
                '[ERROR] You must choose another user or enter a new pose name'
            )
        else:
            self.print_label_message('')
            if do_copy_file:
                self.copy_files(self.filesrc, new_file)
                self.print_label_message('', only_label=True)
                self.accept()

    def copy_files(self, src_json, dest_json):
        parts_src = src_json.split('.')
        src_pic = '.'.join([parts_src[0], 'jpg'])
        parts_dest = dest_json.split('.')
        dest_pic = '.'.join([parts_dest[0], 'jpg'])

        print('%s File to copy %s' % (self.var.balise_spl(), src_json))
        print('%s Copy to      %s' % (self.var.balise_spl(), dest_json))

        print('%s File to copy %s' % (self.var.balise_spl(), src_pic))
        print('%s Copy to      %s' % (self.var.balise_spl(), dest_pic))
        self.gut.copy_file(src_json, dest_json)
        self.gut.copy_file(src_pic, dest_pic)

    def print_label_message(self, message, only_label=False):
        self.lbl_warning.setText(message)
        if not only_label:
            print('%s %s' % (self.var.balise_spl(), message))
