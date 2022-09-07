from qtpy import QtWidgets

from ...spl_utilities_lib.spl_windowUtilities  import spl_windowUt         as wut
from ...spl_utilities_lib.spl_windowUtilities  import spl_confirmDialog    as confDial
from supa.tools.anim.spl.spl_globals import spl_globalVariables  as var
from ...spl_utilities_lib.spl_generalUtilities import spl_generalUt        as gut
from ...spl_utilities_lib.spl_mayaUtilities    import spl_mayaUt           as mut
from ...spl_commands_lib.spl_commands          import spl_commands         as cmdSPL
from ...spl_window_lib.spl_poseDialog          import spl_poseDialog       as poseDial
from ...spl_window_lib.spl_addProjectDialog    import spl_addProjectDialog as projectDial
from ...spl_window_lib.spl_addCharDialog       import spl_addCharDialog    as charDial


class spl_charWidget(QtWidgets.QWidget):
    def __init__(self, *args):
        self.parent        = args[0]
        super(spl_charWidget, self).__init__(self.parent)
        self.size_wh       = self.parent.size()

        # Main Layout
        self.layout_main   = wut().create_QHBLayoutTop(self, self.size_wh.width())
        # Layout LEFT
        self.wid_left      = QtWidgets.QWidget()
        self.layout_left   = wut().create_QVBLayoutTop(self.wid_left, 60, 22)
        self.layout_left.setContentsMargins(10,3,0,0)
        self.layout_left.addWidget(QtWidgets.QLabel('Project'))
        self.layout_left.addWidget(QtWidgets.QLabel('User'))
        self.layout_left.addWidget(QtWidgets.QLabel('Character'))
        # Layout MID
        self.wid_wid       = QtWidgets.QWidget()
        self.layout_wid    = wut().create_QVBLayoutTop(self.wid_wid, 180, 15)
        self.menu_project  = wut().create_scrollMenu()
        self.menu_users    = wut().create_scrollMenu()
        self.menu_chars    = wut().create_scrollMenu()
        self.layout_wid.addWidget(self.menu_project)
        self.layout_wid.addWidget(self.menu_users)
        self.layout_wid.addWidget(self.menu_chars)
        self.layout_wid.addWidget(QtWidgets.QLabel())
        # Layout RIGHT
        self.wid_right     = QtWidgets.QWidget()
        self.layout_right  = wut().create_QVBLayoutTop(self.wid_right, 100, 12)
        self.btn_AProject  = QtWidgets.QPushButton('Add Project')
        self.btn_AUser     = QtWidgets.QPushButton('Add User')
        self.btn_AChar     = QtWidgets.QPushButton('Add Character')
        self.btn_Cpose     = wut().create_buttonColored('CREATE', [100,130,255], 'black')
        self.layout_right.addWidget(self.btn_AProject)
        self.layout_right.addWidget(self.btn_AUser)
        self.layout_right.addWidget(self.btn_AChar)
        self.layout_right.addWidget(self.btn_Cpose)

        self.layout_main.addWidget(self.wid_left)
        self.layout_main.addWidget(self.wid_wid)
        self.layout_main.addWidget(self.wid_right)


    def create_widget(self):
        cmdSPL().fill_menuProject(self.menu_project, project_spec=self.get_actual_project())
        cmdSPL().fill_menuUser(self.menu_users, user_spec=gut().get_user())
        cmdSPL().fill_menuChars(self.menu_chars, self.parent)

        self.btn_Cpose.clicked.connect(self.create_pose)
        self.btn_AProject.clicked.connect(self.add_project)
        self.btn_AUser.clicked.connect(self.add_user)
        self.btn_AChar.clicked.connect(self.add_character)
        self.menu_project.currentIndexChanged.connect(self.reload_poses)
        self.menu_users.currentIndexChanged.connect(self.filter_poses)
        self.menu_chars.currentIndexChanged.connect(self.filter_poses)

    def get_actual_project(self):
        project = mut().get_project_from_sn()
        return project

    def add_project(self):
        dial = projectDial(self.parent)
        res  = dial.exec_()
        if res == dial.Accepted:
            cmdSPL().fill_menuProject(self.menu_project)
            print('%s ADDED PROJECT(S)' % (var().balise_spl(),))

    def add_user(self):
        myself     = gut().get_user()
        filepath   = var().path_usersPrefs()
        data       = gut().read_JSONfile(filepath)
        list_users = data['Users']

        if not myself in list_users:
            dial   = confDial(self.parent, 'Do you want to create user:\n%s' % (myself,))
            res    = dial.exec_()
            if res == dial.Accepted:
                list_users.append(myself)
                data['Users'] = list_users
                gut().write_JSONfile(data, filepath)
                print('%s ADDED USER  : %s' % (var().balise_spl(), myself))
                cmdSPL().fill_menuUser(self.menu_users)
        elif myself in list_users:
            wut().createWinError(self.parent, 'User %s is already registered' % (myself,))

    def add_character(self):
        dial = charDial(self)
        dial.show()

    def create_pose(self):
        myself   = gut().get_user()
        allowed  = var().name_allowedUserPose(myself)
        user_sel = self.menu_users.currentText()

        if not user_sel in allowed:
            wut().createWinError(self.parent, 'You are not allowed to create pose with user name : %s' % (user_sel,))
        elif not mut().selection():
            wut().createWinError(self.parent, 'Nothing is selected !')
        else:
            path      = cmdSPL().define_folderPathFromWid(self.parent)

            if path:
                name_users = []
                if myself in var().name_wonderUsers():
                    name_users = gut().read_JSONParameter(var().path_usersPrefs(), 'Users')
                else:
                    name_users = var().name_allowedRegisterUser(myself)
                # Only wonder_users can save under anyone's name
                createPoseDial = poseDial(self.parent, self, 'Create',
                                          self.parent.menuBar.btn_modePose.text(), cmdSPL().get_existingChars(), name_users)
                res = createPoseDial.exec_()
                if res == createPoseDial.Accepted:
                    self.reload_poses()
            else:
                wut().createWinError(self.parent, 'You must choose a project.')

    def reload_poses(self):
        cmdSPL().reload_poses(self.parent)
        self.filter_poses()
        cmdSPL().fill_menuChars(self.menu_chars, self.parent)

    def filter_poses(self):
        cmdSPL().isolate_pose(self.parent)
