import maya.cmds as cmds

class snap_to:
    def get_transform_values(self, obj):
        transT = cmds.xform(obj, q=True, ws=True, t=True)
        transR = cmds.xform(obj, q=True, ws=True, ro=True)
        return transT + transR
    def get_custom_values(self, obj):
        attrs = cmds.listAttr(obj, u=True, k=True, ud=True)
        data_attrs = {}
        for at in attrs:
            curAttr = obj + '.' + at
            if not cmds.addAttr(curAttr, q=True, h=True) and not cmds.addAttr(curAttr, q=True, at=True) == 'typed':
                value = cmds.getAttr(curAttr)
                data_attrs[at] = value
        return data_attrs

    def memorize_transform(self, obj):
        self.transform_values = self.get_transform_values(obj)
    def get_memorized_transform(self):
        return self.transform_values
    def memorize_custom_values(self, obj):
        self.data_custom_values = self.get_custom_values(obj)
    def get_memorized_custom_values(self):
        return self.data_custom_values

    def get_transform_from_frame(self, obj, toNext=False, toPrevious=False):
        frame = 0.0
        obj_tmp = cmds.group(n="toSnap_tmp", em=True)
        cmds.parentConstraint(obj, obj_tmp, mo=False)
        if toNext:
            frame = cmds.findKeyframe(obj, w='next')
        elif toPrevious:
            frame = cmds.findKeyframe(obj, w='previous')

        transT = list(cmds.getAttr(obj_tmp + '.t', t=frame)[0])
        transR = list(cmds.getAttr(obj_tmp + '.r', t=frame)[0])

        cmds.delete(obj_tmp)
        return transT + transR

    def do_snap(self, obj, transform):
        cmds.xform(obj, ws=True, t =(transform[0], transform[1], transform[2]))
        cmds.xform(obj, ws=True, ro=(transform[3], transform[4], transform[5]))

    def do_snap_customAttr(self, obj, data_attr):
        for at in list(data_attr.keys()):
            value = data_attr[at]
            curAttr = obj + '.' + at
            if cmds.objExists(curAttr) and not cmds.getAttr(curAttr, l=True):
                cmds.setAttr(curAttr, value)
                # cmds.setKeyframe(obj, at=at)

    def from_snapper(self, snapper, target):
        transform = self.get_transform_values(snapper)
        self.do_snap(target, transform)

    def do_contraint(self, snapper, obj_tmp):
        cmds.parentConstraint(snapper, obj_tmp, mo=False)


    ## Snap to...
    def last_selection(self):
        sel = cmds.ls(sl=True)
        if sel:
            snapper = sel[-1]
            targets = sel[:-1]
            for t in targets:
                self.from_snapper(snapper, t)

    def frame_fromLastSelected(self, toNext=False, toPrevious=False):
        sel       = cmds.ls(sl=True)
        snapper   = sel[-1]
        transform = self.get_transform_from_frame(snapper, toNext=toNext, toPrevious=toPrevious)
        cmds.select(sel, r=True)
        for obj in sel:
            cmds.setKeyframe(obj, at='translate')
            cmds.setKeyframe(obj, at='rotate')
            self.do_snap(obj, transform)

    def copy_transformFromLastSelected(self):
        obj = cmds.ls(sl=True)[-1]
        self.memorize_transform(obj)
    def paste_transform(self, obj=None):
        if self.transform_values:
            sel = cmds.ls(sl=True)
            for obj in sel:
                self.do_snap(obj, self.transform_values)

    def copy_customFromLastSelected(self):
        obj = cmds.ls(sl=True)[-1]
        self.memorize_transform(obj)
        self.memorize_custom_values(obj)
    def paste_custom(self, obj=None):
        if self.data_custom_values:
            sel = cmds.ls(sl=True)
            for obj in sel:
                self.do_snap(obj, self.transform_values)
                self.do_snap_customAttr(obj, self.data_custom_values)