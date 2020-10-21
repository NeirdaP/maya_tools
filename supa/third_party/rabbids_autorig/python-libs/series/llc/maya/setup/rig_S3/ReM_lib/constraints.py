__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"


from series.llc.maya.setup.rig_S3 import ReM_core
import dag, shapes, attributes
import maya.cmds as mc
import maya.mel as mel
import maya.OpenMaya as om


# --------------------------------------------------------------------
# SPACE SWITCH
# --------------------------------------------------------------------


@ReM_core.undoable
def addParentSpaceSwitch(*nodes, **kwargs):
    # init
    nodes = ReM_core.convertToList(nodes)
    parent = ReM_core.getKwargs(kwargs, 'parent', 'p', '')
    name = ReM_core.getKwargs(kwargs, 'name', 'n', '')
    # loop
    for node in nodes:
        # add parent constraint with pairBlend
        parentConstraint = mc.parentConstraint(parent, node, mo=True)[0]
        attributes.setKeyframe(node, at=['translate', 'rotate'])
        pairBlend = mc.listConnections(parentConstraint + '.constraintTranslateX')[0]
        pairBlend = mc.rename(pairBlend, ReM_core.setName(node, p='pairBlend', ai=name.title()))
        attributes.disconnectAttributes(pairBlend, attributes=['inTranslateX1', 'inTranslateY1', 'inTranslateZ1', 'inRotateX1', 'inRotateY1', 'inRotateZ1'], source=True, deleteNode=True)
        mc.deleteAttr(node, at='blendParent1')
        # add float attribute with multDoubleLinear
        attributes.addFloat(node, name=('follow' + name.title()), min=0, max=10)
        mdl = mc.createNode('multDoubleLinear', n = ReM_core.setName(node, p='mdl', ai=name.title()))
        mc.connectAttr(node + '.follow' + name.title(), mdl + '.input1', f = True)
        mc.setAttr(mdl + '.input2', 0.1)
        mc.connectAttr(mdl + '.output', pairBlend + '.weight', f=True)


# --------------------------------------------------------------------
# CURVE ATTACH
# --------------------------------------------------------------------


def attachNodeToCurve(*nodes, **kwargs):
    """
    :param curve: curve
    :param nodes: nodes to attach
    :param kwargs: scale, cv
    :return: ca
    """
    #
    # init
    nodes = ReM_core.convertToList(nodes)
    curve = ReM_core.getKwargs(kwargs, 'curve', 'c', '')
    scale = ReM_core.getKwargs(kwargs, 'scale', 's', False)
    parameterU = ReM_core.getKwargs(kwargs, 'parameterU', 'u', 0)
    grp_ca = []
    #
    # get shape
    if not mc.objExists(curve):
        raise ValueError('[attachNodeToCurve] --- Curve doesn\'t exist')
    else:
        shape = ''
        if mc.objectType(curve, isType='transform') or mc.objectType(curve, isType='joint'):
            if mc.listRelatives(curve, ni=True, s=True):
                shape = mc.listRelatives(curve, ni=True, s=True)[-1]
        elif mc.objectType(curve, isType='nurbsCurve'):
            shape = curve
        if not mc.objExists(shape):
            raise ValueError('[attachNodeToCurve] --- Shape no valid or not found')
    #
    # attach each node to shape
    for node in nodes:
        # parameter U
        if not 'parameterU' or not 'u' in kwargs:
            dm = mc.createNode('decomposeMatrix')
            mc.connectAttr(node + '.worldMatrix', dm + '.inputMatrix')
            cpoc = mc.createNode('closestPointOnCurve')
            mc.connectAttr(shape + '.worldSpace', cpoc + '.inCurve')
            mc.connectAttr(dm + '.outputTranslate', cpoc + '.inPosition')
            parameterU = mc.getAttr(cpoc + '.paramU')
            mc.delete(dm)
            mc.delete(cpoc)
        # create nodes needed
        vp = mc.createNode('vectorProduct', n=ReM_core.setName(node, p='vp', ai='CA'))
        poci = mc.createNode('pointOnCurveInfo', n=ReM_core.setName(node, p='poci', ai='CA'))
        ca = mc.createNode('transform', n=ReM_core.setName(node, p='ca'))
        # set nodes
        mc.setAttr(vp + '.operation', 4)
        mc.setAttr(poci + '.parameter', parameterU)
        # connect nodes
        mc.connectAttr(poci + '.position', vp + '.input1', f=True)
        mc.connectAttr(shape + '.worldSpace[0]', poci + '.inputCurve', f=True)
        mc.connectAttr(ca + '.parentInverseMatrix[0]', vp + '.matrix', f=True)
        mc.connectAttr(vp + '.output', ca + '.translate', f=True)
        # parent ca and node
        parent = mc.listRelatives(node, p=True) or []
        if parent:
            mc.parent(ca, parent[0])
        mc.parent(node, ca)
        grp_ca.append(ca)
    return ca


@ReM_core.undoable
def curveAttach(curve, *nodes):
    """ attach nodes to curve """
    nodes = ReM_core.convertToList(nodes)
    # init
    groups = []
    shape = mc.listRelatives(curve, ni=True, s=True)[-1]
    # attach each node to curve
    for node in nodes:
        # init
        vp = ReM_core.setName(node, p='vp')
        if not mc.objExists(vp):
            vp = mc.createNode('vectorProduct', n=vp)
        poci = ReM_core.setName(node, p='poci')
        if not mc.objExists(poci):
            poci = mc.createNode('pointOnCurveInfo', n=poci)
        ca = ReM_core.setName(node, p='ca')
        if not mc.objExists(ca):
            ca = mc.createNode('transform', n=ca)
        # npoc
        npoc = ReM_core.setName(node, p='npoc')
        if not mc.objExists(npoc):
            npoc = mc.createNode('nearestPointOnCurve', n=npoc)
        if not mc.isConnected(shape + '.worldSpace[0]', npoc + '.inputCurve'):
            mc.connectAttr(shape + '.worldSpace[0]', npoc + '.inputCurve', f=True)
        # connections
        mc.setAttr(vp + '.operation', 4)
        if not mc.isConnected(poci + '.position', vp + '.input1'):
            mc.connectAttr(poci + '.position', vp + '.input1', f=True)
        if not mc.isConnected(shape + '.worldSpace[0]', poci + '.inputCurve'):
            mc.connectAttr(shape + '.worldSpace[0]', poci + '.inputCurve', f=True)
        if not mc.isConnected(node + '.translate', npoc + '.inPosition'):
            mc.connectAttr(node + '.translate', npoc + '.inPosition', f=True)
        if not mc.isConnected(ca + '.parentInverseMatrix[0]', vp + '.matrix'):
            mc.connectAttr(ca + '.parentInverseMatrix[0]', vp + '.matrix', f=True)
        if not mc.isConnected(vp + '.output', ca + '.translate'):
            mc.connectAttr(vp + '.output', ca + '.translate', f=True)
        if not mc.isConnected(npoc + '.result.parameter', poci + '.parameter'):
            mc.connectAttr(npoc + '.result.parameter', poci + '.parameter', f=True)
        mc.disconnectAttr(npoc + '.result.parameter', poci + '.parameter')
        # parent
        mc.parent(node, ca)
        # delete nearestPointOnCurve
        mc.delete(npoc)
        groups.append(ca)
    # return
    mc.select(groups)
    return groups


def tangentConstraint(mesh, curve, nodes, aim, up):
    """ make tangent constraint for orientation """
    # convert single node to list
    if isinstance(nodes, basestring):
        nodes = [nodes]
    # init
    tangents = []
    for node in nodes:
        pomi = ReM_core.setName(node, p='pomi', ai='Tang')
        if not mc.objExists(pomi):
            pomi = mc.createNode('pointOnMeshInfo', n=pomi)
        npom = ReM_core.setName(node, p='npom', ai='Tang')
        if not mc.objExists(npom):
            npom = mc.createNode('nearestPointOnMesh', n=npom)
        dm = ReM_core.setName(node, p='dm', ai='Tang')
        if not mc.objExists(dm):
            dm = mc.createNode('decomposeMatrix', n=dm)
        # get last shape
        last_shape = shapes.get_lastShape(mesh)
        # tangent Constraint
        tangent = mc.tangentConstraint(curve, node, w=1, aim=aim, u=up, wut='vector', wu=[0, 0, 0])[0]
        # connections
        if not mc.isConnected(last_shape + '.outMesh', pomi + '.inMesh'):
            mc.connectAttr(last_shape + '.outMesh', pomi + '.inMesh', f=True)
        if not mc.isConnected(last_shape + '.outMesh', npom + '.inMesh'):
            mc.connectAttr(last_shape + '.outMesh', npom + '.inMesh', f=True)
        if not mc.isConnected(node + '.worldMatrix', dm + '.inputMatrix'):
            mc.connectAttr(node + '.worldMatrix', dm + '.inputMatrix', f=True)
        if not mc.isConnected(dm + '.outputTranslate', npom + '.inPosition'):
            mc.connectAttr(dm + '.outputTranslate', npom + '.inPosition', f=True)
        index = mc.getAttr(npom + '.nearestFaceIndex')
        mc.setAttr(pomi + '.faceIndex', index)
        if not mc.isConnected(pomi + '.normal', tangent + '.worldUpVector'):
            mc.connectAttr(pomi + '.normal', tangent + '.worldUpVector', f=True)
        # delete nearestPointOnMesh
        mc.delete(npom)
        tangents.append(tangent)
    # return
    return tangents


# --------------------------------------------------------------------
# SURFACE ATTACH
# --------------------------------------------------------------------


def findNearestFaceIndexFromNode(mesh, node):
    """ find nearest face index from node """
    # init
    lastShape = shapes.get_lastShape(mesh)
    meshName = ReM_core.remove_prefixe(mesh)
    # get parent node
    parent = mc.listRelatives(node, p=True) or []
    if parent:
        mc.parent(node, w=True)
    # create and connect closestPointOnMesh
    cpom = ReM_core.setName(mesh, p='cpom')
    if not mc.objExists(cpom):
        cpom = mc.createNode('closestPointOnMesh', n=cpom)
    if not mc.isConnected(node + '.translate', '{0}.inPosition'.format(cpom)):
        mc.connectAttr(node + '.translate', '{0}.inPosition'.format(cpom), f=True)
    if not mc.isConnected('{0}.worldMesh'.format(lastShape), '{0}.inMesh'.format(cpom)):
        mc.connectAttr('{0}.worldMesh'.format(lastShape), '{0}.inMesh'.format(cpom), f=True)
    if not mc.isConnected('{0}.worldMatrix'.format(lastShape), '{0}.inputMatrix'.format(cpom)):
        mc.connectAttr('{0}.worldMatrix'.format(lastShape), '{0}.inputMatrix'.format(cpom), f=True)
    # get info from closestPointOnMesh
    faceIndex = mc.getAttr('{0}.closestFaceIndex'.format(cpom))
    # delete closestPointOnSurface
    mc.delete(cpom)
    # parent node
    if parent:
        mc.parent(node, parent[0])
    # return
    return faceIndex


def findNearestVertexIndexFromNode(surf, node):
    """ find nearest vertex index from node on nurbs or on mesh"""
    # get parent and unparent node
    parent = mc.listRelatives(node, p=True) or []
    if parent: mc.parent(node, w=True)
    # add objects by name
    selObj = om.MSelectionList()
    selObj.add(surf)
    selObj.add(node)
    surfDag = om.MDagPath()
    nodeDag = om.MDagPath()
    # extract dag paths for the objects
    selObj.getDagPath(0, surfDag)
    selObj.getDagPath(1, nodeDag)
    # get the locator position
    nodeTransform = om.MFnTransform(nodeDag.transform())
    nodePosition = om.MPoint(nodeTransform.getTranslation(om.MSpace.kPostTransform))
    # find the closest vertex
    if dag.get_type(surf, shape=True) == 'mesh':
        vtxIt = om.MItMeshVertex(surfDag)
    if dag.get_type(surf, shape=True) == 'nurbsSurface':
        vtxIt = om.MItSurfaceCV(surfDag)
    mindist = 10000000
    vtxId = -1
    while not vtxIt.isDone():
        vtxPt = vtxIt.position(om.MSpace.kWorld)
        dist = vtxPt.distanceTo(nodePosition)
        if dist < mindist:
            mindist = dist
            vtxId = vtxIt.index()
        vtxIt.next()
    # reparent node
    if parent: mc.parent(node, parent[0])
    # return
    return vtxId


def createLoftFromFaceIndex(mesh, face_index):
    """ create loft from face """
    # init
    last_shape = shapes.get_lastShape(mesh)
    # get edge from face
    edges_all = mc.ls(mc.polyListComponentConversion(mesh + '.f[{}]'.format(face_index), ff=True, te=True), fl=True)
    vertex_all = [mc.ls(mc.polyListComponentConversion(edge, fe=True, tv=True), fl=True) for edge in edges_all]
    for i in xrange(len(vertex_all)-1):
        check = [v for v in vertex_all[i+1] if not v in vertex_all[0]]
        if len(check) == 2:
            index = i+1
            break
    opp_edges = [edges_all[0], edges_all[index]]
    # create and connect loft
    loft = ReM_core.setName(mesh, p='loft', ai='F' + str(face_index), it=False)
    if not mc.objExists(loft):
        loft = mc.createNode('loft', n=loft)
    for i, edge in enumerate(opp_edges):
        edge_index = edge.split('[')[1].split(']')[0]
        cfme = ReM_core.setName(mesh, p='cfme', ai='E' + str(edge_index), it=False)
        if not mc.objExists(cfme):
            cfme = mc.createNode('curveFromMeshEdge', n=cfme)
        if not mc.isConnected(last_shape + '.worldMesh', cfme + '.inputMesh'):
            mc.connectAttr(last_shape + '.worldMesh', cfme + '.inputMesh', f=True)
        mc.setAttr(cfme + '.edgeIndex[0]', int(edge_index))
        if not mc.isConnected(cfme + '.outputCurve', loft + '.inputCurve[{}]'.format(i)):
            mc.connectAttr(cfme + '.outputCurve', loft + '.inputCurve[{}]'.format(i), f=True)
    # return
    return loft


def attachNodeToSurface(surf, node):
    """ attach node to a surface """
    # init
    last_shape = shapes.get_lastShape(surf)
    # get parameter U and V with closestPointOnSurface
    cpos = ReM_core.setName(node, p='cpos')
    cpos = mc.createNode('closestPointOnSurface', n=cpos)
    if dag.get_type(last_shape) == 'loft':
        mc.connectAttr(last_shape + '.outputSurface', cpos + '.inputSurface', f=True)
    else:
        mc.connectAttr(last_shape + '.worldSpace', cpos + '.inputSurface', f=True)
    # connect node to cpos
    dm = ReM_core.setName(node, p='dm', ai='TmpSurfAttach')
    dm = mc.createNode('decomposeMatrix', n=dm)
    mc.connectAttr(node + '.worldMatrix', dm + '.inputMatrix')
    mc.connectAttr(dm + '.outputTranslate', cpos + '.inPosition')
    param_u = mc.getAttr(cpos + '.parameterU')
    param_v = mc.getAttr(cpos + '.parameterV')
    if dag.get_type(last_shape) == 'loft':
        mc.disconnectAttr(last_shape + '.outputSurface', cpos + '.inputSurface')
    mc.delete(cpos)
    # create and connect pointOnSurfaceInfo
    posi = ReM_core.setName(node, p='posi')
    posi = mc.createNode('pointOnSurfaceInfo', n=posi)
    if dag.get_type(last_shape) == 'loft':
        mc.connectAttr(last_shape + '.outputSurface', posi + '.inputSurface', f=True)
    else:
        mc.connectAttr(last_shape + '.worldSpace', posi + '.inputSurface', f=True)
    mc.setAttr(posi + '.parameterU', param_u)
    mc.setAttr(posi + '.parameterV', param_v)
    # create and connect fourByFourMatrix
    fbfm = ReM_core.setName(node, p='fbfm')
    fbfm = mc.createNode('fourByFourMatrix', n=fbfm)
    mc.connectAttr(posi + '.normalizedTangentUX', fbfm + '.in00', f=True)
    mc.connectAttr(posi + '.normalizedTangentUY', fbfm + '.in01', f=True)
    mc.connectAttr(posi + '.normalizedTangentUZ', fbfm + '.in02', f=True)
    mc.connectAttr(posi + '.normalizedNormalX', fbfm + '.in10', f=True)
    mc.connectAttr(posi + '.normalizedNormalY', fbfm + '.in11', f=True)
    mc.connectAttr(posi + '.normalizedNormalZ', fbfm + '.in12', f=True)
    mc.connectAttr(posi + '.normalizedTangentVX', fbfm + '.in20', f=True)
    mc.connectAttr(posi + '.normalizedTangentVY', fbfm + '.in21', f=True)
    mc.connectAttr(posi + '.normalizedTangentVZ', fbfm + '.in22', f=True)
    mc.connectAttr(posi + '.positionX', fbfm + '.in30', f=True)
    mc.connectAttr(posi + '.positionY', fbfm + '.in31', f=True)
    mc.connectAttr(posi + '.positionZ', fbfm + '.in32', f=True)
    # create and connect multMatrix
    mltm = ReM_core.setName(node, p='mltm')
    mltm = mc.createNode('multMatrix', n=mltm)
    mc.connectAttr(fbfm + '.output', mltm + '.matrixIn[0]', f=True)
    # create and connect decomposeMatrix
    dm = ReM_core.setName(node, p='dm')
    dm = mc.createNode('decomposeMatrix', n=dm)
    mc.connectAttr(mltm + '.matrixSum', dm + '.inputMatrix', f=True)
    # create and connect sa
    sa = ReM_core.setName(node, p='sa')
    sa = mc.createNode('transform', n=sa)
    attributes.addFloat(sa, n='parameter_u')
    attributes.addFloat(sa, n='parameter_v')
    mc.setAttr(sa + '.parameter_u', param_u)
    mc.setAttr(sa + '.parameter_v', param_v)
    mc.connectAttr(sa + '.parameter_u', posi + '.parameterU', f=True)
    mc.connectAttr(sa + '.parameter_v', posi + '.parameterV', f=True)
    mc.connectAttr(dm + '.outputTranslate', sa + '.translate', f=True)
    mc.connectAttr(dm + '.outputRotate', sa + '.rotate', f=True)
    mc.connectAttr(sa + '.parentInverseMatrix[0]', mltm + '.matrixIn[1]', f=True)
    # return
    return sa


# def connectScaleToSkinWeight(surf, node, sa):
#     """ connect scale to the skin joint with weighting or transform if mesh isn't skin """
#     # init
#     first_shape = shapes.getFirstShape(surf)
#     # get nearest vertex from node
#     nearest_vertex_index = findNearestVertexIndexFromNode(surf, node)
#     if dag.get_type(first_shape) == 'mesh':
#         nearest_vertex = surf + '.vtx[{0}]'.format(nearest_vertex_index)
#     elif dag.get_type(first_shape) == 'nurbsSurface':
#         nearest_vertex = surf + '.cv[{0}]'.format(nearest_vertex_index)
#     else:
#         nearest_vertex = ''
#     # get binding joints and weights for this vertex
#     skincluster = mel.eval('findRelatedSkinCluster ' + surf)
#     if not skincluster:
#         mc.warning('[connectScaleToSkinWeight] --- No skin found, scale not connect on ' + sa)
#         return
#     joints = mc.skinPercent(skincluster, nearest_vertex, q=1, t=None, ib=0.001)
#     weights = mc.skinPercent(skincluster, nearest_vertex, q=1, v=1, ib=0.001)
#     # create and connect wtAddMatrix
#     wtaddm = ReM_core.setName(node, p='wtaddm', ai='V' + str(nearest_vertex_index))
#     if not mc.objExists(wtaddm):
#         wtaddm = mc.createNode('wtAddMatrix', n=wtaddm)
#     for i, (joint, weight) in enumerate(zip(joints, weights)):
#         if not mc.isConnected(joint + '.worldMatrix', wtaddm + '.wtMatrix[{0}].matrixIn'.format(i)):
#             mc.connectAttr(joint + '.worldMatrix', wtaddm + '.wtMatrix[{0}].matrixIn'.format(i), f=True)
#         mc.setAttr(wtaddm + '.wtMatrix[{0}].weightIn'.format(i), weight)
#     # create and connect decomposeMatrix
#     dm = ReM_core.setName(node, p='dm', ai='Scale')
#     if not mc.objExists(dm):
#         dm = mc.createNode('decomposeMatrix', n=dm)
#     if not mc.isConnected(wtaddm + '.matrixSum', dm + '.inputMatrix'):
#         mc.connectAttr(wtaddm + '.matrixSum', dm + '.inputMatrix', f=True)
#     # create and connect plusMinusAverage
#     md = ReM_core.setName(node, p='md', ai='Scale')
#     if not mc.objExists(md):
#         md = mc.createNode('multiplyDivide', n=md)
#     values = mc.getAttr(dm + '.outputScale')[0]
#     mc.setAttr(md + '.input2', values[0], values[1], values[2])
#     mc.setAttr(md + '.operation', 2)
#     if not mc.isConnected(dm + '.outputScale', md + '.input1'):
#         mc.connectAttr(dm + '.outputScale', md + '.input1', f=True)
#     # connect scale to sa
#     if not mc.isConnected(md + '.output', sa + '.scale'):
#         mc.connectAttr(md + '.output', sa + '.scale', f=True)


def connectScaleToSkinWeight(*nodes, **kwargs):
    """
    connect scale to the skin joint with weighting or transform if mesh isn't skin
    :param nodes: nodes to scale constraint
    :param kwargs: surface: surface to get skin weight
    :return: None
    """
    # init
    nodes = ReM_core.convertToList(nodes)
    surface = ReM_core.getKwargs(kwargs, 'surface', 's', '')
    first_shape = shapes.getFirstShape(surface)
    # get skincluster
    skincluster = mel.eval('findRelatedSkinCluster ' + surface)
    if not skincluster:
        mc.error('[connectScaleToSkinWeight] --- No skin found, scale can\'t connected')
    # connectScaleToSkinWeight
    for node in nodes:
        # init
        mds = []
        name = ReM_core.getBaseName(node).title()
        # nearest vertex index
        if dag.get_type(first_shape) == 'mesh':
            nearest_vertex = surface + '.vtx[{0}]'.format(findNearestVertexIndexFromNode(surface, node))
        elif dag.get_type(first_shape) == 'nurbsSurface':
            nearest_vertex = surface + '.cv[{0}]'.format(findNearestVertexIndexFromNode(surface, node))
        else:
            nearest_vertex = ''
        # get joints and weights
        joints = mc.skinPercent(skincluster, nearest_vertex, q=1, t=None, ib=0.01)
        weights = mc.skinPercent(skincluster, nearest_vertex, q=1, v=1, ib=0.01)
        norm_weights = [float(i)/sum(weights) for i in weights]
        # connect joints
        for joint, weight in zip(joints, norm_weights):
            dm = ReM_core.setName(joint, p='dm', it=False)
            if not mc.objExists(dm):
                dm = mc.createNode('decomposeMatrix', n=dm)
            if not mc.isConnected(joint + '.worldMatrix', dm + '.inputMatrix'):
                mc.connectAttr(joint + '.worldMatrix', dm + '.inputMatrix', f=True)
            md = ReM_core.setName(joint, p='md', ai=name, it=True)
            if not mc.objExists(md):
                md = mc.createNode('multiplyDivide', n=md)
            if not mc.isConnected(dm + '.outputScale', md + '.input1'):
                mc.connectAttr(dm + '.outputScale', md + '.input1', f=True)
            mc.setAttr(md + '.input2', weight, weight, weight, type='double3')
            mds.append(md)
        # addition scale
        pma = ReM_core.setName(node, p='pma', ai='Scale', it=False)
        if not mc.objExists(pma):
            mc.createNode('plusMinusAverage', n=pma)
        for i, md in enumerate(mds):
            if not mc.isConnected(md + '.output', pma + '.input3D[' + str(i) + ']'):
                mc.connectAttr(md + '.output', pma + '.input3D[' + str(i) + ']', f=True)
        # connect to scale
        dm = ReM_core.setName(node, p='dm', ai='Scale',it=False)
        if not mc.objExists(dm):
            dm = mc.createNode('decomposeMatrix', n=dm)
        if not mc.isConnected(node + '.parentInverseMatrix[0]', dm + '.inputMatrix'):
            mc.connectAttr(node + '.parentInverseMatrix[0]', dm + '.inputMatrix', f=True)
        md = ReM_core.setName(node, p='md', ai='Scale', it=False)
        if not mc.objExists(md):
            md = mc.createNode('multiplyDivide', n=md)
        if not mc.isConnected(dm + '.outputScale', md + '.input1'):
            mc.connectAttr(dm + '.outputScale', md + '.input1', f=True)
        if not mc.isConnected(pma + '.output3D', md + '.input2'):
            mc.connectAttr(pma + '.output3D', md + '.input2', f=True)
        if not mc.isConnected(md + '.output', node + '.scale'):
            mc.connectAttr(md + '.output', node + '.scale', f=True)


@ReM_core.undoable
def surfaceAttach(*nodes, **kwargs):
    """ constraint nodes to surface """
    # init
    nodes = ReM_core.convertToList(nodes)
    scale = ReM_core.getKwargs(kwargs, 'scale', 's', False)
    mesh = [i for i in nodes if mc.objectType(shapes.get_lastShape(i), isType='mesh')]
    nurbs = [i for i in nodes if mc.objectType(shapes.get_lastShape(i), isType='nurbsSurface')]
    nodes = [i for i in nodes if i not in mesh and i not in nurbs]
    grp_sa = []
    # if mesh
    if mesh:
        polyFaces = mc.filterExpand(sm=34) or []
        for node in nodes:
            if mesh[0] in polyFaces:
                faceIndex = mesh[0].split('[')[-1].split(']')[0]
                mesh[0] = mesh[0].split('.')[0]
            else:
                faceIndex = findNearestFaceIndexFromNode(mesh[0], node)
            loft = createLoftFromFaceIndex(mesh[0], faceIndex)
            sa = attachNodeToSurface(loft, node)
            if scale:
                connectScaleToSkinWeight(mesh[0], node, sa)
            mc.parent(node, sa)
            grp_sa.append(sa)
    # if nurbs
    elif nurbs:
        for node in nodes:
            parent = mc.listRelatives(node, p=True) or []
            sa = attachNodeToSurface(nurbs[0], node)
            mc.parent(node, sa)
            if parent:
                mc.parent(sa, parent[0])
            if scale:
                connectScaleToSkinWeight(sa, surface=nurbs[0])
            grp_sa.append(sa)
    # return
    return grp_sa

