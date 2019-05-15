import maya.cmds as cmds

class anim_IE_utilities:
    def get_nameAnim(self, anim, hierarchie=True, ns=False):
        name_anim = ''
        if hierarchie:
            if cmds.nodeType(anim) == 'transform':
                fp    = cmds.listRelatives(anim, f=True)
                parts = [anim]
                if fp:
                    parts = fp[0].split('|')
                name_anim = '|'.join(parts[:-1])
            else:
                rawName   = anim.split('|')[-1]
                fp        = cmds.listRelatives(anim, f=True, ap=True)
                parts     = fp[0].split('|')
                name_anim = '|'.join(parts + [rawName])
        else:
            parts_1   = anim.split('|')
            # parts = anim.split(':')
            # name_anim = parts[0]
            if not ns:
                parts_2 = parts_1[-1].split(':')
                name_anim = parts_2[-1]
            else:
                name_anim = parts_1[-1]
        return name_anim