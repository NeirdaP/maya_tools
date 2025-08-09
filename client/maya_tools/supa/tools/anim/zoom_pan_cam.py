from maya_tools.supa.tools import UITool, get_toolbox_for


class ZoomPanCam(UITool):
    """
    <h3>Zoom Pan Cam</h3>
    """

    WINDOW_NAME = "Zoom Pan Cam"

    def __init__(self, toolbox):
        super(ZoomPanCam, self).__init__(toolbox)
        self.overscan_field = ""
        self.horizontal_offset_field = ""
        self.vertical_offset_field = ""
        self.camera = ""

    def title(self):
        return "Zoom Pan Cam"

    def icon(self):
        return "cam"

    def color(self):
        return self.get_color('blue')
        # return 245, 222, 50

    def reset(self, *args):
        import maya.cmds as cmds

        cmds.setAttr(self.camera + '.overscan', 1)
        cmds.setAttr(self.camera + '.horizontalFilmOffset', 0)
        cmds.setAttr(self.camera + '.verticalFilmOffset', 0)

    @classmethod
    def get_current_camera(self):
        import maya.cmds as cmds

        model_panel = cmds.getPanel(wf=True)
        if cmds.getPanel(wf=True) not in cmds.getPanel(type='modelPanel'):
            raise RuntimeError("Please select a viewer !")
        camera = cmds.modelPanel(model_panel, q=True, camera=True)
        camera = (cmds.listRelatives(camera, allDescendents=True, fullPath=True) or []) + [camera]
        camera = [cmds.ls("%s" % c, cameras=True, long=True) for c in camera]
        camera = [c[0] for c in camera if c]
        if camera:
            camera = camera[0]
        else:
            camera = cmds.ls("*", cameras=True, long=True)[0]
        print(camera)
        return camera

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds
        try:
            self.camera = self.get_current_camera()
        except Exception as e:
            cmds.confirmDialog(title='Fail', message=e.message, button=['Ok'],
                               defaultButton='Ok', dismissString='Ok')
            return
        super(ZoomPanCam, self).run(session, environment, context_oid)

        w_width = 200
        w_height = 150
        cmds.window(self.win, e=True, w=w_width, h=w_height)

        cmds.columnLayout(adjustableColumn=True)

        form = cmds.columnLayout(adjustableColumn=True)
        cmds.text(w=w_width, h=20, l='Control', enableBackground=True, backgroundColor=(0.2, 0.2, 0.2),
                  fn='boldLabelFont')
        self.overscan_field = cmds.attrFieldSliderGrp(label="overscan", min=0.01, max=2,
                                                      at=self.camera+".overscan", parent=form)
        self.horizontal_offset_field = cmds.attrFieldSliderGrp(label="Horizontal Offset", min=-1, max=1,
                                                               at=self.camera+".horizontalFilmOffset", parent=form)
        self.vertical_offset_field = cmds.attrFieldSliderGrp(label="Vertical Offset", min=-1, max=1,
                                                             at=self.camera+".verticalFilmOffset", parent=form)
        cmds.setParent('..')
        cmds.separator(h=10)

        layout = cmds.columnLayout(adjustableColumn=True, columnAlign='center')
        cmds.button('RESET', w=w_width / 2, h=40, command=self.reset, parent=layout)

        # Show Windows
        cmds.showWindow(self.win)
        # Resize Windows
        cmds.window(self.win, edit=True)


ZoomPanCam(get_toolbox_for(__file__))
