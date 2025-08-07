__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"


from series.llc.maya.setup.rig_S3 import ReM_core
import attributes, dag, shapes, skin, constraints, curves
import maya.cmds as mc
import maya.mel as mel


@ReM_core.undoable
def makeWire(curve, mesh, roots, **kwargs):
    # init
    roots = ReM_core.convertToList(roots)
    curveAttach = ReM_core.getKwargs(kwargs, 'curveAttach', 'ca', True)
    tangentConstraint = ReM_core.getKwargs(kwargs, 'tangentConstraint', 'tang', True)
    petoc = attributes.getConnection(curve, 'polyEdgeToCurve')
    joints = [ReM_core.setName(r, p='sk', it=False) for r in roots]
    # get last curveConnexion
    curveShape = shapes.get_lastShape(curve)
    curveInput = mc.listConnections(curveShape + '.create', s=True, d=False, p=True) or []
    # get last meshConnexion
    # meshShape = shapes.get_lastShape(mesh)
    meshInput = mc.listConnections(mesh + '.inMesh', s=True, d=False, p=True) or []
    # deform curve
    if mc.nodeType(curveInput) == 'skinCluster':
        curves.deformCurveWithClusters(curve, joints)
    else:
        skincluster = mc.skinCluster(joints, curve, tsb=True, bm=0, sm=0, nw=1, wd=0)
        skincluster = skin.SkinCluster(skincluster[0])
        skincluster.makeLocal(bpm=False)
    # debug
    debug = ReM_core.getKwargs(kwargs, 'debug', 'd', True)
    if debug:
        print '\n---------- makeWire ----------'
        print '\t- roots:', roots
        print '\t- joints:', joints
        print '\t- petoc:', petoc
        print '\t- curveInput:', curveInput
        print '\t- meshInput:', meshInput
    # add wire
    wire = ReM_core.setName(curve, p='wire')
    wire = mel.eval('wire -gw false -en 1 -ce 0 -li 0 -dds 0 10000 -n {0} -w {1} {2};'.format(wire, curve, mesh))[0]
    # connect petoc to meshInput
    if meshInput and petoc:
        mc.connectAttr(meshInput[0], petoc + '.inputPolymesh', f=True)
        # if mc.attributeQuery('geomMatrix', n=meshInput[0].split('.')[0], ex=True):
        #     mc.connectAttr(meshInput[0].split('.')[0] + '.geomMatrix', petoc + '.inputMat', f=True)
    # connect curveConnexion or shapeOrig to baseWire
    if curveInput:
        mc.connectAttr(curveInput[0], wire + '.baseWire[0]', f=True)
    else:
        mc.connectAttr(curveShape + 'Orig.worldSpace', wire + '.baseWire[0]', f=True)
    mc.delete(curve + 'BaseWire')
    # make roots curve attach and tangent constraint
    for root in roots:
        parent = mc.listRelatives(root, p=True) or []
        poci = ReM_core.setName(root, p='poci')
        pomi = ReM_core.setName(root, p='pomi', ai='Tang')
        if debug:
            print '\t', root, ':'
            print '\t\tparent:', parent
            print '\t\tpoci:', poci
            print '\t\tpomi:', pomi
        if curveAttach:
            ca = constraints.curveAttach(curve, root)[0]
            if curveInput:
                mc.connectAttr(curveInput[0], poci + '.inputCurve', f=True)
            # scale
            name = ReM_core.setName(root, p='scl')
            scl = dag.createTransform(root, n=name, p='parent')[0]
            mc.parent(scl, w=True)
            mc.setAttr(scl + '.rotate', 0, 0, 0)
            mc.parent(scl, ca)
            mc.parent(root, scl)
            constraints.connectScaleToSkinWeight(scl, surface=mesh)
        if tangentConstraint:
            mc.parent(root, world=True)
            tangent = constraints.tangentConstraint(mesh, curve, ca, [1, 0, 0], [0, 1, 0])[0]
            if meshInput:
                mc.connectAttr(meshInput[0], pomi + '.inMesh', f=True)
                mc.connectAttr(meshInput[0], tangent + '.target[0].targetGeometry', f=True)
            mc.parent(root, scl)
            if parent:
                mc.parent(ca, parent[0])

# --------------------------------------------------------------------
# CLUSTER
# --------------------------------------------------------------------


@ReM_core.undoable
def createClusters(*nodes, **kwargs):
    # init
    nodes = ReM_core.convertToList(nodes)
    root = ReM_core.getKwargs(kwargs, 'root', 'r', 'parent')
    clusters = []
    # add cluster
    for node in nodes:
        # create cluster
        mc.select(clear=True)
        cluster = ReM_core.setName(node, p='clst', it=False)
        if not mc.objExists(cluster):
            cluster = mc.deformer(n=cluster, type='cluster')[0]
        multMat = ReM_core.setName(node, p='mltm', it=True)
        multMat = mc.createNode('multMatrix', n=multMat)
        # set root
        if root == 'parent':
            root = mc.listRelatives(node, p=True)[0]
        # node output
        if not mc.isConnected(node + '.worldMatrix', cluster + '.matrix'):
            mc.connectAttr(node + '.worldMatrix', cluster + '.matrix', f=True)
        if not mc.isConnected(node + '.worldMatrix', multMat + '.matrixIn[0]'):
            mc.connectAttr(node + '.worldMatrix', multMat + '.matrixIn[0]', f=True)
        # root output
        if not mc.isConnected(root + '.worldMatrix', cluster + '.preMatrix'):
            mc.connectAttr(root + '.worldMatrix', cluster + '.preMatrix', f=True)
        if not mc.isConnected(root + '.worldInverseMatrix', cluster + '.bindPreMatrix'):
            mc.connectAttr(root + '.worldInverseMatrix', cluster + '.bindPreMatrix', f=True)
        if not mc.isConnected(root + '.worldInverseMatrix', multMat + '.matrixIn[1]'):
            mc.connectAttr(root + '.worldInverseMatrix', multMat + '.matrixIn[1]', f=True)
        # multMat output
        if not mc.isConnected(multMat + '.matrixSum', cluster + '.weightedMatrix'):
            mc.connectAttr(multMat + '.matrixSum', cluster + '.weightedMatrix', f=True)
        # append
        clusters.append(cluster)
    mc.select(nodes)
    return clusters

