from PySide import QtCore, QtGui
import os, sys
from spl_window.spl_utilities_lib.spl_windowUtilities      import spl_windowUt        as wut
from spl_window.spl_utilities_lib.spl_generalUtilities     import spl_generalUt       as gut
from spl_window.spl_utilities_lib.spl_mayaUtilities        import spl_mayaUt          as mut
from spl_window.spl_utilities_lib.spl_globalVariables      import spl_globalVariables as var
from spl_window.spl_commands_lib.spl_anim import spl_anim

def import_commands():
    this_path = os.path.dirname(__file__)
    toReplace = '%s\spl_window\spl_window_lib' % (var().spl_name,)
    path_snap = this_path.replace(toReplace, '')
    if not path_snap in sys.path:
        sys.path.append(path_snap)
import_commands()

import utilities_lib.window_utilities.UI_premade.snapshot_dialog as snapshot_dialog
reload(snapshot_dialog)

## CHOOSE PROJECTS ROOT
class spl_poseDialog(QtGui.QDialog):
    def __init__(self, *args):
        self.args       = args
        self.parent_main= self.args[0]
        self.parent     = self.args[1]
        self.actionPose = self.args[2]
        self.modePose   = self.args[3]
        self.all_projs  = self.args[4]
        self.all_users  = self.args[5]
        self.labels     = self.labelNames()


        super(spl_poseDialog, self).__init__(self.parent)
        self.icon        = QtGui.QIcon()
        self.setWindowTitle(self.labels[0])
        self.setFixedSize(420, 250)

        # Widgets
        self.btn_snap    = QtGui.QPushButton()
        self.menu_projs  = wut().create_scrollMenu()
        self.menu_projs.setFixedWidth(120)
        self.menu_users  = wut().create_scrollMenu()
        self.menu_users.setFixedWidth(120)
        self.menu_chars = wut().create_scrollMenu()
        self.menu_chars.setFixedWidth(120)
        self.charName    = QtGui.QLabel()
        self.poseName    = QtGui.QLineEdit()

        self.wid_anim      = QtGui.QWidget()
        layout_anim   = QtGui.QVBoxLayout()
        self.wid_anim.setLayout(layout_anim)
        self.rBtn_timeLine = QtGui.QRadioButton('Timeline')
        self.rBtn_timeLine.setChecked(True)
        layout_custom_anim = QtGui.QHBoxLayout()
        self.rBtn_custom   = QtGui.QRadioButton('Custom')
        self.line_start    = QtGui.QLineEdit()
        self.line_end      = QtGui.QLineEdit()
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
        self.mainLayout  = QtGui.QHBoxLayout()
        self.leftLayout  = self.leftLayout()
        self.rightLayout = self.rightLayout()


        self.mainLayout.addWidget(self.leftLayout)
        self.mainLayout.addWidget(self.rightLayout)

        self.setLayout(self.mainLayout)


    ## -------------------------------------------------------------------------
    ## -------------------------------------------------------------------------
    ## Close if nothing is selected
    def close_ifNeeded(self):
        pass

    ## LABELS
    def labelNames(self):
        labels = []
        # 0: WindowTitle, 1: ConfirmBtnLabel, 2: currentPoseNameLabel
        if   self.actionPose == 'Create':
            labels = ['Supa Pose Library - Create Pose', 'Create', 'Write Pose Name']
        elif self.actionPose == 'Modify':
            labels = ['Supa Pose Library - Modify Pose', 'ReWrite', 'Pose Name']
        return labels

    ## -------------------------------------------------------------------------
    ## -------------------------------------------------------------------------
    ## LEFT LAYOUT
    def leftLayout(self):
        leftWidget = QtGui.QWidget()
        leftLayout = wut().create_QVBLayoutTop(leftWidget, 160, 5)
        leftWidget.setFixedSize(160, 195)

        self.btn_snap.setFixedSize(150, 150)
        iconPath    = var().path_charDefaultIcon()
        self.icon.addPixmap(QtGui.QPixmap(iconPath))
        self.btn_snap.setIcon(self.icon)
        self.btn_snap.setIconSize(QtCore.QSize(150, 150))

        snapText    = QtGui.QLabel('Take Snapshot')
        snapText.setAlignment(QtCore.Qt.AlignCenter)

        leftLayout.addWidget(self.btn_snap)
        leftLayout.addWidget(snapText)

        ## Commands
        self.btn_snap.clicked.connect(self.takeSnapshot)

        return leftWidget

    def takeSnapshot(self):
        snap   = snapshot_dialog.snapshotDialog(self)
        result = snap.exec_()
        if result == snap.Accepted:
            newPic = snap.getCropPic()
            if newPic is not None:
                self.resizeNewPic(newPic, self.btn_snap)
        snap.deleteLater()

    def resizeNewPic(self, newPic, button):
        newPix    = newPic.scaled(150, 150)
        newIcon   = QtGui.QIcon(newPix)
        self.icon = newIcon
        button.setIcon(self.icon)

        ## -------------------------------------------------------------------------
    ## RIGHT LAYOUT
    def rightLayout(self):
        rightWidget  = QtGui.QWidget()
        rightLayout  = wut().create_QVBLayoutTop(rightWidget, 200, 15)

        poseNameWid = QtGui.QWidget()
        poseNameLyt = wut().create_QVBLayoutTop(poseNameWid, 180, 8)
        poseNameWid.setFixedHeight(140)

        projectProjLyt = QtGui.QHBoxLayout()
        projectProjLyt.addWidget(QtGui.QLabel('PROJECT'))
        projectProjLyt.addWidget(self.menu_projs)

        projectUserLyt = QtGui.QHBoxLayout()
        projectUserLyt.addWidget(QtGui.QLabel('USER'))
        projectUserLyt.addWidget(self.menu_users)

        projectCharLyt = QtGui.QHBoxLayout()
        projectCharLyt.addWidget(QtGui.QLabel('CHAR'))
        projectCharLyt.addWidget(self.menu_chars)

        createText  = QtGui.QLabel(self.labels[2])
        createText.setAlignment(QtCore.Qt.AlignCenter)

        charName_lyt = QtGui.QHBoxLayout()
        self.poseName.setAlignment(QtCore.Qt.AlignCenter)
        charName_lyt.addWidget(self.charName)
        charName_lyt.addWidget(self.poseName)

        poseNameLyt.addLayout(projectProjLyt )
        poseNameLyt.addLayout(projectUserLyt)
        poseNameLyt.addLayout(projectCharLyt)
        poseNameLyt.addWidget(createText)
        poseNameLyt.addLayout(charName_lyt)

        confirmLyt  = QtGui.QHBoxLayout()
        confirmLyt.setSpacing(20)
        confirmBtn  = QtGui.QPushButton(self.labels[1])
        cancelBtn   = QtGui.QPushButton('Cancel')
        confirmLyt.addWidget(confirmBtn)
        confirmLyt.addWidget(cancelBtn)

        rightLayout.addWidget(poseNameWid)
        rightLayout.addWidget(self.wid_anim)
        rightLayout.addLayout(confirmLyt)

        # Commands
        self.fillCharMenu()
        confirmBtn.clicked.connect(lambda: self.confirmCreate(self.poseName))
        cancelBtn.clicked.connect(self.close)
        self.menu_projs.currentIndexChanged.connect(self.fill_menu_chars)
        self.menu_chars.currentIndexChanged.connect(self.fill_char_name)
        self.fill_menu_chars()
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
        state    = self.rBtn_custom.isChecked()
        if state:
            start = float(self.line_start.text())
            end   = float(self.line_end.text())
            timeline = [start, end]
        else:
            timeline = mut().get_timeline()
        return timeline

    def get_timeFromFile(self, filePath):
        timeline = gut().read_JSONParameter(filePath, 'timeline')
        return timeline

    def get_all_chars(self):
        proj_actual = self.menu_projs.currentText()
        path_base = var().path_base()
        path_project = '%s/%s' % (path_base, proj_actual)
        filepath = '%s/project_data.json' % (path_project,)
        try:
            chars = gut().read_JSONParameter(filepath, 'characters')
        except:
            chars = []
        return chars

    def fill_menu_chars(self):
        if self.actionPose == 'Create':
            chars = self.get_all_chars()
            wut().fill_comboBox(self.menu_chars, 'None', chars, 'None')
            self.fill_char_name()

    def fill_char_name(self):
        name        = self.menu_chars.currentText()
        actual_name = self.poseName.text()
        fill_with   = '%s_' % (name,)
        self.charName.setText(fill_with)

    # Fill CHAR MENU
    def fillCharMenu(self):
        if   self.actionPose == 'Create':
            proj_actual = self.parent.menu_project.currentText()
            user_actual = self.parent.menu_users.currentText()

            wut().fill_comboBox(self.menu_projs, '--  Choose  --', self.all_projs, proj_actual)
            wut().fill_comboBox(self.menu_users, '', self.all_users, user_actual)
        elif self.actionPose == 'Modify':
            wut().fill_comboBox(self.menu_projs, '', self.all_projs, self.all_projs[0])
            wut().fill_comboBox(self.menu_users, '', self.all_users, self.all_users[0])
            # Set Text
            fileName = self.args[-1]
            rawName  = fileName.split('.')[0]
            parts    = rawName.split('_')
            poseName = '_'.join(parts[2:])
            self.poseName.setText(poseName)
            self.poseName.setReadOnly(True)
            # Set Picture
            folderPath = var().path_base() + '/' + self.all_projs[0] + '/' + parts[0]
            filePath   = folderPath + '/' + fileName
            picPath    = filePath.replace('json', 'jpg')
            wut().add_iconToBtn(self.btn_snap, picPath)
            self.icon  = self.btn_snap.icon()

            if self.modePose == 'ANIM':
                self.rBtn_custom.setChecked(True)
                self.set_timeCustom_checked()
                timeline = self.get_timeFromFile(filePath)
                self.line_start.setText(str(timeline[0]))
                self.line_end.setText(str(timeline[1]))

    ## -------------------------------------------------------------------------

    ## -------------------------------------------------------------------------

    def confirmCreate(self, poseName):
        if self.menu_projs.currentIndex() == 0 and self.actionPose == 'Create':
            wut().createWinError(self, 'You must choose a character.')
        else:
            parameters = self.writePoseParameter(poseName)

            if parameters:
                new_poseName = '%s%s' %(self.charName.text(), poseName.text())
                folderPath   = '%s/%s/%s' %  (var().path_base(), self.menu_projs.currentText(), self.modePose)
                filePath     = '%s/%s_%s_%s' % (folderPath, self.modePose, self.menu_users.currentText(), new_poseName)
                spl_dial     = spl_poseConfirmDialog(self.parent_main, self, self.actionPose, filePath, self.icon)
                if self.modePose == 'ANIM':
                    spl_dial.set_timeline(self.get_timeCustom())
                spl_dial.show()

    def writePoseParameter(self, poseName):
        pose    = poseName.text()
        if not pose:
            wut().createWinError(self, 'You must enter a name.')
            return False
        else:
            fullName = pose
            return [self.menu_projs.currentText(), fullName]


class spl_poseConfirmDialog(QtGui.QDialog):
    def __init__(self, *args):
        self.parent_main, self.parent, self.actionPose, self.filePath, self.icon = (var for var in args)
        self.labels   = self.labelNames()

        super(spl_poseConfirmDialog, self).__init__(self.parent)
        self.setWindowTitle(self.labels[0])
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.setWindowFlags(QtCore.Qt.Tool)
        self.setFixedSize(300, 100)

        mainLayout = QtGui.QVBoxLayout()

        confirmLbl = QtGui.QLabel(self.labels[1])
        confirmLbl.setAlignment(QtCore.Qt.AlignCenter)

        buttonLyt  = QtGui.QHBoxLayout()
        confBtn    = QtGui.QPushButton('Confirm')
        cancelBtn  = QtGui.QPushButton('CANCEL')
        buttonLyt.addWidget(confBtn)
        buttonLyt.addWidget(cancelBtn)

        mainLayout.addWidget(confirmLbl)
        mainLayout.addLayout(buttonLyt)

        self.setLayout(mainLayout)

        ###
        confBtn.clicked.connect(self.writePose)
        cancelBtn.clicked.connect(self.close)

    def labelNames(self):
        labels = []
        # 1: WindowTitle, 2: ConfirmBtnLabel
        if self.actionPose == 'Create':
            labels = ['SPL - Confirm Pose Creation', 'Do you want to create this pose ?']
        elif self.actionPose == 'Modify':
            labels = ['SPL - Confirm Pose Modifications', 'Do you want to modify this pose ?']
        return labels

    def set_timeline(self, timeline):
        self.timeline = timeline

    def get_timeline(self):
        return self.timeline

    def writePose(self):
        fullName    = self.filePath.split('/')[-1]
        partsFile   = fullName.split('_')
        modePose    = partsFile[0]

        jsonFile    = self.filePath + '.json'
        picFile     = self.filePath + '.jpg'
        pixM        = self.icon.pixmap(150,150)

        if self.actionPose == 'Create':
            print '%s Create Pose  "%s"' % (var().balise_spl(), fullName)
        elif self.actionPose == 'Modify':
            print '%s Modify Pose  "%s"' % (var().balise_spl(), fullName)
        print '%s       %s' % (var().balise_spl(), jsonFile)
        print '%s       %s' % (var().balise_spl(), picFile)

        if modePose == 'Posing':
            spl_anim().export_static(jsonFile)
        elif modePose == 'ANIM':
            spl_anim().export_anim(jsonFile, timeline=self.get_timeline())

        pixM.save(picFile)

        self.close()
        self.parent.accept()



