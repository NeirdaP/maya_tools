from supa.tools import UITool, get_toolbox_for


class ImportRef(UITool):

    WINDOW_NAME = "Import Ref"

    def __init__(self, toolbox):
        super(ImportRef, self).__init__(toolbox)
        self.path_field = ""

    def icon(self):
        return "import_ref"

    def title(self):
        return "Imp. Ref"

    def color(self):
        return 30, 75, 25

    def load_reference(self, name, file_path):
        import maya.cmds as cmds

        new_nodes = cmds.file(
            file_path,
            reference=True,
            type="mayaAscii",
            namespace=name,
            returnNewNodes=True,
        )
        return new_nodes

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds

        # try:
        #     import shiboken
        # except ImportError:
        #     import shiboken2 as shiboken

        super(ImportRef, self).run(session, environment, context_oid)

        cmds.columnLayout(adj=True)
        cmds.button(
            label='Import Sphere Test', c=lambda *args: self.load_reference(
                'spheresTest',
                'T:/TOOLZ/SCRIPT/Maya/BDD/spheres_test/spheres_test_V01.ma'),
            bgc=[0.45, 0.45, 0.5])
        cmds.button(
            label='Import Cyclo', c=lambda *args: self.load_reference(
                'cyclo', 'T:/TOOLZ/SCRIPT/Maya/BDD/cyclo/cyclo_V01.ma'),
            bgc=[0.25, 0.55, 0.55])

        # Show Windows
        cmds.showWindow(self.win)
        # Resize Windows
        cmds.window(self.win, edit=True, e=200, h=True, width=200)


ImportRef(get_toolbox_for(__file__))
