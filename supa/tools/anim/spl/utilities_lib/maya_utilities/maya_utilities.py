import maya.cmds as cmds
import maya.mel  as mel

class maya_utilities:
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

    # -- Namespace --
    #   -- List nampespaces
    def get_infoNS(self):
        return cmds.namespaceInfo(listNamespace=True)

    def get_reference(self, RN):
        return cmds.referenceQuery(RN, filename=True)

    # -- Animation --
    def copy_IEattr(self, node, obj_tmp, list_attr=None):
        toCopy = []
        if list_attr:
            toCopy = list_attr
        else:
            toCopy = cmds.listAttr(node, k=True, l=False)

        wrong_attr = []
        for attr in toCopy:
            if not cmds.objExists(obj_tmp + '.' + attr)   and   cmds.objExists(node + '.' + attr):
                try:
                    type_at = cmds.addAttr(node + '.' + attr, q=True, at=True)
                    if type_at == 'enum':
                        type_at = 'double'
                    cmds.addAttr(obj_tmp, ln=attr, at=type_at)
                    cmds.setAttr(obj_tmp + '.' + attr, k=True)
                    val = cmds.getAttr(node + '.' + attr)
                    cmds.setAttr(obj_tmp + '.' + attr, val)
                except:
                    wrong_attr.append(attr)

        return wrong_attr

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
            # print 'Cannot set ', obj + '.' + attr, ' to ', state
            pass

    def set_select(self, obj):
        cmds.select(obj, r=True)

    def set_deselect(self, obj):
        cmds.select(obj, d=True)

    def set_selectClear(self):
        cmds.select(cl=True)

    ### DO ###
    def do_warning(self, label):
        cmds.warning(label)
