import os, getpass

class animUI_variables:
    def path_mainFolder(self):
        this_path = os.path.dirname(__file__)
        if getpass.getuser() in this_path:
            return 'L:/SCRIPTBANK/Maya/SetupLIB/den_of_cthulhu/SCRIPTS/python/animUI'
        else:
            path      = this_path.replace('animUI_window\\animUI_utilities_lib', '')
            return path

    def get_root_folder(self):
        path_mainFolder = self.path_mainFolder()
        path_rootFolder = path_mainFolder.replace('SCRIPTS/python/animUI', '')
        return path_rootFolder

    def path_SPL(self):
        path_assetPic   = '{0}PREF_files/SPL'.format(self.get_root_folder())
        return path_assetPic
    def path_iconAsset(self, project, asset):
        return self.path_SPL() + '/' + project + '/' + asset + '_default_pic.jpg'
    def path_iconDefault(self):
        path_icon = '{0}_icons/animUI_icons'.format(self.get_root_folder())
        return path_icon

    def path_modelShapesRoot(self):
        path_modelShapesRoot = '{0}PREF_files/animUI/model_shapes'.format(self.get_root_folder())
        return path_modelShapesRoot
    def path_modelShapes(self, project):
        path_assetPic =   '{0}/{1}'.format(self.path_modelShapesRoot(), project)
        return path_assetPic
    def path_modelShapesAsset(self, project, asset):
        return self.path_modelShapes(project) + '/animUI_model_' + asset + '.py'
    def path_modelShapesAssetUser(self, project, asset, user):
        return self.path_modelShapes(project) + '/animUI_model_' + asset + '_' + user + '.py'

    def path_spl_pref(self, project):
        path_spl_pref = '{0}PREF_files/SPL/{1}'.format(self.get_root_folder(), project)
        return path_spl_pref
    # ------------------------------------------------------------------------------------------
    # ------------------------------------------------------------------------------------------
    def get_charFromNS(self, namespace):
        '''
        Le nom a afficher sur le bouton personnage
        example =>      char_id0:...                  CHARS:char:id001:ForAnim:...
        a afficher :    char_id0:                      char:id001
        :param namespace:
        :return:
        '''
        return namespace
    def get_assetFromNS(self, name, namespace):
        '''
        Le nom de l'asset du personnage
        example =>       char_id0, asset = char
        :param namespace:
        :return:
        '''
        parts = name.split('_')
        asset = ''
        if len(parts) == 1 or not parts[-1].startswith('id'):  ## Si dans la scene de setup
            asset = self.get_charFromNS(namespace)
        elif parts[-1].startswith('id'):
            asset = '_'.join(parts[:-1])
        return asset
    def get_name_animSet(self):
        '''
        Defini le type de nom que doit avoir l'anim_set dans la scene d'anim
        example :      prod normale =    '*:anim_set'
                       prod minus   =    'CHARS:*:*:anim_set'
        :return:
        '''
        return '*:anim_set'
    # ------------------------------------------------------------------------------------------
    # ------------------------------------------------------------------------------------------
    def name_wonderUsers(self):
        '''
        Debloque l'acces a toutes les options aux personnes suivantes
        :return:
        '''
        return ('cgirard', 'simonreynaud')