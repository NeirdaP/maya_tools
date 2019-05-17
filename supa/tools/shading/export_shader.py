# SupamonkS 2010
# Francois-Maxence Desplanques & Lam Lethanh
#

# EXPORT_SHADERS
#
# Exporte les shaders appliques a un groupe d'objet dans un fichier *.ma
# Cree dans le meme dossier un fichier shaderData.shad contenant les relations Shader/Objets,Faces
#

# Version info : 1c
# Fonctionnement : OK


import maya.cmds as cmds
from xml.dom.minidom import parse, parseString
import os

# --------------------------------------------------------------------------------------
# ---------------- VARIABLES -----------------------------------------------------------
# --------------------------------------------------------------------------------------

allowedTypesList = ["transform", "mesh", "nurbsSurface"]
expandableTypesList = ["transform"]
global _shaderListExp
global _shadingEngineListExp


# --------------------------------------------------------------------------------------
# ---------------- FUNCTIONS -----------------------------------------------------------
# --------------------------------------------------------------------------------------

def delete_doubles(inList):
    """ Removes duplicates from a list """
    outList = []
    for i in inList:
        if i not in outList:
            outList.append(i)
    return outList


# ----------------------------------------------------


def erase_namespace(obj):
    """ Leaves the object name with ONE namespace only, or zero if there is not any """
    if obj.count(":") > 1:
        temp = obj.rsplit(":", 2)[1:]
        result = temp[0] + ":" + temp[1]
    else:
        result = obj
    return result


# ----------------------------------------------------


def get_shadingEngine(shaderList):
    """ Returns the shadingEngine list of a shader list """
    shadingEngineList = []
    for shader in shaderList:
        try:
            shadingEngine = cmds.listConnections(shader, source=False, destination=1, type="shadingEngine")
            shadingEngineList.extend(shadingEngine)
        except:
            raise TypeError, "%s is not linked to a shading engine" % shader
    shadingEngineList = delete_doubles(shadingEngineList)
    return shadingEngineList


# ----------------------------------------------------


def get_all_namespaces(start=':'):
    """ Returns all the namespaces used in a scene """
    namespaces = [start]
    cmds.namespace(setNamespace=":")
    for n in namespaces:
        cmds.namespace(setNamespace=n)
        subNs = cmds.namespaceInfo(listOnlyNamespaces=True)
        if subNs is not None:
            for sn in subNs:
                if n is not ':':
                    namespaces.append(':%s' % (sn))
                else:
                    namespaces.append('%s%s' % (n, sn))
    cmds.namespace(setNamespace=":")
    return namespaces


# ----------------------------------------------------


def exportShader(fileName, fileType, force_overwrite=False):
    """ function that is called by the fileBrowserDialog when clicking the Export button """
    # --- Variables
    global _shaderListExp

    # --- Save maya file containing the shaders
    folder = os.path.dirname(fileName)
    file_saved = cmds.file(fileName, exportSelected=True, type='mayaAscii', force=force_overwrite)

    # ___ Create a text file with information describing links between Shaders and Objects/Object Faces
    # ______ Create the file
    dataFile = open(fileName.split(".ma")[0] + ".shad", 'w')

    # ______ Get links between Shaders and Objects/Object Faces
    dom1 = parseString("<shaders></shaders>")
    for mySG in _shadingEngineListExp:
        shader = dom1.createElement("shad")
        shader.setAttribute("name", mySG)
        # get the objects/Object Faces with the shader
        itemList = cmds.sets(mySG, query=True)
        if itemList != None:
            # ______ Write the metadata file
            for item in itemList:
                # itemName = erase_namespace(item)	# Get rid of all the namespaces except the last one if there is any
                objet = dom1.createElement("obj")
                objet.setAttribute("name", item)
                shader.appendChild(objet)
        dom1.childNodes[0].appendChild(shader)

    dataFile.writelines(dom1.toprettyxml())

    # ______ Close metadata file
    dataFile.close()
    print "meta data file created at %s" % dataFile
    return folder


# --------------------------------------------------------------------------------------
# ---------------- MAIN ----------------------------------------------------------------
# --------------------------------------------------------------------------------------

def _expand_selected(path):
    MESH = 12
    cmd_kwargs = {
        'expand': True,
        'selectionMask': MESH,
        'fullPath': True
    }
    ret = cmds.filterExpand(path, **cmd_kwargs)
    return ret or []


# --- EXPORT ---
def execute_export(fileName=None):
    global _shadingEngineListExp
    # ___ Get the objects selected by the User
    current_selection = cmds.ls(selection=True)
    print "\nSelected Objects : \n\t", current_selection, "\n"

    if current_selection == []:  # if nothing is selected
        cmds.confirmDialog(title='Use Error', message='Please select an object or a group of objects.')
        raise ValueError, "Please select an object or a group of objects."

    else:
        list_to_add = []
        list_to_remove = []
        for object in current_selection:
            node_type = cmds.nodeType(object)
            if node_type in expandableTypesList:
                list_to_add.extend(_expand_selected(object))
                list_to_remove.append(object)
            elif cmds.nodeType(object) not in allowedTypesList:
                list_to_remove.append(object)

        current_selection += list_to_add

        for object in list_to_remove:
            current_selection.remove(
                object)  # if selected object is not of type allowed in the allowedTypesList, it is removed from the current_selection list
        list_to_remove = []

        if current_selection == []:  # if nothing is selected
            raise TypeError, "Either groups, meshes or nurbsurfaces must be selected"

    # ----------------------------------------------------
    # ___ Detect shaders used by objects in selected group

    # Selection of the nodes in the hypershade
    cmds.hyperShade(shaderNetworksSelectMaterialNodes=True)

    # Get the selection
    _shaderListExp = cmds.ls(selection=True)

    print "SELECTED SHADERS : ", _shaderListExp
    _shadingEngineListExp = get_shadingEngine(_shaderListExp)
    for i in ['initialParticleSE', 'initialShadingGroup']:  # do not export the default shadingEngines
        try:
            _shadingEngineListExp.remove(i)
        except:
            pass

    print "SELECTED SHADING ENGINES  : ", _shadingEngineListExp

    cmds.select(_shadingEngineListExp, r=True, noExpand=True)

    # ----------------------------------------------------
    # ___ Export detected shaders (setting up default options) and create de text file
    if fileName is not None:
        exportShader(fileName, fileType="mayaAscii", force_overwrite=True)
    else:
        dialogSuccess = cmds.fileBrowserDialog(fileCommand=exportShader, mode=1, fileType="mayaAscii",
                                               actionName="Export", operationMode="ExportActive")

    # reset global variables
    _shaderListExp = []
    _shadingEngineListExp = []
    cmds.select(cl=True)

    print "------ SHADER EXPORT DONE ------"
