import os, getpass

class spl_globalVariables:
    def __init__(self):
        self.this_filepath = os.path.dirname(__file__)
        self.spl_name = 'SPL'
        if 'cgirard' in self.this_filepath:
            self.spl_name = 'poselib_minus'
        self.script_name = ''
        if not 'cgirard' in self.this_filepath:
            self.script_name = 'SCRIPTS/'

    def path_mainFolder(self):
        this_path = self.this_filepath
        path      = this_path.replace('\\spl_window\\spl_utilities_lib', '')
        return path

    def path_forOtherUtilities(self):
        this_path = self.path_mainFolder()
        if getpass.getuser() == 'cgirard':
            this_path = 'L:/SCRIPTBANK/Maya/SetupLIB/den_of_cthulhu/SCRIPTS/python/SPL'
        return this_path

    def path_utilities(self):
        path_mainFolder = self.path_mainFolder()
        path_utilities  = path_mainFolder.replace('%s' % (self.spl_name,), 'utilities_lib')
        return path_utilities

    def path_base(self):
        path_mainFolder = self.path_forOtherUtilities()
        path_poseLib    = path_mainFolder.replace('SCRIPTS/python/SPL', 'PREF_files/SPL')
        return path_poseLib

    def path_spl(self, char, modePose):
        return char + '/' + modePose

    def path_iconDefault(self):
        return 'L:/SCRIPTBANK/Maya/SetupLIB/den_of_cthulhu/_icons'

    def path_charBasicIcon(self, char):
        return  self.path_presetUI() + self.path_spl(char, char) + '_default_pic.jpg'

    def path_charDefaultIcon(self):
        return self.path_presetUI() + '/spl_charDefaultIcon.jpg'
    def path_presetUI(self):
        return self.path_mainFolder() + '/spl_window/spl_files_lib'
    def path_usersPrefs(self):
        return self.path_base() + '/spl_usersPrefs.json'

    def path_projects_root(self):
        return 'P:/KABARET_PROJECTS'

    def name_file(self, asset='', modePose='', user='', namePose=''):
        return '_'.join(['spl', asset, modePose, user, namePose])

    # ------------------------------------------------------------------------------------------------
    # ------------------------------------------------------------------------------------------------
    def name_golikeUsers(self):
        return ['cgirard', 'simonreynaud']
    def name_wonderUsers(self):
        wonder_users = self.name_golikeUsers() + ['lan12',
                                                  'danny', 'tmonti', 'caufroy','simonreynaud'
                                                  ]
        return wonder_users

    def name_allowedUserPose(self, user):
        allowed_users = ['ALL'] + self.name_allowedRegisterUser(user)
        return allowed_users
    def name_allowedRegisterUser(self, user):
        return ['Public', '__BUGS__', user]

    def name_not_a_project(self):
        return ['_KabaretStudioClusterAdmin_', 'DemoProj', 'QLHist', 'DevProj', 'OrganDev']


    def balise_spl(self):
        return '[SPL]'