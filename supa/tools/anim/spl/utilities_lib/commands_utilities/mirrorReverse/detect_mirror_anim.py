import maya.cmds

class detect_mirror_anim:
    def __init__(self):
        self.balise = ['DETECT MIRROR ANIM']

    def raw_name(self, obj):
        parts    = obj.split(':')
        raw_name = parts[-1]
        if len(parts) > 1:
            ns = ':'.join(parts[:-1]) + ':'
        else:
            ns = ''

        return [ns, raw_name]

    def mirror_side(self, obj):
        # side = obj[:2]
        side = ''
        if maya.cmds.objExists('%s.amSide' % (obj,)):
            side = maya.cmds.getAttr('%s.amSide' % (obj,), asString=True)
        else:
            side = obj[0]

        if side == 'l':
            return 'r'
        elif side == 'r':
            return 'l'
        elif side == 'c':
            return 'c'
        else:
            print('%s Did not recognised side for %s' % (self.balise,obj))
            return

    def mirror_anim(self, anim, getSide=False):
        raw_name = self.raw_name(anim)
        side     = self.mirror_side(raw_name[-1])
        if side and not raw_name[-1].startswith('ctl'):
            raw_mirror = '%s_%s' % (side, raw_name[-1][2:])
            mirror     = raw_name[0] + raw_mirror
            if getSide:
                return mirror, side
            else:
                return mirror
        else:
            print('%s No mirror found for %s' % (self.balise, anim))
            return

    def isolate_anim(self, list_obj):
        list_anim = []

        for obj in list_obj:
            if obj.endswith('_anim'):
                list_anim.append(obj)

        return list_obj

    def find_mirror_anims(self, list_anim):
        list_mirror = []

        for anim in list_anim:
            mirror = self.mirror_anim(anim)
            if mirror:
                list_mirror.append(mirror)

        return list_mirror