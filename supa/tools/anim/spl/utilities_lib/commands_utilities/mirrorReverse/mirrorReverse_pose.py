import detect_mirror_anim
reload(detect_mirror_anim)

detect_mirror = detect_mirror_anim.detect_mirror_anim()


import maya.cmds


class mirrorReverse_pose:
    def __init__(self):
        self.side_l = 'l'
        self.side_r = 'r'
        self.side_c = 'c'
        self.ns_facial = 'facial:'

        self.balise = '[MIRROR REVERSE POSE]'

        self.attr_facial_scale = 'scaleNeg'

    def mirrorReverse(self, doReverse=False, mirrorLtoR=False, mirrorRtoL=False):
        sel = maya.cmds.ls(sl=True)
        # ----------------------------------------------------
        if not sel:
            print '%s Nothing is selected' % (self.balise,)
            return
        # ----------------------------------------------------
        # Make a new list with controllers only
        list_anim = detect_mirror.isolate_anim(sel)

        # ----------------------------------------------------
        if not list_anim:
            print '%s No controllers found in selection' % (self.balise,)
            return
        # ----------------------------------------------------
        # Remove one side in selection
        list_anim_clean = []
        list_to_remove  = []
        sideToRemove    = ''

        if doReverse:
            sideToRemove = self.side_r
        else:
            if mirrorLtoR:
                sideToRemove = self.side_r
            elif mirrorRtoL:
                sideToRemove = self.side_l

        for anim in list_anim:
            mirror_anim = self.remove_side(sideToRemove, anim)
            if mirror_anim:
                list_to_remove.append(mirror_anim)

        list_anim_clean = list(set(list_anim) - set(list_to_remove))

        # ----------------------------------------------------
        # Do mirror or reverse
        for anim in list_anim_clean:
            var_names = detect_mirror.mirror_anim(anim, getSide=True)
            if var_names:
                mirror_anim, side = var_names[0], var_names[1]
                data_attr_anim    = self.get_attribute_values(anim)

                if doReverse and side:
                    data_attr_mirr = self.get_attribute_values(mirror_anim)
                    self.set_attribute_values(anim, data_attr_mirr)

                self.set_attribute_values(mirror_anim, data_attr_anim)

    def remove_side(self, sideToRemove, anim):
        mirror_anim = detect_mirror.mirror_anim(anim)
        if not mirror_anim:
            return False

        raw_name    = detect_mirror.raw_name(mirror_anim)

        if raw_name[-1].startswith(sideToRemove):
            return mirror_anim
        else:
            return False

    def get_attribute_values(self, obj):
        data_attr    = {}
        all_attr = maya.cmds.listAttr(obj, k=True, u=True, v=True)

        for attr in all_attr:
            obj_attr = '%s.%s' % (obj, attr)
            typ_attr = maya.cmds.getAttr(obj_attr, type=True)
            if not maya.cmds.getAttr(obj_attr, l=True)  and not typ_attr == 'string':
                value = maya.cmds.getAttr(obj_attr)
                data_attr[attr] = value

        return data_attr

    def set_attribute_values(self, obj, data_attr):
        raw_name = detect_mirror.raw_name(obj)
        side     = detect_mirror.mirror_side(raw_name[-1])

        for attr, value in data_attr.items():
            obj_attr = '%s.%s' % (obj, attr)

            if self.ns_facial in raw_name[0]:
                if maya.cmds.objExists('%s.%s' % (obj, self.attr_facial_scale)):
                    value = self.facial_values_2(attr, value)
                else:
                    value = self.facial_values_1(attr, value)
            else:
                if 'arm' in obj  and  obj.endswith('ik_anim'):
                    value = self.arm_ik_values(attr, value, side)

                elif 'foot' in obj  and  obj.endswith('ik_anim'):
                    value = self.leg_ik_values(attr, value)

                elif (side == self.side_l or side == self.side_r) and not  obj.endswith('ik_anim'):
                    value = self.side_values(attr, value)

                elif side == self.side_c:
                    value = self.center_values(attr, value)


            try:
                maya.cmds.setAttr(obj_attr, value)
            except:
                pass

    def arm_ik_values(self, attr, value, side):
        new_value = 0
        if attr == 'translateX'  or  attr == 'rotateY'  or  attr == 'rotateZ':
            new_value = - value
        elif attr == 'rotateX':
            if side == self.side_r:
                new_value = value - 180
            elif side == self.side_l:
                new_value = value + 180
        else:
            new_value = value

        return new_value

    def leg_ik_values(self, attr, value):
        new_value = 0
        if attr == 'translateX' or attr == 'rotateY' or attr == 'rotateZ':
            new_value = - value
        else:
            new_value = value

        return new_value

    def side_values(self, attr, value):
        new_value = 0
        if attr.startswith('translate'):
            new_value = - value
        else:
            new_value = value

        return new_value

    def center_values(self, attr, value):
        new_value = 0
        if attr == 'translateZ' or attr == 'rotateX' or attr == 'rotateY':
            new_value = - value
        else:
            new_value = value
        return new_value

    def facial_values_1(self, attr, value):
        # normal orientation
        return self.leg_ik_values(attr, value)

    def facial_values_2(self, attr, value):
        # scale -1
        return self.center_values(attr, value)