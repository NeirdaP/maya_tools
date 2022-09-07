import maya.cmds as cmds
import maya.mel  as mel

class animUI_mayaUtilities:
    ### CREATE ###
    ### GET ###
    # -- General --
    def get_listFromName(self, name):
        return cmds.ls(name)

    def get_selection(self):
        return cmds.ls(sl=True)

    def get_allDescendant(self, parent, type_obj):
        return cmds.listRelatives(parent, ad=True, type=type_obj)

    def get_children(self, parent, type_obj):
        return cmds.listRelatives(parent, c=True, type=type_obj)

    def get_parentCtrstObj(self, obj):
        ctrst = obj + '_parentConstraint1'
        co    = cmds.listConnections(ctrst + '.target[0].targetParentMatrix', p=True)[0]
        parent_obj = co.split('.')[0]
        return parent_obj

    # -- Scene --
    def get_sceneName(self):
        return cmds.file(q=True, sn=True)

    def get_SNParts(self):
        parts = self.get_sceneName().split('/')
        return parts

    def get_project(self):
        return self.get_SNParts()[2]

    def get_assetName(self):
        asset = self.get_SNParts()[-1]
        return asset

    def get_assetChar(self):
        asset = self.get_assetName().split('_')
        char  = asset[0]
        return char

    def get_asset_from_sn(self):
        scene = self.get_assetName()
        parts_1 = scene.split('=')
        if 'setup' in parts_1[-1] or 'for-anim' in parts_1[-1]:
            asset   = parts_1[-1].replace('_setup.ma', '')
            return asset
        else:
            return

    # -- Namespace --
    # -- Char namespace
    def get_listChars(self, to_search):
        '''
        Return only "asset:id00#"
        :return:
        '''
        all_anim_set = cmds.ls(to_search)
        list_chars =[]

        if all_anim_set:
            for set in all_anim_set:
                parts = set.split(':')
                asset = ':'.join(parts[:-1]) + ':'
                list_chars.append(asset)
        return list_chars

    def get_NS(self, char):
        ns = ''
        if char:
            ns = char
        return ns

    def get_selectedNS(self):
        sel = cmds.ls(sl=True)
        ns = ''
        if sel:
            parts = sel[-1].split(':')
            if len(parts) > 1:
                ns = ':'.join(parts[:-1]) + ':'
        return ns

    def get_selectedAssetId(self):
        ns        = self.get_selectedNS()
        name_char = ns
        return name_char

    def get_charRoot(self, ns):
        real_ns = self.get_NS(ns)
        automonk_grp = '{0}autoMonk_grp'.format(real_ns)
        if not cmds.objExists(automonk_grp):
            cmds.warning('{0} does not exists. Hence, could not find root group'.format(automonk_grp))
        root    = cmds.listRelatives(automonk_grp, p=True, f=True)[0]
        return root


    # def get_allCharsRoot(self, to_search):
    #     allRoot = []
    #     for char in self.get_listChars(to_search):
    #         root = self.get_charRoot(char)
    #         allRoot.append(root)
    #     return allRoot

    #   -- List nampespaces
    def get_infoNS(self):
        return cmds.namespaceInfo(listNamespace=True)

    def get_reference(self, RN):
        return cmds.referenceQuery(RN, filename=True)


    ### CHECK ###
    def check_exists(self, obj):
        if cmds.objExists(obj):
            return True
        else:
            return False

    def check_attrState(self, obj, attr):
        return cmds.getAttr(obj + '.' + attr)

    ### SET ###
    def set_attribut(self, obj, attr, state):
        try:
            cmds.setAttr(obj + '.' + attr, state)
        except:
            print('Cannot set ', obj + '.' + attr, ' to ', state)

    def set_select(self, obj):
        cmds.select(obj, r=True)

    def set_deselect(self, obj):
        cmds.select(obj, d=True)

    def set_selectClear(self):
        cmds.select(cl=True)

    ### DO ###
    def do_warning(self, label):
        cmds.warning(label)
