from smks_core.src.logging.singletons import LOGGER

from maya_tools.supa.tools import UITool, get_toolbox_for
import re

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


def find_scene_object(node, nodes_to_check):
    import maya.cmds as cmds

    # if importation UP (setup -> rendu)
    LOGGER.info(f'finding scene object from node: {node}...')

    # Find matching scene nodes either from whole scene or selection. Match is checked without namespace
    # TODO deal with deformed shapes?
    related = []
    for n in nodes_to_check:
        namespace_stripped = n.split(":")[-1]
        if namespace_stripped == node:
            related.append(n)
    if not related:
        return []

    return get_shapes(related)

def get_meta_file(scene_path):
    return scene_path.rsplit(".", 1)[0] + ".json"


def get_assigned(material_name):
    import maya.cmds as cmds

    current_selection = cmds.ls(selection=True)
    cmds.hyperShade(objects=material_name)
    objects = []
    facesets_regex = "\.f\[.*\]"
    for obj in cmds.ls(selection=True):
        if re.search(facesets_regex, obj):
            # Found a faceset assignation, warn before continuing 
            print("WARNING: Material {} is assigned on a faceset in scene: {}. "
                  "Material will be reassigned to the full mesh.".format(material_name, obj))
        objects.append(re.sub(facesets_regex, "", obj).split(":")[-1])
            
    cmds.select(current_selection)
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

    to_export = {}
    for Polygon in current_selection:
        shapes = get_shapes(Polygon)
        for shape in shapes:
            shape_basename = shape.split("|")[-1].split(":")[-1]    # basename without namespace
            if shape_basename not in to_export:
                to_export[shape_basename] = shape
            else:
                cmds.confirmDialog(title="Error", message="The following shape has a homonym in the export "
                                   "selection: {}\nFix homonyms and retry export".format(shape_basename), button=["Close"])
                return

    if not to_export:  # if nothing is selected
        raise TypeError("Either groups, meshes or nurbsurfaces must be selected")
    
    to_export = list(to_export.values())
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

    current_selection = cmds.ls(selection=True)
    if current_selection:
        nodes_to_check = []
        for selection in current_selection:
            nodes_to_check.extend(cmds.listRelatives(selection, allDescendents=True))
    else:
        nodes_to_check = cmds.ls()

    for filename in files:
        cmds.file(filename, i=True, type="mayaAscii", renameAll=True, namespace=DK_SHADER_namespace)

    cmds.undoInfo(openChunk=True)
    prompt_once = True
    for filename in files:
        meta_filename = get_meta_file(filename)
        shaders = []
        with open(meta_filename, 'r') as fp:
            shaders = json.load(fp)

        for shader in shaders:
            shader_name = DK_SHADER_namespace + ':' + shader['name']
            shapes = []
            for node in shader.get('obj', []):
                # find the object (sceneObj) in the scene corresponding to the one listed in the metadata (metaObj)
                shapes.extend(find_scene_object(node, nodes_to_check))

            if not shapes:
                if prompt_once:
                    response = cmds.confirmDialog( title='Confirm', message="At least one imported shader, {}, is not assigned to any meshes in the scene. " \
                                                  "Would you like to keep or delete such shaders?".format(shader_name), button=['Keep','Delete'])
                    prompt_once = False

                if response == "Delete":
                    to_remove = cmds.listConnections("{}.surfaceShader".format(shader_name))
                    to_remove.append(shader_name)
                    try:
                        cmds.delete(to_remove)
                    except Exception:
                        print("Failed to delete nodes from scene: {}".format(to_remove))
                else:
                    print("Warning: no meshes in selection correspond to assignment for shader {} in the json! Skipping...".format(shader_name))
                    LOGGER.warning("%s not found in the scene !!" % node)
                continue

            for shape in shapes:
                # assign the new shader
                cmds.sets(shape, e=True, forceElement=shader_name)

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
    Applique ces shaders aux objets/faces de la scene en se basant sur le fichier shaderData.json,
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

