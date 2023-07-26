from smks_core.logging import LOGGER

from supa.tools import UITool, get_toolbox_for
import os

DK_SHADER_namespace = "DK_SHADER"


def get_shapes(obj):
    import maya.cmds as cmds
    return cmds.filterExpand(obj, expand=True, selectionMask=12, fullPath=True) or []  # 12 = Polygon


def get_faces(obj):
    import maya.cmds as cmds
    return cmds.filterExpand(obj, expand=False, selectionMask=34, fullPath=True) or []  # 34 = Subdivision Mesh Faces


def get_shading_groups(objects):
    import maya.cmds as cmds

    """ Returns the shadingEngine list of a shader list """
    shading_groups = set()
    for obj in objects:
        try:
            shading_group = cmds.listConnections(obj, source=False, destination=True, type="shadingEngine")
            if not shading_group:
                raise RuntimeError()
            shading_groups = shading_groups.union(shading_group)
        except Exception as e:
            LOGGER.warning("%s is not linked to a surfacing engine (%r)" % (obj, e))
    return shading_groups


def find_scene_object(node):
    import maya.cmds as cmds

    # if importation UP (setup -> rendu)
    LOGGER.info(f'finding scene object from node: {node}...')
    related = cmds.ls(node)
    if not related:
        if "." not in node:
            related = cmds.ls("*:{}*".format(node))  # for shapeDeformed
            shapes = get_shapes(related)
        else:
            # for object faces
            node_name = node.split(".")[0]
            node_attr = node.split(".")[1:]
            related = cmds.ls("*:{}*.{}".format(node_name, ".".join(node_attr)))
            shapes = get_faces(related)
        if not shapes:
            return []

        return shapes
    else:  # found
        return get_shapes(related)


def get_meta_file(scene_path):
    return scene_path.rsplit(".", 1)[0] + ".shad"


def get_assigned(material_name):
    import maya.cmds as cmds

    current_selection = cmds.ls(selection=True)
    cmds.hyperShade(objects=material_name)
    objects = [obj.split(":")[-1] for obj in cmds.ls(selection=True)]
    cmds.select(current_selection)
    LOGGER.info("AAAAAAAAAAAAA")
    LOGGER.info(objects)
    return objects or []


def export_shader(shading_groups, export_file):
    import maya.cmds as cmds
    import json
    cmds.select(shading_groups, r=True, noExpand=True)
    export_file = cmds.file(export_file, exportSelected=True, type='mayaAscii', force=True)

    shaders = []
    for mySG in shading_groups:
        shader = dict()
        shader["name"] = mySG

        # get the objects/Object Faces with the shader
        shader['obj'] = get_assigned(mySG)
        shaders.append(shader)

    meta_filename = get_meta_file(export_file)
    with open(meta_filename, 'w') as meta_file:
        json.dump(shaders, meta_file)


def execute_export(*args):
    import maya.cmds as cmds
    current_selection = cmds.ls(selection=True)

    if not current_selection:
        cmds.confirmDialog(title='Error', message="Please select a mesh",
                           button=['OK'])
        return

    to_export = set()
    for Polygon in current_selection:
        shapes = get_shapes(Polygon)
        if shapes:
            to_export = to_export.union(shapes)

    if not to_export:  # if nothing is selected
        raise TypeError("Either groups, meshes or nurbsurfaces must be selected")

    to_export = list(to_export)
    cmds.select(to_export)

    # Selection of the nodes in the hypershade
    cmds.hyperShade(shaderNetworksSelectMaterialNodes=True)

    # Get the selection
    shading_groups = get_shading_groups(to_export)
    for i in ['initialParticleSE', 'initialShadingGroup']:  # do not export the default shadingEngines
        try:
            shading_groups.remove(i)
        except KeyError:
            pass
    shading_groups = list(shading_groups)
    if not shading_groups:
        cmds.confirmDialog(title='Error', message="No surfacing groups found for %r :/ !" % to_export,
                           button=['OK'])
        return

    export_file = cmds.fileDialog2(
        fileFilter="*.ma",
        caption="Export Shader",
        fileMode=0,
        okCaption="Export",
        optionsUICreate="Alembic_exportFileOptionsUICreate",
        optionsUIInit="Alembic_exportFileOptionsUIInit",
        optionsUICommit="Alembic_exportSelectionFileOptionsUICommit",
    )
    export_shader(shading_groups, export_file)


def import_shaders(files):
    import maya.cmds as cmds
    import json

    for filename in files:
        cmds.file(filename, i=True, type="mayaAscii", renameAll=True, namespace=DK_SHADER_namespace)

    cmds.undoInfo(openChunk=True)
    for filename in files:
        meta_filename = get_meta_file(filename)
        shaders = []
        with open(meta_filename, 'r') as fp:
            shaders = json.load(fp)

        for shader in shaders:
            shader_name = shader['name']
            for node in shader.get('obj', []):
                # find the object (sceneObj) in the scene corresponding to the one listed in the metadata (metaObj)
                shapes = find_scene_object(node)

                if not shapes:
                    LOGGER.warning("%s not found in the scene !!" % node)
                    continue

                for shape in shapes:
                    # assign the new shader
                    cmds.sets(shape, e=True, forceElement=DK_SHADER_namespace + ':' + shader_name)

    cmds.undoInfo(closeChunk=True)

    cmds.namespace(moveNamespace=(DK_SHADER_namespace, ':'), force=True)
    cmds.namespace(removeNamespace=DK_SHADER_namespace)


def execute_import(*args):
    import maya.cmds

    result = maya.cmds.fileDialog2(
        fileFilter="*.ma",
        caption="Import Shader",
        fileMode=4,
        okCaption="Import",
        optionsUICreate="Alembic_exportFileOptionsUICreate",
        optionsUIInit="Alembic_exportFileOptionsUIInit",
        optionsUICommit="Alembic_exportSelectionFileOptionsUICommit",
    )
    if result:
        import_shaders(result)


class ShaderIO(UITool):
    """
    <h3>Shader Input Output</h3>
    <h5>DESCRIPTION</h5>
    Importe les shaders contenus dans un fichier *.ma
    Applique ces shaders aux objets/faces de la scene en se basant sur le fichier shaderData.shad,
    contenu dans le meme dossier que le fichier *.ma
    Detruit les shaders precedemment assignes aux objects detectes s'ils ne sont plus utilises
    <p>
    </p>
    <h5>AUTHORS</h5>
    <p>
     Lam LE THANH - lam@supamonks.com
     Francois-Maxence DESPLANQUES
     Copyright (C) SUPAMONKS STUDIO

     The information in this file is provided for the exclusive use of the
     licensees of Trocadero Studio.  Such users have the right to use, modify,
     and incorporate this code into other products for purposes authorized
     by the Trocadero Studio license agreement, without fee.
     </p>
    """

    WINDOW_NAME = "Shader I/O"

    def __init__(self, toolbox):
        super(ShaderIO, self).__init__(toolbox)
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
        return os.path.join(UITool.compute_export_path(), "Shader", cls.compute_export_basename())

    def title(self):
        return "Shader I|O"

    def color(self):
        return 78, 147, 255

    def icon(self):
        return "shader_io"

    def open_folder(self, *args):
        import maya.cmds as cmds
        import os

        export_path = cmds.textField(self.path_field, q=True, tx=True).strip() or self.compute_export_path()
        os.startfile(export_path)

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds

        super(ShaderIO, self).run(session, environment, context_oid)
        # formLayout
        formL = cmds.formLayout()
        # tabLayout
        tabL = cmds.tabLayout(innerMarginWidth=2, innerMarginHeight=2)
        cmds.formLayout(formL, edit=True,
                        attachForm=((tabL, 'top', 0), (tabL, 'left', 0), (tabL, 'bottom', 0), (tabL, 'right', 0)))

        # columnLayout
        exportColumnL = cmds.columnLayout(columnAttach=('both', 0), rowSpacing=10, columnWidth=300)
        cmds.text(label='Select objects for which you want to export shaders.', align='left')
        cmds.button(label='Export', command=execute_export)
        cmds.setParent('..')

        # columnLayout
        importColumnL = cmds.columnLayout(columnAttach=('both', 0), rowSpacing=10, columnWidth=300)
        cmds.button(label='Import', command=execute_import)

        cmds.setParent('..')

        cmds.tabLayout(tabL, edit=True, tabLabel=((exportColumnL, 'Export Shader'), (importColumnL, 'Import Shader')))

        # Show Windows
        cmds.showWindow(self.win)
        # Resize Windows
        cmds.window(self.win, edit=True, e=200, h=True)


ShaderIO(get_toolbox_for(__file__))

