__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"


from series.llc.maya.setup.rig_S3 import ReM_core
import shapes
import maya.cmds as mc
import maya.api.OpenMaya as om
import math


# --------------------------------------------------------------------
# GENERAL
# --------------------------------------------------------------------


def get_type(node, shape=False):
    """ get type of node """
    if shape:
        node = shapes.get_lastShape(node)
    node_type = mc.nodeType(node)
    return node_type


def addNodeTypeAttribute(node, nodeType):
    """ add nodeType attribute on node """
    # create nodeType attribute
    if not mc.attributeQuery('nodeType', node = node, ex = True):
        mc.addAttr(node, ln = 'nodeType', dt = 'string')
    nodeTypeAttr = '{0}.nodeType'.format(node)
    mc.setAttr(nodeTypeAttr, e = True, cb = True, l = False)
    mc.setAttr(nodeTypeAttr, nodeType, typ = 'string')
    mc.setAttr(nodeTypeAttr, e = True, cb = True, l = True)


def createCg(name, parent = None, doCtrlSet = True, doSkinSet = True):
    ''' create controlGroup '''
    # create cg node
    if not mc.objExists('cg_{0}'.format(name)):
        cg = mc.createNode('network', n = 'cg_{0}'.format(name))
    else: cg = 'cg_{0}'.format(name)
    # create nodeType attribute
    addNodeTypeAttribute(cg, 'controlGroup')
    # create name attribute
    if not mc.attributeQuery('name', node = cg, ex = True):
        mc.addAttr(cg, ln = 'name', dt = 'string')
    nameAttr = '{0}.name'.format(cg)
    mc.setAttr(nameAttr, name, typ = 'string')
    # create tplGroup attribute
    if not mc.attributeQuery('tplGroup', node = cg, ex = True):
        mc.addAttr(cg, ln = 'tplGroup', at = 'message')
    if not mc.objExists('tpl_{0}'.format(name)):
        tplGroup = mc.createNode('transform', n = 'tpl_{0}'.format(name))
    else: tplGroup = 'tpl_{0}'.format(name)
    if not mc.isConnected('{0}.message'.format(tplGroup), '{0}.tplGroup'.format(cg)):
        mc.connectAttr('{0}.message'.format(tplGroup), '{0}.tplGroup'.format(cg), f = True)
    try:
        if mc.objExists('TPL'): mc.parent(tplGroup, 'TPL')
    except: pass
    # create rigGroup attribute
    if not mc.attributeQuery('rigGroup', node = cg, ex = True):
        mc.addAttr(cg, ln = 'rigGroup', at = 'message')
    if not mc.objExists('rig_{0}'.format(name)):
        rigGroup = mc.createNode('transform', n = 'rig_{0}'.format(name))
    else: rigGroup = 'rig_{0}'.format(name)
    if not mc.isConnected('{0}.message'.format(rigGroup), '{0}.rigGroup'.format(cg)):
        mc.connectAttr('{0}.message'.format(rigGroup), '{0}.rigGroup'.format(cg), f = True)
    mc.select(cl = True)
    # create ctrlSet attribute_registry.py
    if not mc.attributeQuery('doCtrlSet', node = cg, ex = True):
        mc.addAttr(cg, ln = 'doCtrlSet', at = 'bool')
    if not mc.attributeQuery('ctrlSet', node = cg, ex = True):
        mc.addAttr(cg, ln = 'ctrlSet', at = 'message')
    if doCtrlSet:
        mc.setAttr('{0}.doCtrlSet'.format(cg), True)
        if not mc.objExists('ctrl_{0}'.format(name)):
            ctrlSet = mc.sets(n = 'ctrl_{0}'.format(name))
        else: ctrlSet = 'ctrl_{0}'.format(name)
        if not mc.isConnected('{0}.message'.format(ctrlSet), '{0}.ctrlSet'.format(cg)):
            mc.connectAttr('{0}.message'.format(ctrlSet), '{0}.ctrlSet'.format(cg), f = True)
    # create skinSet attribute_registry.py
    if not mc.attributeQuery('doSkinSet', node = cg, ex = True):
        mc.addAttr(cg, ln = 'doSkinSet', at = 'bool')
    if not mc.attributeQuery('skinSet', node = cg, ex = True):
        mc.addAttr(cg, ln = 'skinSet', at = 'message')
    if doSkinSet:
        mc.setAttr('{0}.doSkinSet'.format(cg), True)
        if not mc.objExists('skin_{0}'.format(name)):
            skinSet = mc.sets(n = 'skin_{0}'.format(name))
        else: skinSet = 'skin_{0}'.format(name)
        if not mc.isConnected('{0}.message'.format(skinSet), '{0}.skinSet'.format(cg)):
            mc.connectAttr('{0}.message'.format(skinSet), '{0}.skinSet'.format(cg), f = True)
    # create parent and children attribute
    if not mc.attributeQuery('parent', node = cg, ex = True):
        mc.addAttr(cg, ln = 'parent', at = 'message')
    if not mc.attributeQuery('children', node = cg, ex = True):
        mc.addAttr(cg, ln = 'children', multi = True, at = 'message')
    if parent:
        index = len(mc.getAttr('{0}.children'.format(cg), multiIndices = True) or [])
        mc.connectAttr('{0}.children[{1}]'.format(parent,index), '{0}.parent'.format(cg), f = True)
        parentCtrlSet = mc.listConnections('{0}.ctrlSet'.format(parent))[0]
        mc.sets(ctrlSet, add = parentCtrlSet)
        parentSkinSet = mc.listConnections('{0}.skinSet'.format(parent))[0]
        mc.sets(skinSet, add = parentSkinSet)
    # create members attribute
    if not mc.attributeQuery('members', node = cg, ex = True):
        mc.addAttr(cg, ln = 'members', multi = True, at = 'message')
    # create templates attribute
    if not mc.attributeQuery('templates', node = cg, ex = True):
        mc.addAttr(cg, ln = 'templates', multi = True, at = 'message')
    # create membersVisibility attribute_registry.py
    if not mc.attributeQuery('membersVisibility', node = cg, ex = True):
        mc.addAttr(cg, ln = 'membersVisibility', at = 'bool')
    membersVisibilityAttr = '{0}.membersVisibility'.format(cg)
    mc.setAttr(membersVisibilityAttr, 1)
    # return
    return cg


def createControl(name, cg=None):
    """ create control """
    mc.select(cl = True)
    # check if root exists
    if mc.objExists('root_{0}'.format(name)):
        raise RuntimeError('root_{0} existe deja'.format(name))
    # create root
    root = mc.joint(n = 'root_{0}'.format(name))
    addNodeTypeAttribute(root, 'root')
    mc.setAttr('{0}.drawStyle'.format(root), 2)
    if cg:
        rigGroup = mc.listConnections(cg + '.rigGroup')[0]
        mc.parent(root, rigGroup)
    # ctrl
    mc.select(cl=True)
    ctrl = mc.joint(n='c_' + name)
    addNodeTypeAttribute(ctrl, 'control')
    mc.parent(ctrl, root)
    mc.disconnectAttr(root + '.scale', ctrl + '.inverseScale')
    mc.setAttr(ctrl + '.translate', 0, 0, 0)
    mc.setAttr(ctrl + '.rotate', 0, 0, 0)
    mc.setAttr(ctrl + '.visibility', k=False, cb=True)
    # skin joint
    mc.select(cl=True)
    sk = mc.joint(n='sk_' + name)
    addNodeTypeAttribute(sk, 'skin')
    mc.parent(sk, root)
    mc.disconnectAttr('{0}.scale'.format(root), '{0}.inverseScale'.format(sk))
    mc.connectAttr('{0}.translate'.format(ctrl), '{0}.translate'.format(sk), f = True)
    mc.connectAttr('{0}.rotate'.format(ctrl), '{0}.rotate'.format(sk), f = True)
    mc.connectAttr('{0}.scale'.format(ctrl), '{0}.scale'.format(sk), f = True)
    mc.connectAttr('{0}.shear'.format(ctrl), '{0}.shear'.format(sk), f = True)
    mc.connectAttr('{0}.rotateOrder'.format(ctrl), '{0}.rotateOrder'.format(sk), f = True)
    mc.connectAttr('{0}.jointOrient'.format(ctrl), '{0}.jointOrient'.format(sk), f = True)
    # add nodesId
    if not mc.attributeQuery('nodesId', node = ctrl, ex = True):
        mc.addAttr(ctrl, ln = 'nodesId', multi = True, dt = 'string')
    if not mc.attributeQuery('nodes', node = ctrl, ex = True):
        mc.addAttr(ctrl, ln='nodes', multi = True, at = 'message')
    nodesIdValues = ['template', 'root', 'sk', 'mirror']
    nodesIdNodes = [None, root, sk, None]
    for i in xrange(len(nodesIdValues)):
        mc.setAttr('{0}.nodesId[{1}]'.format(ctrl,i), nodesIdValues[i], type = 'string')
        if nodesIdNodes[i]:
            mc.connectAttr('{0}.message'.format(nodesIdNodes[i]), '{0}.nodes[{1}]'.format(ctrl,i), f = True)
    # add bindPoses
    if not mc.attributeQuery('bindPoseAttrs', node = ctrl, ex = True):
        mc.addAttr(ctrl, ln = 'bindPoseAttrs', multi = True, dt = 'string')
    if not mc.attributeQuery('bindPoseValues', node = ctrl, ex = True):
        mc.addAttr(ctrl, ln = 'bindPoseValues', multi = True, at = 'float')
    keyableAttributes = mc.listAttr(ctrl, v = True, k = True, s = True, lf = True, sn = True) or []
    for i, key in enumerate(keyableAttributes):
        mc.setAttr('{0}.bindPoseAttrs[{1}]'.format(ctrl,i), key, type = 'string')
        mc.setAttr('{0}.bindPoseValues[{1}]'.format(ctrl,i), mc.getAttr('{0}.{1}'.format(ctrl,key)))
    # add parentScale
    if not mc.attributeQuery('parentScale', node = ctrl, ex = True):
        mc.addAttr(ctrl, ln = 'parentScale', at = 'bool', dv = 1)
    rvs = mc.createNode('reverse', n = 'rvs_{0}'.format(name))
    mc.connectAttr('{0}.parentScale'.format(ctrl), '{0}.inputX'.format(rvs), f = True)
    mc.connectAttr('{0}.outputX'.format(rvs), '{0}.segmentScaleCompensate'.format(root), f = True)
    # connect to cg
    if cg:
        index = len(mc.getAttr('{0}.members'.format(cg), multiIndices = True) or [])
        mc.connectAttr('{0}.message'.format(ctrl), '{0}.members[{1}]'.format(cg,index), f = True)
        mc.connectAttr('{0}.membersVisibility'.format(cg), '{0}.visibility'.format(root), f = True)
        ctrlSet = mc.listConnections('cg_tige.ctrlSet')[0]
        mc.sets(ctrl, add = ctrlSet)
    # return
    return ctrl


def getControlRoot(ctrl):
    ''' get root of ctrl '''
    indexes = mc.getAttr('{0}.nodesId'.format(ctrl), mi = True) or []
    for i in indexes:
        value = mc.getAttr('{0}.nodesId[{1}]'.format(ctrl,i))
        if value == 'root':
            index = i
    controlRoot = mc.listConnections('{0}.nodes[{1}]'.format(ctrl,index))[0]
    return controlRoot


def lockChannels(*nodes, **kwargs):
    # init
    nodes = ReM_core.convertToList(nodes)
    translate = ReM_core.getKwargs(kwargs, 'translate', 't', True)
    rotate = ReM_core.getKwargs(kwargs, 'rotate', 'r', True)
    scale = ReM_core.getKwargs(kwargs, 'scale', 's', True)
    # lock channels
    for node in nodes:
        if translate:
            mc.setAttr(node + '.tx', l=True)
            mc.setAttr(node + '.ty', l=True)
            mc.setAttr(node + '.tz', l=True)
        if rotate:
            mc.setAttr(node + '.rx', l=True)
            mc.setAttr(node + '.ry', l=True)
            mc.setAttr(node + '.rz', l=True)
        if scale:
            mc.setAttr(node + '.sx', l=True)
            mc.setAttr(node + '.sy', l=True)
            mc.setAttr(node + '.sz', l=True)


# --------------------------------------------------------------------
# CREATE DAG
# --------------------------------------------------------------------


class DagNode(object):

    def __init__(self, dagNode=None, **kwargs):
        """
        :param name:
        :param kwargs: type: type of node
        :return:
        """
        # init
        self.name = dagNode
        dagType = ReM_core.getKwargs(kwargs, 'type', 'typ', 'transform')
        worldPosition = ReM_core.getKwargs(kwargs, 'worldPosition', 'wp', [0, 0, 0])
        translate = ReM_core.getKwargs(kwargs, 'translate', 't', [0,0,0])
        rotate = ReM_core.getKwargs(kwargs, 'rotate', 'r', [0,0,0])
        scale = ReM_core.getKwargs(kwargs, 'scale', 's', [1,1,1])
        parent = ReM_core.getKwargs(kwargs, 'parent', 'p', None)
        childs = ReM_core.getKwargs(kwargs, 'childs', 'c', None)
        # check node attribute
        if dagNode is not None:
            if not isinstance(dagNode, basestring):
                raise AttributeError('[DagNode] --- the given node attribute is not a string')
        # create if not exist
        if dagNode is not None and self.isDagNode():
            self.name = dagNode
        else:
            if dagType == 'locator':
                if dagNode is None:
                    self.name = 'locator1'
                    if mc.objExists(self.name):
                        name = ReM_core.Name(self.name)
                        self.name = name.increment()
                self.name = mc.spaceLocator(n=self.name)[0]
            elif dagType == 'joint':
                if dagNode is None:
                    self.name = 'joint1'
                    if mc.objExists(self.name):
                        name = ReM_core.Name(self.name)
                        self.name = name.increment()
                self.name = mc.createNode('joint', n=self.name)
            else:
                if dagNode is None:
                    self.name = 'transform1'
                    if mc.objExists(self.name):
                        name = ReM_core.Name(self.name)
                        self.name = name.increment()
                self.name = mc.createNode('transform', n=self.name)
        self.nodeType = mc.nodeType(self.name)
        # matrix
        self.worldMatrix = self.getWorldMatrix()
        self.parentMatrix = self.getParentMatrix()
        self.parentInverseMatrix = self.getParentInverseMatrix()
        self.matrix = self.getMatrix()
        # world position, translate, rotate and scale
        if 'worldPosition' in kwargs or 'wp' in kwargs:
            self.setWorldPosition(worldPosition)
        if 'translate' in kwargs or 't' in kwargs:
            self.setTranslate(translate)
        if 'rotate' in kwargs or 'r' in kwargs:
            self.setRotate(rotate)
        if 'scale' in kwargs or 's' in kwargs:
            self.setScale(scale)
        self.worldPosition = self.getWorldPosition()
        self.translate = self.getTranslate()
        self.rotate = self.getRotate()
        self.scale = self.getScale()
        # hierarchy
        if 'parent' in kwargs or 'p' in kwargs:
            self.setParent(parent)
        if 'childs' in kwargs or 'c' in kwargs:
            self.setChilds(childs)
        self.parent = self.getParent()
        self.childs = self.getChilds()

    def isDagNode(self):
        """ check if object exist and if is a dag node """
        result = False
        if mc.objExists(self.name) and mc.objectType(self.name, isAType='transform'):
            result = True
        return result

    # Matrix and transforms

    def getWorldMatrix(self):
        """ get the world matrix of node """
        matrix = mc.getAttr(self.name + '.worldMatrix')
        self.worldMatrix = om.MMatrix(matrix)
        return self.worldMatrix

    def getParentMatrix(self):
        """ get the parent matrix of node """
        matrix = mc.getAttr(self.name + '.parentMatrix')
        self.parentMatrix = om.MMatrix(matrix)
        return self.parentMatrix

    def getParentInverseMatrix(self):
        """ get the parent inverse matrix of node """
        matrix = mc.getAttr(self.name + '.parentInverseMatrix')
        self.parentInverseMatrix = om.MMatrix(matrix)
        return self.parentInverseMatrix

    def getMatrix(self):
        """ get the local matrix of node """
        self.matrix = self.worldMatrix * self.parentInverseMatrix
        return self.matrix

    def getWorldPosition(self):
        """ get the world position of node """
        mTransformMtx = om.MTransformationMatrix(self.worldMatrix)
        position = mTransformMtx.translation(om.MSpace.kWorld)
        self.worldPosition = [position.x, position.y, position.z]
        return self.worldPosition

    def getTranslate(self, matrix=None):
        """ get the translate of node """
        if matrix is None:
            matrix = om.MMatrix(((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
        mTransformMtx = om.MTransformationMatrix(matrix)
        translate = mTransformMtx.translation(om.MSpace.kWorld)
        self.translate = [translate.x, translate.y, translate.z]
        return self.translate

    def getRotate(self, matrix=None):
        """ get the rotate of node """
        if matrix is None:
            matrix = om.MMatrix(((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
        rotateOrder = mc.getAttr(self.name + '.rotateOrder')
        eulerRotate = om.MTransformationMatrix(matrix).rotation()
        eulerRotate.reorderIt(rotateOrder)
        self.rotate = [math.degrees(angle) for angle in (eulerRotate.x, eulerRotate.y, eulerRotate.z)]
        return self.rotate

    def getScale(self, matrix=None):
        """ get the scale of node """
        if matrix is None:
            matrix = om.MMatrix(((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
        self.scale = om.MTransformationMatrix(matrix).scale(om.MSpace.kWorld)
        return self.scale

    def setWorldPosition(self, worldPosition=None):
        """ set the world position of node """
        if worldPosition is None:
            worldPosition = [0, 0, 0]
        matrix = om.MMatrix(((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (worldPosition[0], worldPosition[1], worldPosition[2], 1)))
        matrix = matrix * self.parentInverseMatrix
        translate = self.getTranslate(matrix)
        mc.setAttr(self.name + '.translate', translate[0], translate[1], translate[2])

    def setTranslate(self, translate=None):
        """ set the translate of node """
        if translate is None:
            translate = [0, 0, 0]
        mc.setAttr(self.name + '.translate', translate[0], translate[1], translate[2])

    def setRotate(self, rotate=None):
        """ set the translate of node """
        if rotate is None:
            rotate = [0, 0, 0]
        mc.setAttr(self.name + '.rotate', rotate[0], rotate[1], rotate[2])

    def setScale(self, scale=None):
        """ set the translate of node """
        if scale is None:
            scale = [1, 1, 1]
        if mc.getAttr(self.name + '.scaleX', se=True):
            mc.setAttr(self.name + '.scaleX', scale[0])
        if mc.getAttr(self.name + '.scaleY', se=True):
            mc.setAttr(self.name + '.scaleY', scale[1])
        if mc.getAttr(self.name + '.scaleZ', se=True):
            mc.setAttr(self.name + '.scaleZ', scale[2])
        # mc.setAttr(self.name + '.scale', scale[0], scale[1], scale[2])

    # Hierarchy

    def getParent(self):
        """ get node parent """
        parent = mc.listRelatives(self.name, parent=True, type='transform') or []
        if parent:
            self.parent = parent[0]
        else:
            self.parent = None
        return self.parent

    def getChilds(self):
        """ get node childs """
        childs = mc.listRelatives(self.name, children=True, type='transform') or []
        if childs:
            self.childs = childs
        else:
            self.childs = None
        return self.childs

    def setParent(self, parent=None):
        """ set the parent of node """
        if parent is None:
            if self.parent:
                mc.parent(self.name, world=True)
        else:
            parent = DagNode(parent)
            mc.parent(self.name, parent.name)

    def setChilds(self, childs=None):
        if childs is None:
            childs = []
        print childs
        childs = ReM_core.convertToList(childs)
        for child in childs:
            child = DagNode(child)
            mc.parent(child.name, self.name)

    def createRoot(self, name=None, **kwargs):
        dagType = ReM_core.getKwargs(kwargs, 'type', 't', 'transform')
        prefixe = ReM_core.getKwargs(kwargs, 'prefixe', 'p', None)
        if name is not None:
            newName = name
        else:
            name = ReM_core.Name(self.name)
            if prefixe:
                newName = name.setPrefixe(prefixe)
            else:
                newName = name.setPrefixe('root')
                if mc.objExists(newName):
                    newName = name.setPrefixe('inf')
                if mc.objExists(newName):
                    newName = name.setPrefixe('pose')
                if mc.objExists(newName):
                    newName = name.setPrefixe('grp')
                if mc.objExists(newName):
                    newName = ReM_core.Name(dagType).increment()
        root = DagNode(newName, type=dagType)
        root.alignToPivot(self.name)
        root.setParent(self.parent)
        root.setChilds(self.name)

    # Align

    def alignToPivot(self, node=None):
        if node is not None:
            node = DagNode(node)
        matrix = node.worldMatrix * self.parentInverseMatrix
        self.setTranslate(self.getTranslate(matrix))
        self.setRotate(self.getRotate(matrix))
        self.setScale(self.getScale(matrix))

    def alignToCenter(self, *elements):
        # init
        elements = ReM_core.convertToList(elements)
        # get centers
        bbox = mc.exactWorldBoundingBox(elements, ii=True)
        centerX = (bbox[0] + bbox[3]) / 2.0
        centerY = (bbox[1] + bbox[4]) / 2.0
        centerZ = (bbox[2] + bbox[5]) / 2.0
        if centerX == 0 and centerY == 0 and centerZ == 0:
            for i in elements:
                    centers = mc.xform(i, q=True, ws=True, t=True) or []
                    centersCheck = [True for c in centers if c != 0]
                    if not centersCheck:
                        centers = mc.xform(i, q=True, ws=True, bb=True) or []
                    centers = [centers[i:i+3] for i in range(0, len(centers), 3)]
                    for center in centers:
                        centerX += center[0]
                        centerY += center[1]
                        centerZ += center[2]
                    centerX /= len(centers)
                    centerY /= len(centers)
                    centerZ /= len(centers)
            centerX /= len(elements)
            centerY /= len(elements)
            centerZ /= len(elements)
        # convert to matrix
        matrix = om.MMatrix(((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (centerX, centerY, centerZ, 1)))
        matrix = matrix * self.parentInverseMatrix
        # set translate, rotate, scale
        self.setTranslate(self.getTranslate(matrix))

    def aimOn(self, aim=None, **kwargs):
        # init
        if aim is not None:
            if isinstance(aim, basestring):
                aim = DagNode(aim)
            elif isinstance(aim, list) and all(isinstance(x, (int, float)) for x in aim) and len(aim) == 3:
                aim = DagNode(wp=aim)
            else:
                raise AttributeError('[DagNode][aimOn] --- the aim attribute isn\'t valid')
        up = ReM_core.getKwargs(kwargs, 'up', 'u', None)
        deleteUp = False
        if up is not None:
            deleteUp = True
            if isinstance(up, basestring):
                if mc.objExists(up):
                    deleteUp = False
                up = DagNode(up)
            elif isinstance(up, list) and all(isinstance(x, (int, float)) for x in up) and len(up) == 3:
                print up
                up = DagNode(wp=up)
            else:
                raise AttributeError('[DagNode][aimOn] --- the up attribute isn\'t valid')
        aimAxis = ReM_core.getKwargs(kwargs, 'aimAxis', 'aa', 'X')
        aimVector = [1,0,0]
        if aimAxis == 'X':
            aimVector = [1,0,0]
        elif aimAxis == 'Y':
            aimVector = [0,1,0]
        elif aimAxis == 'Z':
            aimVector = [0,0,1]
        upAxis = ReM_core.getKwargs(kwargs, 'upAxis', 'ua', 'Y')
        upVector = [0,1,0]
        if upAxis == 'X':
            upVector = [1,0,0]
        elif upAxis == 'Y':
            upVector = [0,1,0]
        elif upAxis == 'Z':
            upVector = [0,0,1]
        # aim dagNode
        if up is not None:
            aimConstraint = mc.aimConstraint(aim.name, self.name, aim=aimVector, u=upVector, wut='object', wuo=up.name)
        else:
            aimConstraint = mc.aimConstraint(aim.name, self.name, aim=aimVector, u=upVector, wut='vector')
        mc.delete(aimConstraint)
        if deleteUp:
            mc.delete(up.name)


@ReM_core.undoable
def createDagNodeOnPivots(*nodes, **kwargs):
    # init
    nodes = ReM_core.convertToList(nodes)
    dagType = ReM_core.getKwargs(kwargs, 'type', 'typ', 'transform')
    parent = ReM_core.getKwargs(kwargs, 'parent', 'p', None)
    prefixe = ReM_core.getKwargs(kwargs, 'prefixe', 'pref', None)
    # creation
    for node in nodes:
        node = DagNode(node)
        if parent == 'insert':
            node.createRoot(type=dagType)
        else:
            if prefixe and prefixe != 'none':
                name = ReM_core.Name(node.name).setPrefixe(prefixe)
            else:
                if dagType == 'joint':
                    prefixe = 'jnt'
                elif dagType == 'locator':
                    prefixe = 'loc'
                else:
                    prefixe = 'trs'
                name = ReM_core.Name(node.name).setPrefixe(prefixe)
            dagNode = DagNode(name, type=dagType)
            dagNode.alignToPivot(node.name)
            if parent is None or parent == 'world':
                pass
            elif parent == 'node':
                dagNode.setParent(node.name)
            elif parent == 'parent':
                dagNode.setParent(node.parent)
            else:
                parentNode = DagNode(parent)
                dagNode.setParent(parentNode.name)


@ReM_core.undoable
def createDagNodeOnCenter(*nodes, **kwargs):
    # init
    nodes = ReM_core.convertToList(nodes)
    dagType = ReM_core.getKwargs(kwargs, 'type', 'typ', 'transform')
    parent = ReM_core.getKwargs(kwargs, 'parent', 'p', None)
    prefixe = ReM_core.getKwargs(kwargs, 'prefixe', 'pref', None)
    # creation
    if not nodes:
        mc.error('[ReM_liTools][createDagNodeOnCenter] - nodes is None')
    name = ReM_core.Name(dagType)
    if prefixe and prefixe != 'none':
        name.setPrefixe(prefixe)
    name = name.increment()
    dagNode = DagNode(name, type=dagType)
    dagNode.alignToCenter(nodes)
    if parent != 'world' and parent != 'parent' and parent != 'node' and parent != 'insert':
        dagNode.setParent(parent)


@ReM_core.undoable
def createDagNodeOnComponents(*nodes, **kwargs):
    # init
    nodes = ReM_core.convertToList(nodes)
    dagType = ReM_core.getKwargs(kwargs, 'type', 'typ', 'transform')
    componentType = ReM_core.getKwargs(kwargs, 'componentType', 'ctyp', 'vertex')
    parent = ReM_core.getKwargs(kwargs, 'parent', 'p', None)
    components = []
    # get components
    if mc.selectMode(q=True, o=True):
        for node in nodes:
            if componentType == 'edge':
                components.extend(mc.ls(node + '.e[*]', fl=True))
            elif componentType == 'face':
                components.extend(mc.ls(node + '.f[*]', fl=True))
            elif componentType == 'point':
                components.extend(mc.ls(node + '.ep[*]', fl=True))
            elif componentType == 'cv':
                components.extend(mc.ls(node + '.cv[*]', fl=True))
            else:
                components.extend(mc.ls(node + '.vtx[*]', fl=True))
                components.extend(mc.ls(node + '.cv[*]', fl=True))
    else:
        components = nodes
    # creation
    for component in components:
        dagNode = DagNode(type=dagType)
        dagNode.alignToCenter(component)
        if parent != 'world' and parent != 'parent' and parent != 'node' and parent != 'insert':
            dagNode.setParent(parent)


@ReM_core.undoable
def createDagNodeOnShells(*nodes, **kwargs):
    # init
    nodes = ReM_core.convertToList(nodes)
    dagType = ReM_core.getKwargs(kwargs, 'type', 'typ', 'transform')
    parent = ReM_core.getKwargs(kwargs, 'parent', 'p', None)
    # creation
    for node in nodes:
        shells = shapes.get_meshShells(node)
        for shell in shells:
            dagNode = DagNode(type=dagType)
            dagNode.alignToCenter(shell)
            if parent != 'world' and parent != 'parent' and parent != 'node' and parent != 'insert':
                    dagNode.setParent(parent)


@ReM_core.undoable
def createDagNode(*nodes, **kwargs):
    # init
    nodes = ReM_core.convertToList(nodes)
    dagType = ReM_core.getKwargs(kwargs, 'type', 'typ', 'transform')
    align = ReM_core.getKwargs(kwargs, 'align', 'a', 'pivot')
    componentType = ReM_core.getKwargs(kwargs, 'componentType', 'ctyp', 'vertex')
    parent = ReM_core.getKwargs(kwargs, 'parent', 'p', None)
    prefixe = ReM_core.getKwargs(kwargs, 'prefixe', 'pref', None)
    # creation
    if nodes:
        if align == 'center':
            createDagNodeOnCenter(nodes, type=dagType, parent=parent, prefixe=prefixe)
        elif align == 'component':
            createDagNodeOnComponents(nodes, type=dagType, componentType=componentType, parent=parent, prefixe=prefixe)
        elif align == 'shell':
            createDagNodeOnShells(nodes, type=dagType, parent=parent, prefixe=prefixe)
        else:
            createDagNodeOnPivots(nodes, type=dagType, parent=parent, prefixe=prefixe)
    else:
        DagNode(type=dagType)


def convertToVertexSelection(selection):
    """ convert selection to vertex selection """
    mc.select(clear=True)
    if mc.selectType(q=True, ocm=False, v=True):
        mc.select(selection)
    elif mc.selectType(q=True, ocm=False, fc=True):
        vertex = mc.polyListComponentConversion(selection, ff=True, tv=True)
        mc.select(vertex)
    elif mc.selectType(q=True, ocm=False, eg=True):
        vertex = mc.polyListComponentConversion(selection, fe=True, tv=True)
        mc.select(vertex)
    else:
        if mc.selectMode(q=True, object=True):
            for sel in ReM_core.convertToList(selection):
                mc.select(sel + '.vtx[*]', add=True)
        else:
            for sel in selection:
                mc.select(sel + '.vtx[*]', add=True)
    vertex = mc.ls(sl=True, fl=True)
    return vertex


def alignDagOnCenter(selection, dag):
    """ align dag on center of selection """
    # init
    selection = ReM_core.convertToList(selection)
    # get center
    bbox = mc.exactWorldBoundingBox(selection, ii=True)
    print bbox
    center_x = (bbox[0] + bbox[3]) / 2.0
    center_y = (bbox[1] + bbox[4]) / 2.0
    center_z = (bbox[2] + bbox[5]) / 2.0
    print center_x, center_y, center_z
    mc.setAttr(dag + '.translate', center_x, center_y, center_z)


def alignDagOnPivot(node, dag):
    pos = mc.xform(node, q=True, ws=True, piv=True)
    rot = mc.xform(node, q=True, ws=True, rotation=True)
    mc.setAttr(dag + '.translate', pos[0], pos[1], pos[2])
    if mc.nodeType(dag) == 'joint':
        mc.setAttr(dag + '.rotate', 0, 0, 0)
        mc.setAttr(dag + '.jointOrient', rot[0], rot[1], rot[2])
    else:
        mc.setAttr(dag + '.rotate', rot[0], rot[1], rot[2])


def parentNodes(*nodes, **kwargs):
    # init
    nodes = ReM_core.convertToList(nodes)
    parent = ReM_core.getKwargs(kwargs, 'parent', 'p', 'world')
    node = ReM_core.getKwargs(kwargs, 'node', 'n', '')
    """ parent nodes """
    if mc.objExists(parent):
        mc.parent(nodes, parent)
    elif parent == 'world':
        for n in nodes:
            if mc.listRelatives(n, p=True):
                mc.parent(n, world=True)
    elif parent == 'node':
        mc.parent(nodes, node)
    elif parent == 'parent':
        for n in nodes:
            first_parent = mc.listRelatives(node, p=True, f=True) or []
            if first_parent:
                mc.parent(n, first_parent[0])
    elif parent == 'insert':
        for n in nodes:
            first_parent = mc.listRelatives(node, p=True, f=True) or []
            if first_parent:
                mc.parent(n, first_parent[0])
            mc.parent(node, n)
    elif not mc.objExists(parent):
        new_parent = mc.createNode('transform', n=parent)
        mc.parent(nodes, new_parent)


@ReM_core.undoable
def createTransform(*nodes, **kwargs):
    """
    :param nodes: selection or list of nodes
    :param kwargs: name, align, parent
    :return: transforms created
    """
    # init
    nodes = ReM_core.convertToList(nodes)
    name = ReM_core.getKwargs(kwargs, 'name', 'n', 'transform1')
    align = ReM_core.getKwargs(kwargs, 'align', 'a', 'pivot')
    parent = ReM_core.getKwargs(kwargs, 'parent', 'p', 'world')
    center = ReM_core.getKwargs(kwargs, 'center', 'c', '')
    aim = ReM_core.getKwargs(kwargs, 'aim', 'ai', '')
    aim_axis = ReM_core.getKwargs(kwargs, 'aimAxis', 'aa', 'X')
    up = ReM_core.getKwargs(kwargs, 'up', 'up', '')
    up_axis = ReM_core.getKwargs(kwargs, 'upAxis', 'ua', 'Y')
    transforms = []
    # check kwargs
    available_align = ['center', 'pivot', 'component', 'shell', 'custom']
    if align not in available_align:
        mc.error('[createTransform] --- available arguments for align are: ' + str(available_align))
    # create dags
    if nodes:
        if align == 'center':
            transforms = mc.createNode('transform', n=name)
            alignDagOnCenter(nodes, transforms)
            if len(nodes) == 1:
                parentNodes(transforms, n=nodes[0], p=parent)
        elif align == 'pivot':
            for node in nodes:
                if 'name' and 'n' not in kwargs:
                    nodeParent = mc.listRelatives(node, p=True) or []
                    name_root = ReM_core.setName(node, p='root', it=False)
                    name_inf = ReM_core.setName(node, p='inf', it=False)
                    name_pose = ReM_core.setName(node, p='pose', it=False)
                    if nodeParent:
                        if nodeParent[0] == name_root:
                            name = name_inf
                        elif nodeParent[0] == name_inf:
                            name = name_pose
                        else:
                            name = name_root
                    else:
                        name = name_root
                transform = mc.createNode('transform', n=name)
                alignDagOnPivot(node, transform)
                parentNodes(transform, n=node, p=parent)
                transforms.append(transform)
        elif align == 'component':
            for node in nodes:
                transform = mc.createNode('transform', n=name)
                alignDagOnCenter(node, transform)
                transforms.append(transform)
        elif align == 'shell':
            for node in nodes:
                shells = shapes.get_meshShells(node)
                for shell in shells:
                    transform = mc.createNode('transform', n=name)
                    alignDagOnCenter(shell, transform)
                    transforms.append(transform)
        elif align == 'custom':
            for node in nodes:
                if 'name' and 'n' not in kwargs:
                    name = ReM_core.setName(node, p='trs', it=False)
                transforms = mc.createNode('transform', n=name)
                alignDagOnCenter(node + center, transforms)
                aim_node = mc.createNode('transform', n=(name + '_aim'))
                alignDagOnCenter(node + aim, aim_node)
                up_node = mc.createNode('transform', n=(name + '_up'))
                alignDagOnCenter(node + up, up_node)
                if aim_axis == 'X':
                    aim_vector = [1,0,0]
                elif aim_axis == 'Y':
                    aim_vector = [0,1,0]
                elif aim_axis == 'Z':
                    aim_vector = [0,0,1]
                if up_axis == 'X':
                    up_vector = [1,0,0]
                elif up_axis == 'Y':
                    up_vector = [0,1,0]
                elif up_axis == 'Z':
                    up_vector = [0,0,1]
                aim_constraint = mc.aimConstraint(aim_node, transforms, aim=aim_vector, u=up_vector, wut='object', wuo=up_node)
                mc.delete(aim_constraint)
                mc.delete(aim_node)
                mc.delete(up_node)
    else:
        transforms = mc.createNode('transform', n=name)
    if nodes:
        mc.select(nodes)
    return transforms


@ReM_core.undoable
def createLocator(*nodes, **kwargs):
    """
    :param nodes: selection or list of nodes
    :param kwargs: name, align, parent
    :return: locs created
    """
    # init
    nodes = ReM_core.convertToList(nodes)
    name = ReM_core.getKwargs(kwargs, 'name', 'n', 'locator1')
    align = ReM_core.getKwargs(kwargs, 'align', 'a', 'center')
    parent = ReM_core.getKwargs(kwargs, 'parent', 'p', 'world')
    center = ReM_core.getKwargs(kwargs, 'center', 'c', '')
    aim = ReM_core.getKwargs(kwargs, 'aim', 'ai', '')
    aim_axis = ReM_core.getKwargs(kwargs, 'aimAxis', 'aa', 'X')
    up = ReM_core.getKwargs(kwargs, 'up', 'up', '')
    up_axis = ReM_core.getKwargs(kwargs, 'upAxis', 'ua', 'Y')
    locs = []
    # create dags
    if nodes:
        if align == 'center':
            locs = mc.spaceLocator(n=name)[0]
            alignDagOnCenter(nodes, locs)
        elif align == 'pivot':
            for node in nodes:
                if 'name' and 'n' not in kwargs:
                    name = ReM_core.setName(node, p='tpl')
                loc = mc.spaceLocator(n=name)[0]
                alignDagOnPivot(node, loc)
                parentNodes(loc, n=node, p=parent)
                locs.append(loc)
        elif align == 'component':
            for node in nodes:
                loc = mc.spaceLocator(n=name)[0]
                alignDagOnCenter(node, loc)
                locs.append(loc)
        elif align == 'shell':
            for node in nodes:
                shells = shapes.get_meshShells(node)
                for shell in shells:
                    loc = mc.spaceLocator(n=name)[0]
                    alignDagOnCenter(shell, loc)
                    locs.append(loc)
        elif align == 'custom':
            for node in nodes:
                if 'name' and 'n' not in kwargs:
                    name = ReM_core.setName(node, p='loc', it=False)
                transforms = mc.createNode('transform', n=name)
                alignDagOnCenter(node + center, transforms)
                aim_node = mc.createNode('transform', n=(name + '_aim'))
                alignDagOnCenter(node + aim, aim_node)
                up_node = mc.createNode('transform', n=(name + '_up'))
                alignDagOnCenter(node + up, up_node)
                if aim_axis == 'X':
                    aim_vector = [1,0,0]
                elif aim_axis == 'Y':
                    aim_vector = [0,1,0]
                elif aim_axis == 'Z':
                    aim_vector = [0,0,1]
                if up_axis == 'X':
                    up_vector = [1,0,0]
                elif up_axis == 'Y':
                    up_vector = [0,1,0]
                elif up_axis == 'Z':
                    up_vector = [0,0,1]
                aim_constraint = mc.aimConstraint(aim_node, transforms, aim=aim_vector, u=up_vector, wut='object', wuo=up_node)
                mc.delete(aim_constraint)
                mc.delete(aim_node)
                mc.delete(up_node)

    else:
        locs = mc.spaceLocator(n=name)
    mc.select(nodes)
    return locs


@ReM_core.undoable
def createJoint(*nodes, **kwargs):
    """
    :param nodes: selection or list of nodes
    :param kwargs: name, align, parent
    :return: joints created
    """
    # init
    nodes = ReM_core.convertToList(nodes)
    name = ReM_core.getKwargs(kwargs, 'name', 'n', 'joint1')
    align = ReM_core.getKwargs(kwargs, 'align', 'a', 'pivot')
    parent = ReM_core.getKwargs(kwargs, 'parent', 'p', 'world')
    joint_type = ReM_core.getKwargs(kwargs, 'type', 't', 'joint')
    center = ReM_core.getKwargs(kwargs, 'center', 'c', '')
    aim = ReM_core.getKwargs(kwargs, 'aim', 'ai', '')
    aim_axis = ReM_core.getKwargs(kwargs, 'aimAxis', 'aa', 'X')
    up = ReM_core.getKwargs(kwargs, 'up', 'up', '')
    up_axis = ReM_core.getKwargs(kwargs, 'upAxis', 'ua', 'Y')
    joints = []
    # create dags
    if nodes:
        if align == 'center':
            tmp = createTransform(nodes, a='center')
            mc.select(tmp)
            joints = mc.joint(n=name)
            joints = mc.parent(joints, w=True)
            mc.delete(tmp)
        elif align == 'pivot':
            for node in nodes:
                if 'name' and 'n' not in kwargs:
                    if joint_type == 'joint':
                        name = ReM_core.setName(node, p='jnt')
                    elif joint_type == 'skin':
                        name = ReM_core.setName(node, p='sk')
                    elif joint_type == 'template':
                        name = ReM_core.setName(node, p='tpl')
                mc.select(node)
                joint = mc.joint(n=name)
                joint = mc.parent(joint, w=True)[0]
                parentJoint = mc.listRelatives(joint, p=True)
                if parentJoint:
                    mc.setAttr(parentJoint[0] + '.scale', 1, 1, 1)
                    mc.setAttr(joint + '.scale', 1, 1, 1)
                    mc.parent(joint, w=True)
                    mc.delete(parentJoint)
                alignDagOnPivot(node, joint)
                parentNodes(joint, n=node, p=parent)
                joints.append(joint)
        elif align == 'component':
            for node in nodes:
                mc.select(node)
                joint = mc.joint(n=name)
                joint = mc.parent(joint, w=True)[0]
                alignDagOnCenter(node, joint)
                parentNodes(joint, n=node, p=parent)
                joints.append(joint)
        elif align == 'shell':
            for node in nodes:
                shells = shapes.get_meshShells(node)
                for shell in shells:
                    mc.select(shell)
                    joint = mc.joint(n=name)
                    joint = mc.parent(joint, w=True)[0]
                    alignDagOnCenter(shell, joint)
                    joints.append(joint)
        elif align == 'custom':
            for node in nodes:
                tmp = createTransform(nodes, a='custom', center=center, aim=aim, aimAxis=aim_axis, up=up, upAxis=up_axis)
                mc.select(tmp)
                if 'name' and 'n' not in kwargs:
                    name = ReM_core.setName(node, p='tpl', it=False)
                joint = mc.joint(n=name)
                joint = mc.parent(joint, w=True)[0]
                mc.delete(tmp)
                joints.append(joint)
        for j in joints:
            mc.setAttr(j + '.visibility', k=False, cb=True)
            mc.setAttr(j + '.rotateOrder', k=False, cb=True)
            mc.setAttr(j + '.jointOrientX', k=True)
            mc.setAttr(j + '.jointOrientY', k=True)
            mc.setAttr(j + '.jointOrientZ', k=True)
        mc.select(joints)
    else:
        joints = mc.JointTool()
    return joints


@ReM_core.undoable
def createHook(*nodes):
    """ create hook for the selection """
    # init
    nodes = ReM_core.convertToList(nodes)
    # create hook
    if nodes:
        hooks = []
        for node in nodes:
            # create nodes
            dm = ReM_core.setName(node, p='dm')
            mltm = ReM_core.setName(node, p='mltm')
            hook = ReM_core.setName(node, p='hook')
            dm = mc.createNode('decomposeMatrix', n=dm)
            mltm = mc.createNode('multMatrix', n=mltm)
            hook = mc.createNode('transform', n=hook)
            # connect nodes
            mc.connectAttr(node + '.worldMatrix[0]', mltm + '.matrixIn[0]', f=True)
            mc.connectAttr(hook + '.parentInverseMatrix[0]', mltm + '.matrixIn[1]', f=True)
            mc.connectAttr(mltm + '.matrixSum', dm + '.inputMatrix', f=True)
            mc.connectAttr(dm + '.outputTranslate', hook + '.translate', f=True)
            mc.connectAttr(dm + '.outputRotate', hook + '.rotate', f=True)
            mc.connectAttr(dm + '.outputScale', hook + '.scale', f=True)
            mc.connectAttr(dm + '.outputShear', hook + '.shear', f=True)
            hooks.append(hook)
        mc.select(hooks)
        return hooks
    else:
        mc.warning('No Objects Selected')


# --------------------------------------------------------------------
# DISPLAY
# --------------------------------------------------------------------


@ReM_core.undoable
def jointsDisplay(joints):
    state = mc.getAttr(joints[0] + '.drawStyle')
    for j in joints:
        if state == 0:
            mc.setAttr(j + '.drawStyle', 2)
        else:
            mc.setAttr(j + '.drawStyle', 0)


@ReM_core.undoable
def handleDisplay(handles):
    state = mc.getAttr(handles[0] + '.displayHandle')
    for h in handles:
        if state == 0:
            mc.setAttr(h + '.displayHandle', 1)
        else:
            mc.setAttr(h + '.displayHandle', 0)


@ReM_core.undoable
def localAxisDisplay(*nodes):
    # init
    nodes = ReM_core.convertToList(nodes)
    state = mc.getAttr(nodes[0] + '.displayLocalAxis')
    # loop
    for n in nodes:
        if mc.attributeQuery('displayLocalAxis', n=n, ex=True):
            if state == 0:
                mc.setAttr(n + '.displayLocalAxis', 1)
            else:
                mc.setAttr(n + '.displayLocalAxis', 0)


@ReM_core.undoable
def setNodeColor(*nodes, **kwargs):
    nodes = ReM_core.convertToList(nodes)
    colorIndex = ReM_core.getKwargs(kwargs, 'colorIndex', 'ci', 1)
    default = ReM_core.getKwargs(kwargs, 'default', 'd', 1)
    for node in nodes:
        mc.setAttr(node + '.overrideEnabled', default)
        mc.setAttr(node + '.overrideColor', colorIndex)


# --------------------------------------------------------------------
# DISPLAY
# --------------------------------------------------------------------


def toto():
    print 'toto'