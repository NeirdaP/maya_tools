from supa.tools import UITool, get_toolbox_for


class UVSnapshot(UITool):
    """
    <h3>UV Snapshot</h3>
    <h5>DESCRIPTION</h5>
    <p>
    </p>
    <h5>AUTHORS</h5>
    <p>
     Lam LE THANH - lam@supamonks.com
     Copyright (C) SUPAMONKS STUDIO

     The information in this file is provided for the exclusive use of the
     licensees of Trocadero Studio.  Such users have the right to use, modify,
     and incorporate this code into other products for purposes authorized
     by the Trocadero Studio license agreement, without fee.
     </p>

    <h5>VERSION</h5>
    <p>
    2 - ? - Work for "shad-render" and "Setup" and "Mod"
    - work for All scene, if is not a type "mod" "shadRender" or "Setup" save on User Folder
    </p>
    <p>
    2 - ? - change script name
    - work when you select a group ( before you had to select polygone objets only )
    </p>

    <p>
    2 - ? - convert script to python
    </p>

    <p>
    6 - ? - multiples UV tiles for UDIM
    </p>
    <p>
    7 - ? - rename UV file
    </p>

    <p>8 - ? - Add support for kabaret</p>
    """

    WINDOW_NAME = "UV Snapshot"

    def __init__(self, toolbox):
        super(UVSnapshot, self).__init__(toolbox)
        self.size_option_menu = ""
        self.format_option_menu = ""
        self.path_field = ""
        self.name_field = ""
        self.user_path = ""
        self.tile_check = ""
        self.title_check = ""
        self.progress_bar = ""
        self.min_u_field = ""
        self.min_v_field = ""
        self.max_u_field = ""
        self.max_v_field = ""

    @classmethod
    def compute_export_path(cls):
        import os
        path = os.path.join(UITool.compute_export_path(), "UV", cls.compute_export_basename())
        return path

    def title(self):
        return "UV Snapshot"

    def color(self):
        return 255, 48, 187

    def icon(self):
        return "uv_snapshot"

    def snapshot(self, *args):
        import maya.cmds as cmds
        import os

        size = cmds.optionMenuGrp(self.size_option_menu, q=True, v=True)
        format = cmds.optionMenuGrp(self.format_option_menu, q=True, v=True)
        export_path = cmds.textField(self.path_field, q=True, tx=True).strip() or self.compute_export_path()
        try:
            os.makedirs(export_path)
        except OSError:
            pass
        export_file = os.path.join(export_path, cmds.textFieldGrp(self.name_field, q=True, tx=True).strip())

        cmds.select(hi=True)
        selected_shapes = cmds.ls(sl=True, s=True)

        if not selected_shapes:
            raise RuntimeError("Please select shapes")

        cmds.select(selected_shapes)

        if cmds.checkBox(self.tile_check, q=True, v=True):
            minU_intField = cmds.intField('minU', q=True, v=True)
            minV_intField = cmds.intField('minV', q=True, v=True)
            maxU_intField = cmds.intField('maxU', q=True, v=True)
            maxV_intField = cmds.intField('maxV', q=True, v=True)

            NumU = maxU_intField - minU_intField
            NumV = maxV_intField - minV_intField
            stock_ftn = NumU + NumV - 1
            cmds.progressBar(self.progress_bar, e=True, maxValue=stock_ftn)

            for incV in range(minV_intField, maxV_intField):
                for incU in range(minU_intField, maxU_intField):
                    cmds.uvSnapshot(aa=True, n='%s.10_%s_%s.%s' % (export_file, incV, incU, format),
                                    xr=int(size), yr=int(size), uMin=incU, uMax=incU + 1, vMin=incV, vMax=incV + 1,
                                    o=True, ff=format)
                    cmds.progressBar(self.progress_bar, edit=True, step=1)
            cmds.progressBar(self.progress_bar, edit=True, step=1)
            result = cmds.confirmDialog(title='Confirm', message='Process Finish', button=['OK'])
            if result == 'OK':
                cmds.progressBar(self.progress_bar, edit=True, pr=0)
        else:
            cmds.uvSnapshot(aa=True, n='%s.%s' % (export_file, format), xr=int(size), yr=int(size), r=255, g=255, b=255,
                            o=True, ff=format)

    def open_folder(self, *args):
        import maya.cmds as cmds
        import os

        export_path = cmds.textField(self.path_field, q=True, tx=True).strip() or self.compute_export_path()
        os.startfile(export_path)

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds

        super(UVSnapshot, self).run(session, environment, context_oid)

        cmds.columnLayout(adj=True)

        # cmds.rowLayout(nc=4)
        self.size_option_menu = cmds.optionMenuGrp(label='Size', columnWidth=[2, 80], en=True, cc='')
        cmds.menuItem(label='512')
        cmds.menuItem(label='1024')
        cmds.menuItem(label='2048')
        cmds.menuItem(label='4096')
        cmds.menuItem(label='8192')
        cmds.optionMenuGrp(self.size_option_menu, e=True, sl=4)

        self.format_option_menu = cmds.optionMenuGrp(label='File Format', columnWidth=[2, 80], en=True, cc='')
        cmds.menuItem(label='jpg')
        cmds.menuItem(label='png')
        cmds.optionMenuGrp(self.format_option_menu, e=True, sl=2)

        cmds.columnLayout(adj=True)
        cmds.text(label="Export into folder:")
        self.path_field = cmds.textField('path', text=self.compute_export_path())
        self.name_field = cmds.textFieldGrp(label='Filename', tx='uv_snapshot')
        cmds.setParent('..')

        self.tile_check = cmds.checkBox('cbTile', l='Multiple UV Tiles')
        self.progress_bar = cmds.progressBar(maxValue=10)

        cmds.setParent('..')

        cmds.rowLayout(nc=8)

        cmds.text(l='MinU')
        self.min_u_field = cmds.intField('minU', w=30)
        cmds.text(l='MinV')
        self.min_v_field = cmds.intField('minV', w=30)
        cmds.text(l='MaxU')
        self.max_u_field = cmds.intField('maxU', v=1, w=30)
        cmds.text(l='MaxV')
        self.max_v_field = cmds.intField('maxV', v=1, w=30)

        cmds.setParent('..')

        cmds.columnLayout(adj=True)
        cmds.button(label='Snapshot', c=self.snapshot, bgc=[0.25, 0.7, 0.25])
        cmds.button(label='Open Folder', c=self.open_folder, bgc=[0.65, 0.75, 0.8])

        cmds.button(label='Close', c=self.close, bgc=[1, 0.5, 0.5])
        # Show Windows
        cmds.showWindow(self.win)
        # Resize Windows
        cmds.window(self.win, edit=True, e=200, h=True)


UVSnapshot(get_toolbox_for(__file__))

