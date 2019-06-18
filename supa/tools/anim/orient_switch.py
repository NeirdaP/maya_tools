from supa.tools import UITool, get_toolbox_for


class OrientSwitch(UITool):
    """
    <h3>Orient Switch</h3>
    <h5>Author</h5>
    <p>Victor Besseau</p>
    """
    
    WINDOW_NAME = "Orient Switch"
    LOCATOR_NAME = "__loc_orient_switch__"

    def __init__(self, toolbox):
        super(OrientSwitch, self).__init__(toolbox)
        self.control_field = ""
        self.ctrl_select = ""
        self.translate_check = ""
        self.rotate_check = ""
        self.scale_check = ""
        self.first_frame_field = ""
        self.last_frame_field = ""
        self.locator = ""

    def title(self):
        return "Orient <=>"

    def icon(self):
        return "orient_switch"

    def color(self):
        return 45, 45, 50

    def get_channels(self):
        import maya.cmds as cmds

        result = []
        if cmds.checkBox(self.translate_check, q=True, v=True):
            result.append('translate')
        if cmds.checkBox(self.rotate_check, q=True, v=True):
            result.append('rotate')
        if cmds.checkBox(self.scale_check, q=True, v=True):
            result.append('scale')
        return result

    def copy(self, *args):
        import maya.cmds as cmds

        if self.locator and cmds.objExists(self.locator):
            cmds.delete(self.locator)
        if cmds.objExists(self.LOCATOR_NAME):
            cmds.delete(self.LOCATOR_NAME)

        self.locator = cmds.spaceLocator(n=self.LOCATOR_NAME)[0]
        control = cmds.textField(self.control_field, q=True, text=True)
        constraint = cmds.parentConstraint(control, self.locator)

        first, last = cmds.floatFieldGrp(self.first_frame_field, q=True, value1=True), \
                      cmds.floatFieldGrp(self.last_frame_field, q=True, value1=True)

        for i in range(int(first), int(last)):
            cmds.currentTime(i)
            for item in self.get_channels():
                for axe in ['X', 'Y', 'Z']:
                    attr = '%s.%s%s' % (control, item, axe)
                    keys = cmds.keyframe(attr, query=True, time=(i, i+1))
                    if keys:
                        oldAttr = cmds.listAttr(self.locator)
                        cmds.setKeyframe(self.locator, attribute=item+axe)
                        newAttr = cmds.listAttr(self.locator)
                        for obj in newAttr:
                            if obj not in oldAttr:
                                blendP = '%s.%s' % (self.locator, obj)
                                cmds.setAttr(blendP, 1)
                                break
        cmds.delete(constraint)

    def paste(self, *args):
        import maya.cmds as cmds

        control = cmds.textField(self.control_field, q=True, text=True)

        first, last = cmds.floatFieldGrp(self.first_frame_field, q=True, value1=True), \
                      cmds.floatFieldGrp(self.last_frame_field, q=True, value1=True)

        for i in range(int(first), int(last)):
            cmds.currentTime(i)
            for item in self.get_channels():
                for axe in ['X', 'Y', 'Z']:
                    attr = '%s.%s%s' % (control, item, axe)
                    keys = cmds.keyframe(attr, query=True, time=(i, i+1))
                    if keys:
                        oldAttr = cmds.listAttr(control)
                        cmds.setKeyframe(control, attribute=item)
                        newAttr = cmds.listAttr(control)

                        for obj in newAttr:
                            if 'blendParent' in obj or obj not in oldAttr:
                                blendP = '%s.%s' % (control, obj)
                                cmds.setAttr(blendP, 1)
                                break
        cmds.delete(self.locator)

    def set_controls_from_selected(self, *args):
        import maya.cmds as cmds
        controls = cmds.ls(sl=True)
        if not controls:
            cmds.confirmDialog(title='Error',
                               message='<font color="red">Nothing selected !</font>',
                               button=['OK'], defaultButton='OK')
        else:
            cmds.textField(self.control_field, edit=True, text=controls[0])

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds

        super(OrientSwitch, self).run(session, environment, context_oid)

        w_width = 400
        w_height = 100
        cmds.window(self.win, e=True, w=w_width, h=w_height)

        main_layout = cmds.columnLayout(columnAlign='center')
        
        cmds.text(w=w_width, h=20, l='Control', enableBackground=True, backgroundColor=(0.2, 0.2, 0.2),
                  fn='boldLabelFont')

        ctrl_layout = cmds.rowColumnLayout(nc=2)
        self.control_field = cmds.textField(w=w_width / 1.5, parent=ctrl_layout)
        self.ctrl_select = cmds.button('Use Selected Control', w=w_width / 3, parent=ctrl_layout,
                                       command=self.set_controls_from_selected)
        cmds.setParent('..')
        cmds.separator(h=10)

        cmds.text(w=w_width, h=20, l='Channels', enableBackground=True, backgroundColor=(0.2, 0.2, 0.2),
                  fn='boldLabelFont', parent=main_layout)

        channelsLayout = cmds.rowLayout(nc=3, columnAlign3=('center', 'center', 'center'), parent=main_layout)

        self.translate_check = cmds.checkBox('Translate', parent=channelsLayout, v=1, w=w_width / 3)
        self.rotate_check = cmds.checkBox('Rotate', parent=channelsLayout, v=1, w=w_width / 3)
        self.scale_check = cmds.checkBox('Scale', parent=channelsLayout, v=1, w=w_width / 3)
        cmds.setParent('..')
        cmds.separator(h=10)

        cmds.text(w=w_width, h=20, l='Frame Range', enableBackground=True, backgroundColor=(0.2, 0.2, 0.2),
                  fn='boldLabelFont', parent=main_layout)

        range_layout = cmds.rowLayout(nc=2, columnAlign2=('center', 'center'))

        self.first_frame_field = cmds.floatFieldGrp(label='First Frame', parent=range_layout, w=w_width / 2,
                                                    columnAlign2=("left", "center"),
                                                    value1=cmds.playbackOptions(q=True, min=True))
        self.last_frame_field = cmds.floatFieldGrp(label='Last Frame', parent=range_layout, w=w_width / 2,
                                                   columnAlign2=("left", "center"),
                                                   value1=cmds.playbackOptions(q=True, max=True))

        cmds.setParent('..')
        cmds.separator(h=10)

        command_layout = cmds.rowColumnLayout(nc=2, parent=main_layout)
        cmds.button('COPY', w=w_width / 2, h=40, parent=command_layout, command=self.copy)
        cmds.button('PASTE', w=w_width / 2, h=40, parent=command_layout, command=self.paste)

        # Show Windows
        cmds.showWindow(self.win)
        # Resize Windows
        cmds.window(self.win, edit=True)


OrientSwitch(get_toolbox_for(__file__))
