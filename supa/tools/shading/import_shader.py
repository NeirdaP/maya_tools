# SupamonkS 2010
# Francois-Maxence Desplanques & Lam Lethanh
#
# IMPORT_SHADERS
#
# Importe les shaders contenus dans un fichier *.ma
# Applique ces shaders aux objets/faces de la scene en se basant sur le fichier shaderData.shad, contenu dans le meme dossier que le fichier *.ma
# Detruit les shaders precedemment assignes aux objects detectes s'ils ne sont plus utilises
#

# Version info : 1e
# Fonctionnement : OK


import maya.cmds as cmds
import maya.mel as mel
from xml.dom.minidom import parse, parseString
import os, time

# -------------------------------------------
# ---------------- VARIABLES ----------------
# -------------------------------------------

global _shaderEngineListImp
global _oldShaderList
_shaderEngineListImp = []
_oldShaderList = []  # list of shaders originally applied to objects mentionned in the metadata file
global _importDirection


# --------------------------------------------------------------------------------------
# ---------------- FUNCTIONS -----------------------------------------------------------
# --------------------------------------------------------------------------------------

def delete_doubles(inList):
    outList = []
    for i in inList:
        if i not in outList:
            outList.append(i)
    return outList


# ----------------------------------------------------


def get_object_shaders(object):
    """ get the shader of an object """
    shaderList = []
    try:
        cmds.select(object, r=True)
        # Selection of the nodes in the hypershade
        cmds.hyperShade(shaderNetworksSelectMaterialNodes=True)
        # Get the selection
        shaderList = cmds.ls(selection=True)
    except:
        print "Cannot get shader of %s" % object
    return shaderList


# ----------------------------------------------------


def has_namespace(obj):
    """ Leaves the object name with ONE namespace only, or zero if there is not any """
    # get left part of the name if it has got faces, names like SH:pSphere1.f[286:298]
    temp = obj.rsplit("[", 1)[0]
    if temp.count(":") > 0:
        result = 1
    else:
        result = 0
    return result


# ----------------------------------------------------


def erase_namespace(obj):
    """ Leaves the object name with ONE namespace only, or zero if there is not any """
    # get left part of the name if it has got faces, names like SH:pSphere1.f[286:298]
    if obj.count('[') > 0:
        temp = obj.rsplit("[", 1)
        if temp[0].count(":") > 0:
            result = temp[0].rsplit(':', 1)[1] + '[' + temp[1]
        else:
            result = obj
    else:
        temp = obj
        if temp.count(":") > 0:
            result = temp.rsplit(':', 1)[1]
        else:
            result = obj
    return result


# ----------------------------------------------------


def find_scene_object(metaObject):
    """ find the object (sceneObj) in the scene corresponding to the one listed in the metadata (metaObject)"""
    result = []
    i = 0
    hasNS = 0  # saves that the metaObject has a namespace or not

    # if importation UP (setup -> rendu)
    if _importDirection == "UP":
        # search the object with its original name (that may contain a namespace)
        while i < 4:
            temp = cmds.ls("*|" + metaObject)  # for object faces
            temp.extend(cmds.ls(metaObject, recursive=True))  # for whole objects
            if temp == []:  # not found
                metaObject = "*:" + metaObject
                i += 1
            else:  # found
                result = delete_doubles(temp)
                break


    # if importation DOWN (rendu -> setup)
    else:
        # search the object without namespace
        if has_namespace(metaObject):  # if metaObject has got a namespace, try without the namespace
            hasNS = 1
            shortMetaObject = erase_namespace(metaObject)
            temp = cmds.ls("*|" + shortMetaObject)  # for object faces
            temp.extend(cmds.ls(shortMetaObject, recursive=True))  # for whole objects

        # search the object with its original name (that may contain a namespace)
        else:
            temp = cmds.ls("*|" + metaObject)  # for object faces
            temp.extend(cmds.ls(metaObject, recursive=True))  # for whole objects

        if temp != []:
            result = delete_doubles(temp)

        else:  # if not found we add handling of the import scene namespaces
            if hasNS:
                # loop by adding *: to the name without namespace
                shortMetaObject = "*:" + shortMetaObject
                while i < 4:
                    temp = cmds.ls("*|" + shortMetaObject)  # for object faces
                    temp.extend(cmds.ls(shortMetaObject, recursive=True))  # for whole objects
                    if temp == []:  # not found
                        metaObject = "*:" + metaObject
                        i += 1
                    else:  # found
                        result = delete_doubles(temp)
                        break

            if temp == []:  # if still not found
                while i < 4:
                    temp = cmds.ls("*|" + metaObject)  # for object faces
                    temp.extend(cmds.ls(metaObject, recursive=True))  # for whole objects
                    if temp == []:  # not found
                        metaObject = "*:" + metaObject
                        i += 1
                    else:  # found
                        result = delete_doubles(temp)
                        break
    return result


# ----------------------------------------------------

def import_shaders(fileName, fileType):
    """ function that is called by the fileBrowserDialog when clicking the Import button """

    # ----------------------------------------------------
    # ___ Variables

    mel.eval('source "' + os.path.dirname(__file__.replace('\\', '/')) + '/_Delete_Unused_Shaders.mel";')

    DK_SHADER_namespace = "DK_SHADER"
    global _oldShaderList
    global _shaderEngineListImp
    SENodesToDelete = []

    # ----------------------------------------------------
    # ___ Get initial selection
    startSelection = cmds.ls(sl=True)
    if startSelection != []:
        cmds.select(cmds.ls(sl=True), hierarchy=True);
        sceneObjSelected = cmds.ls(sl=True)  # get selected objects with hierarchy
    else:
        sceneObjSelected = []

    # ----------------------------------------------------
    # ___ Import the shaders with namespace

    folder = os.path.dirname(fileName)
    cmds.file(fileName, i=True, type="mayaAscii", renameAll=True, namespace=DK_SHADER_namespace)

    # ----------------------------------------------------
    # ___ Read the metadata file
    print "fileName :", fileName
    dom1 = parse(fileName.split(".ma")[0] + ".shad")

    # visit every node <shad />
    for nodeShad in dom1.getElementsByTagName('shad'):
        newShaderEngine = nodeShad.getAttribute('name')
        _shaderEngineListImp.append(newShaderEngine)
        nodeShadUsed = False

        # visit every node <obj />
        enfants = nodeShad.getElementsByTagName('obj')
        for nodeObj in enfants:
            metaObj = nodeObj.getAttribute('name')

            # find the object (sceneObj) in the scene corresponding to the one listed in the metadata (metaObj)
            sceneObjList = find_scene_object(metaObj)
            """if sceneObjList == []:
                if metaObj.count(':')>0 : #if metaObj has got a namespace, try without the namespace
                    sceneObjList = find_scene_object(metaObj.rsplit(':',1)[1])

            # update the list of found object considering the selection
            if sceneObjSelected != []:
                tempList =  [x for x in sceneObjList if x.split('.')[0] in sceneObjSelected]
                sceneObjList = tempList"""

            if sceneObjList != []:
                nodeShadUsed = True
                for sceneObj in sceneObjList:
                    # get the old shaders from the object to delete them afterwards
                    if cmds.objExists(sceneObj):
                        oldShaders = get_object_shaders(sceneObj)
                        _oldShaderList.extend(oldShaders)
                        # assign the new shader
                        try:
                            cmds.sets(sceneObj, e=True, forceElement=DK_SHADER_namespace + ':' + newShaderEngine)
                        except:
                            pass
                    else:
                        continue
            else:  # no corresponding object in the scene
                print "%s not found in the scene, even by trying every namespace" % metaObj

        # if the imported shader is not used it must stored to be later deleted from the scene
        if nodeShadUsed == False:
            # check that the Shading Engine is empty before deleting it and its hierarchy
            if cmds.sets(DK_SHADER_namespace + ":" + newShaderEngine, query=True) == None:
                SENodesToDelete.append(DK_SHADER_namespace + ":" + newShaderEngine)

    # ----------------------------------------------------
    # ___ Delete the old shaders if they are not used anymore (check their shadingEngine)

    print "\n--- Delete Old Shaders"

    _oldShaderList = delete_doubles(_oldShaderList)
    print "_oldShaderList", _oldShaderList
    for myShader in _oldShaderList:
        SEList = cmds.listConnections(myShader, source=False, destination=1, type="shadingEngine")
        SEList = delete_doubles(SEList)
        print "SEList", SEList
        for SE in SEList:
            if not SE.startswith(DK_SHADER_namespace):  # if the shadingEngine is has not just been imported
                if cmds.sets(SE, query=True) == None:  # if the shadingEngine is empty
                    try:
                        cmds.delete(SE, myShader)
                        print "Delete : %s , %s" % (SE, myShader)
                    except:
                        print "Cannot delete : %s , %s" % (SE, myShader)

    # ----------------------------------------------------
    # ___ Delete sharders that have been imported but not used
    inputList = []
    seListMEL = ""
    inputListMEL = ""
    print "\n--- Delete sharders that have been imported but not used "

    for SENode in SENodesToDelete:
        inputList.extend(cmds.listHistory(SENode, levels=1)[1:])  # take history nodes of SENode but not SENode itself
        seListMEL += '"' + SENode + '"' + ','
    seListMEL = seListMEL.rsplit(',', 1)[0]  # get rid of the last ','
    print "SENodesToDelete: ", SENodesToDelete
    print "inputList: ", inputList
    for inp in inputList:
        inputListMEL += '"' + inp + '"' + ','
    inputListMEL = inputListMEL.rsplit(',', 1)[0]
    mel.eval("delete_unused_shaders({" + seListMEL + "},{" + inputListMEL + "});")

    # ----------------------------------------------------
    # ___ Rename the shaders by erasing the "DK_SHADER" namespace

    cmds.namespace(moveNamespace=(DK_SHADER_namespace, ':'), force=True)
    cmds.namespace(removeNamespace=DK_SHADER_namespace)
    return 1


# --------------------------------------------------------------------------------------
# ---------------- MAIN ----------------------------------------------------------------
# --------------------------------------------------------------------------------------

# ----------------------------------------------------
# ___ Import the shaders into the scene

def execute_import():
    global _oldShaderList
    global _shaderEngineListImp
    t0 = time.time()

    cmds.fileBrowserDialog(fileCommand=import_shaders, mode=0, fileType="mayaAscii", actionName="Import",
                           operationMode="Import")
    # reset global variables
    _oldShaderList = []
    _shaderEngineListImp = []
    t1 = time.time()
    print "Elapsed time : %f seconds" % (t1 - t0)
    print "------ SHADER IMPORT DONE ------"
