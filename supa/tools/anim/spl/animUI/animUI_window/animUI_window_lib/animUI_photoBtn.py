from PySide import QtCore, QtGui
import sys
import os

from animUI_window.animUI_utilities_lib.animUI_mayaUtilities    import animUI_mayaUtilities    as mut
from animUI_window.animUI_utilities_lib.animUI_variables        import animUI_variables        as var
from animUI_window.animUI_command_lib.animUI_btnCmds            import animUI_btnCmds          as bCmds

def import_commands():
    this_path = os.path.dirname(__file__)
    path_snap = this_path.replace('animUI_minus\\animUI_window\\animUI_window_lib', '')
    if not path_snap in sys.path:
        sys.path.append(path_snap)
import_commands()

import utilities_lib.window_utilities.UI_premade.snapshot_dialog as snapshot_dialog
reload(snapshot_dialog)


class animUI_photoBtn(QtGui.QLabel):
    def __init__(self, wid_main, wid_parent):
        '''
        Widget de la photo ID du personnages
        -> hide/unhide, select/deselect le personnage, changer la photo ID
        :param wid_main:
        widget principal
        :param wid_parent:
         widget parent
        '''
        self.wid_main   = wid_main
        self.wid_parent = wid_parent

        super(animUI_photoBtn, self).__init__(parent=None)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.count_dbl = 0

        self.setAlignment(QtCore.Qt.AlignCenter)

        self.timer = QtCore.QTimer()
        self.timer.setInterval(300)

        self.menu = self.rightClick_menu()
        self.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)


    def define_clickFunc(self):
        '''
        Determine le nombre de click dans l'interval defini.
        Lance la commande "set_charVis" s'il y a double click
        :return:
        '''
        self.timer.stop()

        if self.count_dbl == 2:
            self.set_charVis()

        self.count_dbl = 0

    def select_char(self, state):
        '''
        Selectionne le personnage
        :param state:
        0: Delectionne le perso, 1:Selectionne le perso
        :return:
        '''

        char     = self.wid_main.actual_namespace
        grp_root = mut().get_charRoot(char)

        if grp_root:
            if state:
                mut().set_select(grp_root)
                print 'Select ', char
            else:
                mut().set_deselect(grp_root)
                print 'Deselect ', char
        else:
            print 'No character to select'


    def set_charVis(self):
        '''
        Hide/Unhide le personnage (les locators a la base de la hierarchie)
        Change la couleur du label pour signaler si le perso est hide ou pas
        :return:
        '''

        char      = self.wid_main.wid_menuBar.btn_char.text()
        if not char == 'Character Name':
            grp_root  = mut().get_charRoot(self.wid_main.actual_namespace)
            state_vis = mut().check_attrState(grp_root, 'v')

            if state_vis:
                mut().set_attribut(grp_root, 'v', 0)
                mut().do_warning('Character "' + char + '" is hidden')
            else:
                mut().set_attribut(grp_root, 'v', 1)
                print 'Unhide character "' + char + '"'
            bCmds().check_charVisibility(self.wid_main.actual_namespace, self.wid_parent.lbl_photo)
        else:
            print 'No character to hide'


    def take_snapshot(self):
        '''
        Ouvre une UI de snapshot pour changer la photo ID de l'ASSET
        Ce changement s'appliquera a tout le monde
        :return:
        '''
        snap   = snapshot_dialog.snapshotDialog(self.wid_main)
        result = snap.exec_()
        if result == snap.Accepted:
            newPic = snap.getCropPic()
            if newPic is not None:
                self.resize_newPic(newPic)
        snap.deleteLater()

    def resize_newPic(self, newPic):
        newPix    = newPic.scaled(self.size())
        self.setPixmap(newPix)

        char      = self.wid_main.wid_menuBar.btn_char.text()
        parts     = char.split('_')
        asset     = '_'.join(parts[:-1])
        project   = mut().get_project()
        path_icon = var().path_iconAsset(project, asset)

        newPix.save(path_icon)
        print 'Saving picture to', path_icon

    def rightClick_menu(self):
        '''
        Menu click droit
        -> Select/Deselect parsonnage, snapshot
        :return:
        '''
        menu = QtGui.QMenu()
        #-----------  --------
        menu.addAction('Select Character',   lambda : self.select_char(1))
        menu.addAction('Deselect Character', lambda : self.select_char(0))
        # -------------------
        menu.addSeparator()
        menu.addAction('Take SnapShot', self.take_snapshot)
        # -------------------
        return menu

    def mousePressEvent(self, event):
        if event.buttons() == QtCore.Qt.LeftButton:
            self.timer.start()
            self.count_dbl += 1
        elif event.buttons() == QtCore.Qt.RightButton:
            self.menu.exec_(QtGui.QCursor.pos())

    def mouseDoubleClickEvent(self, event):
        self.count_dbl += 1
        self.timer.stop()
        self.define_clickFunc()