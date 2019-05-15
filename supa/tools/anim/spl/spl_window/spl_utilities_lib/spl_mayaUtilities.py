import maya.cmds as cmds

class spl_mayaUt:
    def selection(self):
        return cmds.ls(sl=True)

    def get_scene_name(self):
        return cmds.file(q=True, sn=True)

    def get_project_from_sn(self):
        sn = self.get_scene_name()
        if sn:
            parts   = sn.split('/')
            project = parts[2]
            return project
        else:
            return None

    def get_asset_from_sn(self):
        sn = self.get_scene_name()
        if sn and ('setup.ma' in sn or 'for-anim.ma' in sn):
            parts_1 = sn.split('/')
            parts_2 = parts_1[-1].split('=')
            parts_3 = parts_2[-1].split('_')
            asset   = '_'.join(parts_3[:-1])
            return asset
        else:
            return None

    def get_objOrNS(self, obj, parameter):
        parts = obj.split(':')
        nameSpace, cleanName = '', parts[-1]

        if len(parts) > 1:
            nameSpace = ':'.join(parts[:-1])
            cleanName = parts[-1]

        if parameter == 0:
            return nameSpace + ':'
        elif parameter == 1:
            return cleanName

    def get_selectedCharNS(self):
        sel = cmds.ls(sl=True)
        all_chars = []
        for obj in sel:
            parts = obj.split(':')
            if len(parts) > 1:
                char  = parts[0]
                all_chars.append(char)
        return all_chars

    def get_timelineStart(self):
        return cmds.playbackOptions(q=True, minTime=True)

    def get_timeline(self):
        start_fr = cmds.playbackOptions(q=True, minTime=True)
        end_fr = cmds.playbackOptions(q=True, maxTime=True)
        return [start_fr, end_fr]

    ## GET SCENE NAME
    def getSNparts(self):
        scenePath = cmds.file(q=True, sn=True)
        parts = scenePath.split('/')
        return parts

    ## Print Error
    def printWarning(self, label):
        cmds.warning(label)
    def printError(self, label):
        cmds.error(label)