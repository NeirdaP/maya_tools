from maya_tools.src.tools.abstract.ui_tool import UITool
from smks_core.src.maya.core.file_utils import compute_export_basename
from smks_core.api._services import (export_fbx, export_abc, export_obj,
                                     compute_export_path)


class ExportType:
    OBJ = 0
    ABC = 1
    FBX = 2


class ExportMeshTool(UITool):

    WINDOW_NAME = "Export Mesh"

    def __init__(self):
        super().__init__()
        self.path_field = ""

    @staticmethod
    def compute_export_path():
        import os
        return os.path.join(compute_export_path(), "Mesh",
                            compute_export_basename())

    @property
    def icon_name(self):
        return "export_mesh"

    def title(self):
        return "Exp. Mesh"

    def color(self):
        return 30, 75, 25

    def export_mesh(self, format):
        import os
        import maya.cmds as cmds

        export_path = cmds.textField(
            self.path_field, q=True,
            tx=True).strip() or self.compute_export_path()
        try:
            os.makedirs(export_path)
        except OSError:
            pass
        selobjects = cmds.ls(sl=True, long=True)

        export = export_obj
        if format == ExportType.ABC:
            export = export_abc
        elif format == ExportType.FBX:
            export = export_fbx

        exported = []
        errors = []
        for obj in selobjects:
            export_file = os.path.join(
                export_path, obj.rsplit(':', 1)[-1].rsplit('|', 1)[-1])
            try:
                export(obj, export_file)
            except RuntimeError as e:
                errors.append((export_file, e.message))
            else:
                exported.append(export_file)
        if errors:
            cmds.confirmDialog(
                title='Export',
                message='Error occurred.\nErrors:\n%s' % '\n'.join(
                    ["%s: %s" % (file, error) for file, error in errors]),
                button=['Ok'], defaultButton='Ok')
        if exported:
            cmds.confirmDialog(
                title='Export',
                message='Export done.\nExported:\n%s' % '\n'.join(exported),
                button=['Ok'], defaultButton='Ok')

    def open_output_folder(self, *args):
        import os
        import maya.cmds as cmds

        export_path = cmds.textField(
            self.path_field, q=True,
            tx=True).strip() or self.compute_export_path()
        os.startfile(export_path)

    def run(self):
        import maya.OpenMayaUI as omUI
        import maya.cmds as cmds
        from qtpy.QtWidgets import QPushButton

        # Core - Qt
        from smks_core.src.qt.utils import get_wrap_instance

        # 1. Handle Shiboken (for wrapInstance)
        wrapInstance = get_wrap_instance()

        super().run()

        cmds.columnLayout(adj=True)
        cmds.text(label="Export into folder:")
        self.path_field = cmds.textField('path',
                                         text=self.compute_export_path())

        cmds.setParent('..')

        cmds.columnLayout(adj=True)
        cmds.button(
            label='Export Mesh to OBJ',
            c=lambda *args: self.export_mesh(ExportType.OBJ),
            bgc=[0.45, 0.45, 0.5])
        abc_button = cmds.button(
            label='Export Mesh to ABC',
            c=lambda *args: self.export_mesh(ExportType.ABC),
            bgc=[0.14, 0.15, 0.13])
        cmds.button(
            label='Export Mesh to FBX',
            c=lambda *args: self.export_mesh(ExportType.OBJ),
            bgc=[0.25, 0.55, 0.55])
        cmds.button(
            label='Open Folder',
            c=self.open_output_folder, bgc=[0.65, 0.75, 0.8])

        bt = wrapInstance(int(omUI.MQtUtil.findControl(abc_button)),
                          QPushButton)
        bt.setStyleSheet('QPushButton {color: #789AB6}')

        # Show Windows
        cmds.showWindow(self.win)
        # Resize Windows
        cmds.window(self.win, edit=True, w=200, h=True)
