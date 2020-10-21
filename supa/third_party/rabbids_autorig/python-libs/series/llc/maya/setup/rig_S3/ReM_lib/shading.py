__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"


from series.llc.maya.setup.rig_S3 import ReM_core
import shapes
import maya.cmds as mc


def transferUV(meshFrom, meshTo, **kwargs):
    # kwargs
    debug = ReM_core.getKwargs(kwargs, 'debug', 'd', False)
    # init
    shapeFrom = shapes.getFirstShape(meshFrom)
    shapesTo = shapes.get_shapes(meshTo, history=True)
    # transfer uv
    for shp in shapesTo:
        if not mc.connectionInfo(shp + '.inMesh', id=True) and not mc.connectionInfo(shp + '.worldMesh', id=True):
            if debug:
                print '[transferUV] --- shape to patch:', shp
            if mc.polyCompare(shapeFrom, shp, uv=True) != 0:
                mc.setAttr(shp + '.intermediateObject', False)
                mc.transferAttributes(shapeFrom, shp, pos=False, nml=False, uvs=2, col=2, spa=4)
                mc.delete(shp, s=True, ch=True)
                mc.setAttr(shp + '.intermediateObject', True)
                if debug:
                    print '[transferUV] --- uvs transferred from '+ meshFrom + ' to ' + meshTo
            else:
                if debug:
                    print '[transferUV] --- uvs are same from '+ meshFrom + ' to ' + meshTo


def getShaders(*meshes, **kwargs):
    # kwargs
    debug = ReM_core.getKwargs(kwargs, 'debug', 'd', False)
    # init
    meshes = ReM_core.convertToList(meshes)
    shaders = []
    # get shaders
    for mesh in meshes:
        shape = shapes.getFirstShape(mesh)
        shader = mc.listConnections(shape, type='shadingEngine')[0]
        shaders.append(shader)
        if debug:
            print '[getShaders] --- ' + mesh + ' -> ' + shader
    return shaders


def setShader(shader, *meshes, **kwargs):
    # kwargs
    debug = ReM_core.getKwargs(kwargs, 'debug', 'd', False)
    # init
    meshes = ReM_core.convertToList(meshes)
    # set shader
    for mesh in meshes:
        mc.sets(mesh, forceElement=shader)
        if debug:
            print '[setShader] --- ' + mesh + ' -> ' + shader


def transferShader(meshFrom, meshTo, **kwargs):
    # kwargs
    debug = ReM_core.getKwargs(kwargs, 'debug', 'd', False)
    # init
    shader = getShaders(meshFrom)[0]
    # transfer shader
    setShader(shader, meshTo)
    if debug:
        print '[transferShader] --- shader transfer from ' + meshFrom + ' to ' + meshTo
