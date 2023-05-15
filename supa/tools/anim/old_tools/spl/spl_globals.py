import os, getpass


class spl_globalVariables(object):

    def __init__(self):
        self.spl_root = os.path.dirname(__file__)
        self.spl_name = 'SPL'

    def path_mainFolder(self):
        return self.spl_root

    def path_utilities(self):
        return os.path.join(self.spl_root, 'utilities_lib')

    def path_spl(self, char, modePose):
        return os.path.join(char, modePose)

    def path_iconDefault(self):
        return os.path.join(self.spl_root, 'icons')

    def path_charBasicIcon(self, char):
        return self.path_presetUI() + self.path_spl(char, char) + '_default_pic.jpg'

    def path_charDefaultIcon(self):
        return os.path.join(self.path_presetUI(), 'spl_charDefaultIcon.jpg')

    def path_presetUI(self):
        return os.path.join(self.path_mainFolder(), 'spl_window', 'spl_files_lib')

    def path_base(self):
        path_poseLib    = os.path.join(self.path_projects_root(), 'SPL_DATA', 'SPL')
        return path_poseLib

    def path_usersPrefs(self):
        return os.path.join(self.path_base(), 'spl_usersPrefs.json')

    def path_projects_root(self):
        return 'P:\\KABARET_PROJECTS'

    def name_file(self, asset='', modePose='', user='', namePose=''):
        return '_'.join(['spl', asset, modePose, user, namePose])

    def name_allowedUserPose(self, user):
        allowed_users = ['ALL'] + self.name_allowedRegisterUser(user)
        return allowed_users

    def name_allowedRegisterUser(self, user):
        return ['Public', '__BUGS__', user]

    def name_not_a_project(self):
        return ['_KabaretStudioClusterAdmin_', 'DemoProj', 'QLHist', 'DevProj', 'OrganDev']

    def balise_spl(self):
        return '[SPL]'
