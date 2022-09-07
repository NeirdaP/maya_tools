from supa.tools import UITool, get_toolbox_for


class OrientSwitch(UITool):
    """
    <h3>Orient Switch</h3>
    <h5>Author</h5>
    <p>Victor Besseau</p>
    """

    WINDOW_NAME = "Orient_Switch"

    def __init__(self, toolbox):
        super(OrientSwitch, self).__init__(toolbox)
        self.control_field = ""
        self.use_selected_box = ""
        self.translate_check = ""
        self.rotate_check = ""
        self.scale_check = ""
        self.first_frame_field = ""
        self.last_frame_field = ""
        self.data = []

    def title(self):
        return "Orient <=>"

    def icon(self):
        return "orient_switch"

    def color(self):
        return self.get_color('blue')
        # return 45, 45, 50

    def get_channels(self):
        import maya.cmds as cmds

        result = []
        if cmds.checkBox(self.translate_check, q=True, v=True):
            result.append('translation')
        if cmds.checkBox(self.rotate_check, q=True, v=True):
            result.append('rotation')
        if cmds.checkBox(self.scale_check, q=True, v=True):
            result.append('scale')
        return result

    def get_target(self):
        import maya.cmds as cmds

        if cmds.checkBox(self.use_selected_box, q=True, value=True):
            controls = cmds.ls(sl=True)
            cmds.textField(self.control_field, edit=True, text=controls[0], editable=False)

        return cmds.textField(self.control_field, q=True, text=True)

    def copy(self, *args):
        import maya.cmds as cmds

        control = self.get_target()

        first, last = cmds.floatFieldGrp(self.first_frame_field, q=True, value1=True), \
                      cmds.floatFieldGrp(self.last_frame_field, q=True, value1=True)
        self.data = []

        frames = cmds.keyframe(control, query=True, time=(first, last))
        if not frames:
            cmds.confirmDialog(title='Fail', message="No keyframes found", button=['Ok'],
                               defaultButton='Ok', dismissString='Ok')
            return

        for frame in set(frames):
            cmds.currentTime(frame)
            transforms = dict()
            for channel in self.get_channels():
                transforms[channel] = cmds.xform(control, q=True, ws=True, **{channel: True})
            self.data.append((frame, transforms))
        print(("COPY:", self.data))

    def paste(self, *args):
        import maya.cmds as cmds

        control = self.get_target()

        if not self.data:
            cmds.confirmDialog(title='Fail', message="No keyframes have been copied !", button=['Ok'],
                               defaultButton='Ok', dismissString='Ok')
            return
        print(("PASTE:", self.data))
        for frame, transforms in self.data:
            cmds.currentTime(frame)
            for channel in self.get_channels():
                cmds.xform(control, ws=True, **{channel: transforms[channel]})

    def handle_use_selected_checkbox(self, *args):
        import maya.cmds as cmds
        if args[0]:
            controls = cmds.ls(sl=True)
            cmds.textField(self.control_field, edit=True, text=controls[0], editable=False)
        else:
            cmds.textField(self.control_field, edit=True, editable=True)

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
        self.control_field = cmds.textField(w=w_width * 3/5, parent=ctrl_layout, editable=False)
        self.use_selected_box = cmds.checkBox('Use Selected', w=w_width*2/5, parent=ctrl_layout,
                                              changeCommand=self.handle_use_selected_checkbox, value=True)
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
