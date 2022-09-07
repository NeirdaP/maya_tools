from supa.tools import UITool, get_toolbox_for


class EXPORT_TYPE(object):

    OBJ = 0
    ABC = 1
    FBX = 2


class ExportMesh(UITool):

    WINDOW_NAME = "Export Mesh"

    def __init__(self, toolbox):
        super(ExportMesh, self).__init__(toolbox)
        self.path_field = ""

    @classmethod
    def compute_export_path(cls):
        import os
        return os.path.join(
            UITool.compute_export_path(), "Mesh",
            cls.compute_export_basename())

    def icon(self):
        return "export_mesh"

    def title(self):
        return "Exp. Mesh"

    def color(self):
        return 30, 75, 25

    def export_obj(self, object, file_path):
        import maya.cmds as cmds
        if not file_path.endswith(".obj"):
            file_path = file_path + ".obj"
        cmds.loadPlugin("objExport.mll")
        original_name = cmds.file(q=True, sn=True)
        cmds.file(rename=file_path)
        cmds.select(object)
        try:
            print((
                cmds.file(
                    file_path, force=True, exportSelected=True,
                    type="OBJexport", op="groups=0;"
                )
            ))
        except RuntimeError as e:
            print(e)
        cmds.file(rename=original_name)

    def export_abc(self, object, file_path):
        import maya.cmds as cmds
        import os
        import shutil

        if not file_path.endswith(".abc"):
            file_path = file_path + ".abc"
        cmds.loadPlugin("AbcExport")  # LOAD PLUGIN
        cmds.select(object)
        alembic = cmds.AbcExport(
            verbose=True, j="-sl -file %r" % os.path.basename(file_path))
        shutil.copyfile(alembic, file_path)

    def export_fbx(self, object, file_path):
        import pymel.core as pm
        import maya.cmds as cmds

        if not file_path.endswith(".fbx"):
            file_path = file_path + ".fbx"
        cmds.loadPlugin("fbxmaya")  # LOAD PLUGIN
        cmds.select(object)
        pm.mel.FBXExport(f=file_path, s=True)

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
        selobjects = cmds.ls(sl=True, int=True)

        export = self.export_obj
        if format == EXPORT_TYPE.ABC:
            export = self.export_abc
        elif format == EXPORT_TYPE.FBX:
            export = self.export_fbx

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

    def run(self, session, environment, context_oid):
        import maya.OpenMayaUI as omUI
        import maya.cmds as cmds
        from qtpy import QtWidgets
        try:
            import shiboken
        except ImportError:
            import shiboken2 as shiboken

        super(ExportMesh, self).run(session, environment, context_oid)

        cmds.columnLayout(adj=True)
        cmds.text(label="Export into folder:")
        self.path_field = cmds.textField(
            'path', text=self.compute_export_path())

        cmds.setParent('..')

        cmds.columnLayout(adj=True)
        cmds.button(
            label='Export Mesh to OBJ',
            c=lambda *args: self.export_mesh(EXPORT_TYPE.OBJ),
            bgc=[0.45, 0.45, 0.5])
        abc_button = cmds.button(
            label='Export Mesh to ABC',
            c=lambda *args: self.export_mesh(EXPORT_TYPE.ABC),
            bgc=[0.14, 0.15, 0.13])
        cmds.button(
            label='Export Mesh to FBX',
            c=lambda *args: self.export_mesh(EXPORT_TYPE.OBJ),
            bgc=[0.25, 0.55, 0.55])
        cmds.button(
            label='Open Folder',
            c=self.open_output_folder, bgc=[0.65, 0.75, 0.8])

        bt = shiboken.wrapInstance(
            int(omUI.MQtUtil.findControl(abc_button)), QtWidgets.QPushButton)
        bt.setStyleSheet('QPushButton {color: #789AB6}')

        # Show Windows
        cmds.showWindow(self.win)
        # Resize Windows
        cmds.window(self.win, edit=True, w=200, h=True)


ExportMesh(get_toolbox_for(__file__))
