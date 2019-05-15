from PySide import QtCore, QtGui

from spl_window.spl_utilities_lib.spl_windowUtilities  import spl_windowUt          as wut
from spl_window.spl_utilities_lib.spl_windowUtilities  import spl_confirmDialog     as confDial
from spl_window.spl_utilities_lib.spl_globalVariables  import spl_globalVariables   as var
from spl_window.spl_utilities_lib.spl_generalUtilities import spl_generalUt         as gut

from spl_window.spl_window_lib.spl_poseDialog          import spl_poseDialog        as poseDial
from spl_window.spl_commands_lib.spl_anim              import spl_anim
from spl_window.spl_window_lib.spl_copyFileDialog      import spl_copyFileDialog    as copyDial
from spl_window.spl_window_lib.spl_updateAnim_dialog   import spl_updateAnim_dialog as updateAnim


import os
import sys
def import_commands():
    this_path = os.path.dirname(__file__)
    toReplace = '%s\spl_window\spl_window_lib' % (var().spl_name,)
    path_snap = this_path.replace(toReplace, '')
    if not path_snap in sys.path:
        sys.path.append(path_snap)
import_commands()

import utilities_lib.window_utilities.UI_premade.snapshot_dialog            as snapshot_dialog
import utilities_lib.commands_utilities.mirrorReverse.mirrorReverse_pose    as mirrorReverse_pose
import utilities_lib.commands_utilities.mirrorReverse.mirrorPose_conf_dial  as mirrorPose_conf_dial

reload(snapshot_dialog)
reload(mirrorReverse_pose)
reload(mirrorPose_conf_dial)

snap_dial = snapshot_dialog.snapshotDialog


class spl_widPose(QtGui.QWidget):
    def __init__(self, main_parent, path_pose, toolName, width, fileName, user):
        self.parent    = main_parent
        self.path_pose = path_pose
        self.toolName  = toolName
        self.width     = width
        self.fileName  = fileName
        self.menu_user = user
        super(spl_widPose, self).__init__(None)
        self.setObjectName(self.toolName)
        self.height    = 50

        self.layout    = wut().create_QHBLayoutTop(self, self.width)
        self.btn       = spl_btnPose(self.parent, self.path_pose, self.fileName, self.height, self.menu_user)
        self.labels    = spl_lblPose(self.path_pose, self.fileName, self.height)
        self.layout.addWidget(self.btn)
        self.layout.addWidget(self.labels)

# Le label correspondant a la pose
class spl_lblPose(QtGui.QWidget):
    def __init__(self, path_pose, fileName, height):
        self.path_pose = path_pose
        self.fileName  = fileName
        self.height    = height
        super(spl_lblPose, self).__init__(None)
        self.setFixedHeight(self.height)
        # Names
        Ppart = self.path_pose.split('/')
        char = Ppart[-2]
        parts = fileName.replace('.json','').split('_')
        pose  = '_'.join(parts[2:])
        # Widgets
        self.layout = QtGui.QVBoxLayout(self)
        self.lbl1   = wut().create_labelFontSize(char, 12)
        self.lbl2   = wut().create_labelFontSize(pose, 16)
        self.lbl2.setFixedHeight(25)
        self.lbl2.setFixedWidth(200)

        self.layout.addWidget(self.lbl1)
        self.layout.addWidget(self.lbl2)

# Le bouton correspondant a la pose
class spl_btnPose(QtGui.QPushButton):
    def __init__(self, main_parent, path_pose, fileName, height, user):
        self.parent_main = main_parent
        self.path_pose = path_pose
        self.fileName  = fileName
        self.height    = height
        self.menu_user = user
        Ppart = self.path_pose.split('/')
        self.asset     = Ppart[-2]
        super(spl_btnPose, self).__init__(None)
        self.setFixedSize(self.height, self.height)
        self.user      = gut().get_user()
        self.filePath  = self.path_pose + '/' + self.fileName
        self.parts_file= self.fileName.split('_')
        self.userPose  = self.parts_file[1]

        self.path_icon = self.path_pose + '/' + self.fileName.replace('json', 'jpg')
        # If icon doesn't exists, use preset_UI picture
        self.icon_default = wut().add_iconToBtn(self, self.path_icon)

        self.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.modify_poseMenu)


    def do_posing(self, isReverse=False):
        modePose   = self.parts_file[0]
        hierarchie = self.parent_main.wid_anim.get_hierarchieState()
        ns         = ''#self.parent_main.wid_anim.line_ns.text()
        timeOffset = self.parent_main.wid_anim.get_timeOffset()
        replaceAnim= self.parent_main.wid_anim.get_mergeOption()
        data_SNR   = self.parent_main.wid_anim.get_dataSNR()


        if modePose == 'Posing':
            spl_anim().import_static(self.filePath, hierarchie=hierarchie)
        elif modePose == 'ANIM':
            if not timeOffset:
                timeOffset = gut().read_JSONParameter(self.filePath, 'timeline')[0]
            spl_anim().import_anim(self.filePath, hierarchie=hierarchie, ns=ns, timeOffset=timeOffset, isReverse=isReverse, replaceAnim=replaceAnim, data_SNR=data_SNR)

    def do_reversePose(self):
        self.do_posing()
        mirrorReverse_pose.mirrorReverse_pose().mirrorReverse(doReverse=True)
        print '%s Reverse pose : %s' % (var().balise_spl(), self.fileName)

    def do_mirrorPose(self):
        mirrorPose_conf_dial.mirrorPose_conf_dial(command_spec=self.do_posing)
        print '%s Mirror pose : %s' % (var().balise_spl(), self.fileName)

    def do_modifyPose(self):
        parts    = self.fileName.split('_')
        modePose = parts[0]
        dial     = poseDial(self.parent_main, self, 'Modify', modePose, [self.asset], [self.userPose], [parts[2]], self.fileName)
        res      = dial.exec_()
        if res == dial.Accepted:
            print '%s POSE Modified' % (var().balise_spl(),)
        dial.deleteLater()

    def do_updatePose(self):
        filepath = '/'.join([self.path_pose, self.fileName])
        message =  'You\'re going to update the file :\n\n%s' % (self.fileName,)
        message += '\n\nDid you  SELECT THE CONTROLLERS  you wanted ?'

        modePose = self.parts_file[0]
        if modePose == 'Posing':
            dial = confDial(self, message)
            res  = dial.exec_()
            if res == dial.Accepted:
                spl_anim().export_static(filepath)
        elif modePose == 'ANIM':
            timeline_file = gut().read_JSONParameter(filepath, 'timeline')
            dial = updateAnim(self, filepath, timeline_file)
            res  = dial.exec_()
            if res == dial.Accepted:
                timeline = dial.get_timeline()
                spl_anim().export_anim(filepath, timeline)
                print '\nUPDATED file  :  {0}'.format(filepath)
                print   'TIMELINE  =  [{0}:{1}]'.format(timeline[0], timeline[1])
            dial.deleteLater()

    def do_updatePic(self):
        print 'Update picture  :  %s' % (self.path_icon,)
        snap = snap_dial(self)
        result = snap.exec_()
        if result == snap.Accepted:
            newPic = snap.getCropPic()
            if newPic is not None:
                size      = self.size()
                newPix    = newPic.scaled(size)
                newIcon   = QtGui.QIcon(newPix)
                self.icon_default = newIcon
                self.setIcon(self.icon_default)

                pixi = self.icon_default.pixmap(150, 150)
                pixi.save(self.path_icon)
        snap.deleteLater()

    def do_deletePose(self):
        dial = confDial(self, 'Are you sure you want to delete this file:\n'+self.fileName)
        res  = dial.exec_()
        if res == dial.Accepted:
            gut().delete_file(self.filePath)
            gut().delete_file(self.path_icon)

    def do_copyPose(self):
        dial = copyDial(self, self.filePath, self.parts_file)
        res  = dial.exec_()
        if res == dial.Accepted:
            print '%s Pease RELOAD poses' % (var().balise_spl(),)

    def modify_poseMenu(self):
        wonderUsers = var().name_wonderUsers()
        godUsers    = var().name_golikeUsers()
        modePose    = self.parts_file[0]

        menu = QtGui.QMenu()
        #-------------------------------------------------
        if modePose == 'Posing':
            menu.addAction('Reverse Pose', self.do_reversePose)
            menu.addAction('Mirror  Pose', self.do_mirrorPose)
            menu.addSeparator()
        if modePose == 'ANIM':
            menu.addAction('Reverse Anim', lambda : self.do_posing(isReverse=True))
            menu.addSeparator()
        if self.user == self.userPose  or  self.user in wonderUsers:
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
            self.do_posing()
            return True
        else:
            return True

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.RightButton:
            return True
        else:
            return True