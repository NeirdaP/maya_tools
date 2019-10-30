import os
from qtpy import QtCore, QtGui

import supa.tools.lib.py_tools.spl.spl_windowUtilities as spl_windowUtilities
import supa.tools.lib.py_tools.spl.parameters as parameters
import supa.tools.lib.py_tools.spl.spl_generalUtilities as spl_generalUtilities

import supa.tools.lib.py_tools.spl.spl_poseDialog as spl_poseDialog
import supa.tools.lib.py_tools.spl.spl_anim as spl_anim
import supa.tools.lib.py_tools.spl.spl_copyFileDialog as spl_copyFileDialog
import supa.tools.lib.py_tools.spl.spl_updateAnim_dialog as spl_updateAnim_dialog

from supa.tools.lib.py_tools.cgirard_utilities import snapshot_dialog
from supa.tools.lib.py_tools.cgirard_utilities import mirrorReverse_pose
from supa.tools.lib.py_tools.cgirard_utilities import mirrorPose_conf_dial

import supa.tools.lib.py_tools.debug_lib as dg

# reload(snapshot_dialog)
# reload(mirrorReverse_pose)
# reload(mirrorPose_conf_dial)
# reload(dg)

snap_dial = snapshot_dialog.SnapshotDialog


class SplWidgetPose(QtWidgets.QWidget):
    def __init__(
            self, main_widget, path_pose, toolName, width, fileName, user):

        super(SplWidgetPose, self).__init__(None)

        self.debug = 0
        dg.dPrint(
            2, self.debug,
            "SplWidgetPose({}, {}, {}, {}, {}, {})"
            .format(main_widget, path_pose, toolName, width, fileName, user))

        self.main_widget = main_widget

        # self.parent = main_parent
        self.path_pose = path_pose
        self.toolName = toolName
        self.width = width
        self.fileName = fileName
        self.menu_user = user

        self.wut = spl_windowUtilities.SplWindowUt()
        self.var = parameters.Parameters()
        self.gut = spl_generalUtilities.SplGeneralUt()

        self.setObjectName(self.toolName)
        self.height = 50

        self.layout = self.wut.create_QHBLayoutTop(self, self.width)
        self.btn = SplButtonPose(
            self.main_widget, self.path_pose, self.fileName, self.height,
            self.menu_user)
        self.labels = DataLabel(
            self.main_widget, self.path_pose, self.fileName, self.height)
        self.layout.addWidget(self.btn)
        self.layout.addWidget(self.labels)


class DataLabel(QtWidgets.QWidget):
    '''
    # Le label correspondant a la pose
    '''
    def __init__(self, main_widget, path_pose, fileName, height):

        super(DataLabel, self).__init__(None)
        self.main_widget = main_widget
        self.path_pose = path_pose
        self.fileName = fileName
        self.height = height

        self.wut = spl_windowUtilities.SplWindowUt()
        self.var = parameters.Parameters()
        self.gut = spl_generalUtilities.SplGeneralUt()

        self.setFixedHeight(self.height)
        # Names
        Ppart = self.path_pose.split(os.path.sep)
        if len(Ppart) < 2:
            raise NameError(
                "path_pose '{}' doesn't have enough particles..."
                .format(path_pose))
        # char = Ppart[-2]
        parts = fileName.replace('.json', '').split('_')
        pose = '_'.join(parts[2:])
        mode = parts[0]

        modes = self.main_widget.modes
        print modes
        mode_icon = modes[mode]

        # Widgets
        self.layout = QtWidgets.QVBoxLayout(self)
        self.lbl1 = mode_icon
        # self.lbl1 = self.wut.create_labelFontSize(char, 12)
        self.lbl2 = self.wut.create_labelFontSize(pose, 16)
        self.lbl2.setFixedHeight(25)
        # self.lbl2.setFixedWidth(200)

        self.layout.addWidget(self.lbl1)
        self.layout.addWidget(self.lbl2)


class SplButtonPose(QtWidgets.QPushButton):
    '''
    # Le bouton correspondant a la pose
    '''
    def __init__(self, main_widget, path_pose, fileName, height, user):

        super(SplButtonPose, self).__init__(None)

        self.debug = 0
        dg.dPrint(
            2, self.debug, 'SplButtonPose({}, {}, {}, {}, {})...'
            .format(main_widget, path_pose, fileName, height, user))

        self.main_widget = main_widget

        # self.parent_main = main_parent
        self.path_pose = path_pose
        self.fileName = fileName
        self.height = height
        self.menu_user = user

        self.wut = spl_windowUtilities.SplWindowUt()
        self.var = parameters.Parameters()
        self.gut = spl_generalUtilities.SplGeneralUt()

        Ppart = self.path_pose.split(os.path.sep)
        if len(Ppart) < 2:
            raise NameError(
                "path_pose '{}' doesn't have enough particles..."
                .format(path_pose))
        self.asset = Ppart[-2]
        self.setFixedSize(self.height, self.height)
        self.user = self.gut.get_user()
        self.filePath = self.path_pose + '/' + self.fileName
        self.parts_file = self.fileName.split('_')
        self.userPose = self.parts_file[1]

        icon_file_name = self.fileName.replace('json', 'jpg')
        self.icon_path = os.path.join(self.path_pose, icon_file_name)

        # If icon doesn't exists, use preset_UI picture
        self.icon_default = self.wut.add_iconToBtn(self, self.icon_path)

        self.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.modify_poseMenu)

    def import_saved_data(self, isReverse=False):
        mode = self.parts_file[0]
        anim_options_widget = self.main_widget.anim_options_widget
        hierarchie = anim_options_widget.get_hierarchieState()
        ns = ''     # self.main_widget.wid_anim.line_ns.text()
        timeOffset = anim_options_widget.get_timeOffset()
        replaceAnim = anim_options_widget.get_mergeOption()
        data_SNR = anim_options_widget.get_dataSNR()

        if mode == 'Posing':
            spl_anim.SplAnim().import_static(
                self.filePath, hierarchie=hierarchie)
        elif mode == 'Anim':
            if not timeOffset:
                timeOffset = self.gut.read_JSONParameter(
                    self.filePath, 'timeline')[0]
            spl_anim.SplAnim().import_anim(
                self.filePath, hierarchie=hierarchie, ns=ns,
                timeOffset=timeOffset, isReverse=isReverse,
                replaceAnim=replaceAnim, data_SNR=data_SNR)

    def do_reversePose(self):
        self.import_saved_data()
        mirrorReverse_pose.mirrorReverse_pose().mirrorReverse(doReverse=True)
        print '%s Reverse pose : %s' % (self.var.balise_spl(), self.fileName)

    def do_mirrorPose(self):
        mirrorPose_conf_dial.mirrorPose_conf_dial(
            command_spec=self.import_saved_data)
        print '%s Mirror pose : %s' % (self.var.balise_spl(), self.fileName)

    def do_modifyPose(self):
        parts = self.fileName.split('_')
        mode = parts[0]
        dial = spl_poseDialog.spl_poseDialog(
            self.main_widget, self, 'Modify', mode, [self.asset],
            [self.userPose], [parts[2]], self.fileName)
        res = dial.exec_()
        if res == dial.Accepted:
            print '%s POSE Modified' % (self.var.balise_spl(),)
        dial.deleteLater()

    def do_updatePose(self):
        filepath = '/'.join([self.path_pose, self.fileName])
        message = (
            'You\'re going to update the file :\n\n%s'
            % (self.fileName,))
        message += '\n\nDid you  SELECT THE CONTROLLERS  you wanted ?'

        mode = self.parts_file[0]
        if mode == 'Posing':
            dial = spl_windowUtilities.spl_confirmDialog(self, message)
            res = dial.exec_()
            if res == dial.Accepted:
                spl_anim.SplAnim().export_static(filepath)
        elif mode == 'Anim':
            timeline_file = self.gut.read_JSONParameter(filepath, 'timeline')
            dial = spl_updateAnim_dialog.spl_updateAnim_dialog(
                self, filepath, timeline_file)
            res = dial.exec_()
            if res == dial.Accepted:
                timeline = dial.get_timeline()
                spl_anim.SplAnim().export_anim(filepath, timeline)
                print '\nUPDATED file  :  {0}'.format(filepath)
                print 'TIMELINE  =  [{0}:{1}]'.format(timeline[0], timeline[1])
            dial.deleteLater()

    def do_updatePic(self):
        print 'Update picture  :  %s' % (self.icon_path,)
        snap = snap_dial(self)
        result = snap.exec_()
        if result == snap.Accepted:
            newPic = snap.getCropPic()
            if newPic is not None:
                size = self.size()
                newPix = newPic.scaled(size)
                newIcon = QtGui.QIcon(newPix)
                self.icon_default = newIcon
                self.setIcon(self.icon_default)

                pixi = self.icon_default.pixmap(150, 150)
                pixi.save(self.icon_path)
        snap.deleteLater()

    def do_deletePose(self):
        dial = spl_windowUtilities.spl_confirmDialog(
            self,
            "Are you sure you want to delete this file?\n'{}'"
            .format(self.fileName))
        res = dial.exec_()
        if res == dial.Accepted:
            self.gut.delete_file(self.filePath)
            self.gut.delete_file(self.icon_path)

    def do_copyPose(self):
        dial = spl_copyFileDialog.spl_copyFileDialog(
            self, self.filePath, self.parts_file)
        res = dial.exec_()
        if res == dial.Accepted:
            print '%s Pease RELOAD poses' % (self.var.balise_spl(),)

    def modify_poseMenu(self):
        wonderUsers = self.var.get_lead_users()
        godUsers = self.var.get_admin_users()
        mode = self.parts_file[0]

        menu = QtGui.QMenu()
        # -------------------------------------------------
        if mode == 'Posing':
            menu.addAction('Reverse Pose', self.do_reversePose)
            menu.addAction('Mirror  Pose', self.do_mirrorPose)
            menu.addSeparator()
        if mode == 'Anim':
            menu.addAction(
                'Reverse Anim', lambda: self.import_saved_data(isReverse=True))
            menu.addSeparator()
        if self.user == self.userPose or self.user in wonderUsers:
            menu.addAction('MODIFY', self.do_modifyPose)
            menu.addSeparator()
            menu.addAction('Update Pose', self.do_updatePose)
            menu.addAction('Update Picture', self.do_updatePic)
        if self.menu_user.currentText() == self.user or self.user in godUsers:
            menu.addSeparator()
            menu.addAction('DELETE', self.do_deletePose)
        if self.user in wonderUsers:
            menu.addSeparator()
            menu.addAction('Copy Pose/Anim to...', self.do_copyPose)
        # -------------------------------------------------
        menu.exec_(self.mapToGlobal(QtCore.QPoint(-100, 10)))

    def mouseReleaseEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            self.import_saved_data()
            return True
        else:
            return True

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.RightButton:
            return True
        else:
            return True
