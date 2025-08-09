from qtpy import QtCore, QtGui
import os
# import sys

from maya_tools.supa.lib.py_tools.spl import spl_windowUtilities
from maya_tools.supa.lib.py_tools.spl import spl_generalUtilities
from maya_tools.supa.lib.py_tools.spl import spl_mayaUtilities
from maya_tools.supa.lib.py_tools.spl import parameters
from maya_tools.supa.lib.py_tools.spl import spl_anim
from maya_tools.supa.lib.py_tools.cgirard_utilities import snapshot_dialog
import supa.lib.py_tools.debug_lib as dg

# from spl_window.spl_utilities_lib.spl_windowUtilities \
# import spl_windowUt        as wut
# from spl_window.spl_utilities_lib.spl_generalUtilities \
# import spl_generalUt       as gut
# from spl_window.spl_utilities_lib.spl_mayaUtilities \
# import spl_mayaUt          as mut
# from spl_window.spl_utilities_lib.parameters \
# import parameters as var
# from spl_window.spl_commands_lib.spl_anim import spl_anim


# def import_commands():
#     this_path = os.path.dirname(__file__)
#     toReplace = '%s\spl_window\spl_window_lib' % (var().spl_name,)
#     path_snap = this_path.replace(toReplace, '')
#     if not path_snap in sys.path:
#         sys.path.append(path_snap)
# import_commands()

# import utilities_lib.window_utilities.UI_premade.snapshot_dialog as \
# snapshot_dialog
# reload(spl_windowUtilities)
# reload(spl_generalUtilities)
# reload(spl_mayaUtilities)
# reload(parameters)
# reload(spl_anim)
# reload(snapshot_dialog)
# reload(dg)


# CHOOSE PROJECTS ROOT
class SplPoseDialog(QtWidgets.QDialog):
    def __init__(self, *args):
        self.args = args
        self.parent_main = self.args[0]
        self.parent = self.args[1]
        self.actionPose = self.args[2]
        self.modePose = self.args[3]
        self.all_projs = self.args[4]
        self.all_users = self.args[5]
        self.labels = self.labelNames()

        super(SplPoseDialog, self).__init__(self.parent)

        self.debug = 1

        self.wut = spl_windowUtilities.SplWindowUt()
        self.var = parameters.Parameters()
        self.gut = spl_generalUtilities.SplGeneralUt()
        self.mut = spl_mayaUtilities.SplMayaUt()

        self.icon = QtGui.QIcon()
        self.setWindowTitle(self.labels[0])
        self.setFixedSize(420, 250)

        # Widgets
        self.btn_snap = QtWidgets.QPushButton()
        self.menu_projs = self.wut.create_scrollMenu()
        self.menu_projs.setFixedWidth(120)
        self.users_menu = self.wut.create_scrollMenu()
        self.users_menu.setFixedWidth(120)
        self.assets_menu = self.wut.create_scrollMenu()
        self.assets_menu.setFixedWidth(120)
        self.charName = QtWidgets.QLabel()
        self.poseName = QtWidgets.QLineEdit()

        self.wid_anim = QtWidgets.QWidget()
        layout_anim = QtWidgets.QVBoxLayout()
        self.wid_anim.setLayout(layout_anim)
        self.rBtn_timeLine = QtGui.QRadioButton('Timeline')
        self.rBtn_timeLine.setChecked(True)
        layout_custom_anim = QtWidgets.QHBoxLayout()
        self.rBtn_custom = QtGui.QRadioButton('Custom')
        self.line_start = QtWidgets.QLineEdit()
        self.line_end = QtWidgets.QLineEdit()
        layout_custom_anim.addWidget(self.rBtn_custom)
        layout_custom_anim.addWidget(self.line_start)
        layout_custom_anim.addWidget(self.line_end)
        layout_anim.addWidget(self.rBtn_timeLine)
        layout_anim.addLayout(layout_custom_anim)
        if not self.modePose == 'ANIM':
            self.wid_anim.setVisible(False)
        self.set_timeCustom_checked()
        self.rBtn_timeLine.toggled.connect(self.set_timeCustom_checked)
        self.rBtn_custom.toggled.connect(self.set_timeCustom_checked)
        # Layouts
        self.mainLayout = QtWidgets.QHBoxLayout()
        self.leftLayout = self.leftLayout()
        self.rightLayout = self.rightLayout()

        self.mainLayout.addWidget(self.leftLayout)
        self.mainLayout.addWidget(self.rightLayout)

        self.setLayout(self.mainLayout)

    # Close if nothing is selected
    def close_ifNeeded(self):
        pass

    # LABELS
    def labelNames(self):
        labels = []
        # 0: WindowTitle, 1: ConfirmBtnLabel, 2: currentPoseNameLabel
        if self.actionPose == 'Create':
            labels = [
                'Supa Pose Library - Create Pose', 'Create', 'Write Pose Name']
        elif self.actionPose == 'Modify':
            labels = [
                'Supa Pose Library - Modify Pose', 'ReWrite', 'Pose Name']
        return labels

    # LEFT LAYOUT
    def leftLayout(self):
        debug = self.debug
        leftWidget = QtWidgets.QWidget()
        leftLayout = self.wut.create_QVBLayoutTop(leftWidget, 160, 5)
        leftWidget.setFixedSize(160, 195)

        self.btn_snap.setFixedSize(150, 150)
        icon_path = self.var.get_default_icon_file_path()
        dg.dPrint(2, debug, 'icon_path: {}'.format(icon_path))
        self.icon.addPixmap(QtGui.QPixmap(icon_path))
        self.btn_snap.setIcon(self.icon)
        self.btn_snap.setIconSize(QtCore.QSize(150, 150))

        snapText = QtWidgets.QLabel('Take Snapshot')
        snapText.setAlignment(QtCore.Qt.AlignCenter)

        leftLayout.addWidget(self.btn_snap)
        leftLayout.addWidget(snapText)

        # Commands
        self.btn_snap.clicked.connect(self.takeSnapshot)

        return leftWidget

    def takeSnapshot(self):
        snap = snapshot_dialog.SnapshotDialog(self)
        result = snap.exec_()
        if result == snap.Accepted:
            newPic = snap.getCropPic()
            if newPic is not None:
                self.resizeNewPic(newPic, self.btn_snap)
        snap.deleteLater()

    def resizeNewPic(self, newPic, button):
        newPix = newPic.scaled(150, 150)
        newIcon = QtGui.QIcon(newPix)
        self.icon = newIcon
        button.setIcon(self.icon)

    # RIGHT LAYOUT
    def rightLayout(self):
        rightWidget = QtWidgets.QWidget()
        rightLayout = self.wut.create_QVBLayoutTop(rightWidget, 200, 15)

        poseNameWid = QtWidgets.QWidget()
        poseNameLyt = self.wut.create_QVBLayoutTop(poseNameWid, 180, 8)
        poseNameWid.setFixedHeight(140)

        projectProjLyt = QtWidgets.QHBoxLayout()
        projectProjLyt.addWidget(QtWidgets.QLabel('PROJECT'))
        projectProjLyt.addWidget(self.menu_projs)

        projectUserLyt = QtWidgets.QHBoxLayout()
        projectUserLyt.addWidget(QtWidgets.QLabel('USER'))
        projectUserLyt.addWidget(self.users_menu)

        projectCharLyt = QtWidgets.QHBoxLayout()
        projectCharLyt.addWidget(QtWidgets.QLabel('CHAR'))
        projectCharLyt.addWidget(self.assets_menu)

        createText = QtWidgets.QLabel(self.labels[2])
        createText.setAlignment(QtCore.Qt.AlignCenter)

        charName_lyt = QtWidgets.QHBoxLayout()
        self.poseName.setAlignment(QtCore.Qt.AlignCenter)
        charName_lyt.addWidget(self.charName)
        charName_lyt.addWidget(self.poseName)

        poseNameLyt.addLayout(projectProjLyt)
        poseNameLyt.addLayout(projectUserLyt)
        poseNameLyt.addLayout(projectCharLyt)
        poseNameLyt.addWidget(createText)
        poseNameLyt.addLayout(charName_lyt)

        confirmLyt = QtWidgets.QHBoxLayout()
        confirmLyt.setSpacing(20)
        confirmBtn = QtWidgets.QPushButton(self.labels[1])
        cancelBtn = QtWidgets.QPushButton('Cancel')
        confirmLyt.addWidget(confirmBtn)
        confirmLyt.addWidget(cancelBtn)

        rightLayout.addWidget(poseNameWid)
        rightLayout.addWidget(self.wid_anim)
        rightLayout.addLayout(confirmLyt)

        # Commands
        self.fillCharMenu()
        confirmBtn.clicked.connect(lambda: self.confirmCreate(self.poseName))
        cancelBtn.clicked.connect(self.close)
        self.menu_projs.currentIndexChanged.connect(self.fill_assets_menu)
        self.assets_menu.currentIndexChanged.connect(self.fill_char_name)
        self.fill_assets_menu()
        return rightWidget

    # set_rBtn_Checked
    def set_timeCustom_checked(self):
        state = self.rBtn_custom.isChecked()
        value = False
        if state:
            value = True
        self.line_start.setEnabled(value)
        self.line_end.setEnabled(value)

    def get_timeCustom(self):
        timeline = []
        state = self.rBtn_custom.isChecked()
        if state:
            start = float(self.line_start.text())
            end = float(self.line_end.text())
            timeline = [start, end]
        else:
            timeline = self.mut.get_timeline()
        return timeline

    def get_timeFromFile(self, filePath):
        timeline = self.gut.read_JSONParameter(filePath, 'timeline')
        return timeline

    def get_all_chars(self):
        # current_project = self.menu_projs.currentText()
        project = self.parent.projects_menu.currentText()
        project_data_file_path = self.var.get_project_data_file_path(project)
        chars = []
        try:
            chars = self.gut.read_JSONParameter(
                project_data_file_path, 'characters')
        except Exception as e:
            print((
                "Couldn't read json file '{}' because: {}"
                .format(project_data_file_path, e)))

        return chars

    def fill_assets_menu(self):
        if self.actionPose == 'Create':
            chars = self.get_all_chars()
            self.wut.fill_comboBox(self.assets_menu, 'None', chars, 'None')
            self.fill_char_name()

    def fill_char_name(self):
        name = self.assets_menu.currentText()

        # actual_name = self.poseName.text()
        self.poseName.text()

        fill_with = '%s_' % (name,)
        self.charName.setText(fill_with)

    # Fill CHAR MENU
    def fillCharMenu(self):
        if self.actionPose == 'Create':
            proj_actual = self.parent.projects_menu.currentText()
            user_actual = self.parent.users_menu.currentText()

            self.wut.fill_comboBox(
                self.menu_projs, '--  Choose  --', self.all_projs, proj_actual)
            self.wut.fill_comboBox(
                self.users_menu, '', self.all_users, user_actual)
        elif self.actionPose == 'Modify':
            self.wut.fill_comboBox(
                self.menu_projs, '', self.all_projs, self.all_projs[0])
            self.wut.fill_comboBox(
                self.users_menu, '', self.all_users, self.all_users[0])

            # Set Text
            fileName = self.args[-1]
            rawName = fileName.split('.')[0]
            parts = rawName.split('_')
            poseName = '_'.join(parts[2:])
            self.poseName.setText(poseName)
            self.poseName.setReadOnly(True)

            # Set Picture
            folderPath = os.path.join(
                self.var.path_mainFolder(),
                self.all_projs[0],
                parts[0]
            )
            filePath = os.path.join(folderPath, fileName)
            picPath = filePath.replace('json', 'jpg')
            self.wut.add_iconToBtn(self.btn_snap, picPath)
            self.icon = self.btn_snap.icon()

            if self.modePose == 'ANIM':
                self.rBtn_custom.setChecked(True)
                self.set_timeCustom_checked()
                timeline = self.get_timeFromFile(filePath)
                self.line_start.setText(str(timeline[0]))
                self.line_end.setText(str(timeline[1]))

    # -------------------------------------------------------------------------
    def confirmCreate(self, poseName):
        if self.menu_projs.currentIndex() == 0 and self.actionPose == 'Create':
            self.wut.createWinError(self, 'You must choose a character.')
        else:
            parameters = self.writePoseParameter(poseName)

            if parameters:
                # new_poseName = '%s%s' % (self.charName.text(), poseName.text())

                # folderPath = (
                #     '%s/%s/%s'
                #     % (
                #         self.var.path_mainFolder(), self.menu_projs.currentText(),
                #         self.modePose
                #     )
                # )
                # filePath = (
                #     '%s/%s_%s_%s'
                #     % (
                #         folderPath,
                #         self.modePose,
                #         self.users_menu.currentText(),
                #         new_poseName)
                # )
                project = self.menu_projs.currentText()
                mode = self.modePose
                user = self.parent.users_menu.currentText()
                character = self.assets_menu.currentText()
                user_input = self.poseName.text()
                save_path = self.var.get_save_path(
                    project, mode, user, character, user_input)
                spl_dial = SplPoseConfirmDialog(
                    self.parent_main, self, self.actionPose, save_path,
                    self.icon)

                spl_dial.set_mode(mode)
                spl_dial.set_save_path(save_path)

                if self.modePose == 'Anim':
                    spl_dial.set_timeline(self.get_timeCustom())
                spl_dial.show()

    def writePoseParameter(self, poseName):
        pose = poseName.text()
        if not pose:
            self.wut.createWinError(self, 'You must enter a name.')
            return False
        else:
            fullName = pose
            return [self.menu_projs.currentText(), fullName]


class SplPoseConfirmDialog(QtWidgets.QDialog):
    def __init__(self, *args):
        if not args:
            raise RuntimeError("Expected arguments, got {}".format(args))

        if len(args) != 5:
            raise RuntimeError(
                "Expected 5 arguments, got: {}".format(len(args)))

        self.parent_main = args[0]
        self.parent = args[1]
        self.actionPose = args[2]
        self.filePath = args[3]
        self.icon = args[4]

        self.labels = self.labelNames()

        self.var = parameters.Parameters()

        super(SplPoseConfirmDialog, self).__init__(self.parent)

        self.save_path = None
        self.mode = None

        self.setWindowTitle(self.labels[0])
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.setWindowFlags(QtCore.Qt.Tool)
        self.setFixedSize(300, 100)

        mainLayout = QtWidgets.QVBoxLayout()

        confirmLbl = QtWidgets.QLabel(self.labels[1])
        confirmLbl.setAlignment(QtCore.Qt.AlignCenter)

        buttonLyt = QtWidgets.QHBoxLayout()
        confBtn = QtWidgets.QPushButton('Confirm')
        cancelBtn = QtWidgets.QPushButton('CANCEL')
        buttonLyt.addWidget(confBtn)
        buttonLyt.addWidget(cancelBtn)

        mainLayout.addWidget(confirmLbl)
        mainLayout.addLayout(buttonLyt)

        self.setLayout(mainLayout)

        ###
        confBtn.clicked.connect(self.writePose)
        cancelBtn.clicked.connect(self.close)

    def set_save_path(self, save_path):
        self.save_path = save_path

    def set_mode(self, mode):
        self.mode = mode

    def labelNames(self):
        labels = []
        # 1: WindowTitle, 2: ConfirmBtnLabel
        if self.actionPose == 'Create':
            labels = [
                'SPL - Confirm Pose Creation',
                'Do you want to create this pose ?']
        elif self.actionPose == 'Modify':
            labels = [
                'SPL - Confirm Pose Modifications',
                'Do you want to modify this pose ?']
        return labels

    def set_timeline(self, timeline):
        self.timeline = timeline

    def get_timeline(self):
        return self.timeline

    def writePose(self):
        # fullName = self.filePath.split('/')[-1]
        # partsFile = fullName.split('_')
        # modePose = partsFile[0]
        # project =
        # mode =
        # user =
        # character =
        # user_input =

        # save_path = self.var.get_save_path(
        #     project, mode, user, character, user_input)

        # jsonFile = self.filePath + '.json'
        # picFile = self.filePath + '.jpg'

        json_file_path = '{}.json'.format(self.save_path)
        jpg_file_path = '{}.jpg'.format(self.save_path)
        pixM = self.icon.pixmap(150, 150)

        if self.actionPose == 'Create':
            print('{} Create Pose  "{}"'.format(
                self.var.balise_spl(), self.save_path))
        elif self.actionPose == 'Modify':
            print('{} Modify Pose  "{}"'.format(
                self.var.balise_spl(), self.save_path))
        print('{}       {}'.format(self.var.balise_spl(), json_file_path))
        print('{}       {}'.format(self.var.balise_spl(), jpg_file_path))

        if self.mode == 'Posing':
            spl_anim.SplAnim().export_static(json_file_path)
        elif self.mode == 'Anim':
            spl_anim.SplAnim().export_anim(
                json_file_path, timeline=self.get_timeline())

        pixM.save(jpg_file_path)

        self.close()
        self.parent.accept()
