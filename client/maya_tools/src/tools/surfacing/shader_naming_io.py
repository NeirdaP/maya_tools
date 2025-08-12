# Standard Libraries
import os
import tempfile
import json

# Core
from smks_core.src.maya.nodes.naming.utils import (
    remove_namespaces_from_maya_name)
from smks_core.src.maya.surfacing.shading import (get_shaders_assignations,
                                                  get_shaders_from_objects,
                                                  assign_shader)

# Maya Tools
from maya_tools.src.tools import UITool, get_toolbox_for


JSON_BUFFER_FILENAME = 'smks_shading.json'


def json_buffer_file_path():
    return os.path.join(tempfile.gettempdir(), JSON_BUFFER_FILENAME)


def export_shader(geometries, export_file):
    import maya.cmds as cmds


    result = dict()
    for shader, assignations in list(
            get_shaders_assignations(geometries)[0].items()):
        print(shader)
        result[shader] = list()
        for assigned in assignations:
            assigned = cmds.ls(assigned)[0]
            result[shader].append(remove_namespaces_from_maya_name(assigned))

    print(result)
    json_buffer = export_file or json_buffer_file_path()
    with open(json_buffer, 'w') as fp:
        json.dump(result, fp)


def execute_export(*args):
    import maya.cmds as cmds
    from smks_core.src.maya.nodes.dag.shapes.get.pymel import get_children_shapes

    current_selection = cmds.ls(selection=True)
    current_selection = [str(o)
                         for o in get_children_shapes(current_selection)]

    if not current_selection:
        cmds.confirmDialog(title='Error', message="Please select a mesh",
                           button=['OK'])
        return

    start_file = json_buffer_file_path()
    export_file = cmds.fileDialog2(
        fileFilter="*.json",
        caption="Export Shader",
        fileMode=0,
        okCaption="Export",
        startingDirectory=os.path.dirname(start_file),
        selectFileFilter=os.path.basename(start_file)
    )
    if export_file:
        export_shader(current_selection, export_file[0])


def import_shaders(file):
    import maya.cmds as cmds

    # import tempfile
    import json

    json_buffer = file or json_buffer_file_path()
    with open(json_buffer) as fp:
        result = json.load(fp)

    renaming = dict()
    visited = set()

    print((list(result.items())))

    for shader, assignations in list(result.items()):
        assignations = cmds.ls(assignations)
        if assignations:
            print(assignations)
            original_shaders = get_shaders_from_objects(assignations)
            if original_shaders:
                original = original_shaders[0]
                if original in visited:
                    print(("Duplicate %s" % original))
                    original = cmds.duplicate(original)[0]
                    assign_shader(original, assignations)
                renaming[original] = shader
                visited.add(original)

    if renaming:
        result_info = []
        for original, new in list(renaming.items()):
            print(("renaming %s -> %s" % (original, new)))
            try:
                cmds.rename(original, new)
            except RuntimeError as e:
                result_info.append("ERROR %s -> %s (%s)" % (original, new, e))
            result_info.append("%s -> %s" % (original, new))
        cmds.confirmDialog(
            title='Success',
            message='Following shaders has been renamed:\n%s' % '\n'.join(
                result_info),
            button=['Ok'], cancelButton='Ok', dismissString='Ok')
    else:
        cmds.confirmDialog(
            title='Error', message='Cannot find any shaders to rename',
            button=['Ok'], cancelButton='Ok', dismissString='Ok')


def execute_import(*args):
    import maya.cmds

    start_file = json_buffer_file_path()
    result = maya.cmds.fileDialog2(
        fileFilter="*.json",
        caption="Import Shader",
        fileMode=4,
        okCaption="Import",
        startingDirectory=os.path.dirname(start_file),
        selectFileFilter=os.path.basename(start_file)
    )
    if result:
        import_shaders(result[0])


class ShaderNamingIO(UITool):
    """
    <h3>Shader Naming Input Output</h3>
    <h5>DESCRIPTION</h5>
    Copie les noms de shaders pour renommer les shaders dans une autre scene
    <p>
    </p>
    <h5>AUTHORS</h5>
    <p>
     Firegreen
     Copyright (C) SUPAMONKS STUDIO

     The information in this file is provided for the exclusive use of the
     licensees of Trocadero Studio.  Such users have the right to use, modify,
     and incorporate this code into other products for purposes authorized
     by the Trocadero Studio license agreement, without fee.
     </p>
    """

    WINDOW_NAME = "Shader Naming I/O"

    def __init__(self, toolbox):
        super(ShaderNamingIO, self).__init__(toolbox)
        self.path_field = ""

    @classmethod
    def compute_export_path(cls):
        return json_buffer_file_path()

    def title(self):
        return "Shader Naming"

    def color(self):
        return 48, 75, 225

    def icon(self):
        return "shader_rnm"

    def open_folder(self, *args):
        import maya.cmds as cmds
        import os

        export_path = cmds.textField(
            self.path_field, q=True, tx=True).strip() or \
            self.compute_export_path()
        os.startfile(export_path)

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds

        super(ShaderNamingIO, self).run(session, environment, context_oid)
        # formLayout
        formL = cmds.formLayout()
        # tabLayout
        tabL = cmds.tabLayout(innerMarginWidth=2, innerMarginHeight=2)
        cmds.formLayout(
            formL, edit=True,
            attachForm=(
                (tabL, 'top', 0), (tabL, 'left', 0), (tabL, 'bottom', 0),
                (tabL, 'right', 0)))

        # columnLayout
        exportColumnL = cmds.columnLayout(
            columnAttach=('both', 0), rowSpacing=10, columnWidth=300)
        cmds.text(
            label='Select objects for which you want to export shaders names.',
            align='left')
        cmds.button(label='Export', command=execute_export)
        cmds.setParent('..')

        # columnLayout
        importColumnL = cmds.columnLayout(
            columnAttach=('both', 0), rowSpacing=10, columnWidth=300)
        cmds.button(label='Import', command=execute_import)

        cmds.setParent('..')

        cmds.tabLayout(
            tabL, edit=True, tabLabel=(
                (exportColumnL, 'Export Shader'),
                (importColumnL, 'Import Shader')))

        # Show Windows
        cmds.showWindow(self.win)
        # Resize Windows
        cmds.window(self.win, edit=True, e=200, h=True)


ShaderNamingIO(get_toolbox_for(__file__))
