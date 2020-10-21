__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"


from series.llc.maya.setup.rig_S3 import ReM_core
from series.llc.maya.setup.rig_S3 import ReM_lib
import shapes
import sys
import maya.cmds as mc
import maya.OpenMaya as OpenMaya
from math import sqrt


def get_lastCurveDeformer(crv):
    """ get last deformer """
    last_shape = shapes.get_lastShape(crv)
    last_deformer = mc.listConnections('{}.create'.format(last_shape)) or []
    if last_deformer:
        last_deformer = last_deformer[0]
        deformed_curves = mc.deformer(last_deformer, q=True, geometry=True) or []
        deformed_indexes = mc.deformer(last_deformer, q=True, geometryIndices=True) or []
        curve_index = deformed_indexes[deformed_curves.index(last_shape)]
    return [last_deformer, curve_index]


def doMoveCurveSeam(curve, index):
    # move first cv at cv selected
    #
    spans = mc.getAttr('{}.spans'.format(curve))
    cvs = [0] * spans * 3
    cv = [3]
    u = 0
    for u in xrange(spans):
        cv = mc.xform('{}.cv[{}]'.format(curve, u), q=True, ws=True, t=True)
        newU = u - index
        if newU < 0: newU = newU + spans
        i = 0
        for i in xrange(3):
            cvs[3 * newU + i] = cv[i]
    u = 0
    for u in xrange(spans):
        i = 0
        for i in xrange(3): cv[i] = cvs[3 * u + i]
        mc.xform('{}.cv[{}]'.format(curve, u), ws=True, t=[cv[0], cv[1], cv[2]])
    return


def getNearestPointOnCurve(curve, node):
    # get nearest point on curve
    #
    shapes = mc.listRelatives(curve, ni=True, s=True)
    shape = shapes[len(shapes) - 1]
    if not mc.objExists('npoc_tmp'):
        npoc = mc.createNode('nearestPointOnCurve', n='npoc_tmp')
    if not mc.objExists('dm_tmp'):
        dm = mc.createNode('decomposeMatrix', n='dm_tmp')
    else:
        dm = 'dm_tmp'
    if not mc.isConnected('{}.worldSpace[0]'.format(shape), '{}.inputCurve'.format(npoc)):
        mc.connectAttr('{}.worldSpace[0]'.format(shape), '{}.inputCurve'.format(npoc), f=True)
    if not mc.isConnected('{}.worldmatrix'.format(node), '{}.inputMatrix'.format(dm)):
        mc.connectAttr('{}.worldmatrix'.format(node), '{}.inputMatrix'.format(dm), f=True)
    if not mc.isConnected('{}.outputTranslate'.format(dm), '{}.inPosition'.format(npoc)):
        mc.connectAttr('{}.outputTranslate'.format(dm), '{}.inPosition'.format(npoc), f=True)
    curvePoint = int(round(mc.getAttr('{}.result.parameter'.format(npoc))) - .5) + (x > 0)
    mc.delete(npoc)
    mc.delete(dm)
    return curvePoint


def getNearestCvOnCurve(curve, node):
    """ get nearest cv on curve """
    pos = OpenMaya.MPoint(*mc.xform(node, q=True, ws=True, t=True))
    crvPos = mc.xform(curve + ".cv[*]", q=True, ws=True, t=True)
    pairs = zip(crvPos[::3], crvPos[1::3], crvPos[2::3])
    distances = {}
    for x, cvPos in enumerate(pairs):
        pnt = OpenMaya.MPoint(*cvPos)
        distances[pnt.distanceTo(pos)] = x
    return distances[min(distances)]


def getCurveCVSoftSelection():
    # get value of cv soft selected
    #
    selection = OpenMaya.MSelectionList()
    softSelection = OpenMaya.MRichSelection()
    OpenMaya.MGlobal.getRichSelection(softSelection)
    softSelection.getSelection(selection)
    dagPath = OpenMaya.MDagPath()
    component = OpenMaya.MObject()
    # Filter Defeats the purpose of the else statement
    iteration = OpenMaya.MItSelectionList(selection, OpenMaya.MFn.kCurveCVComponent)
    cvs = {}
    while not iteration.isDone():
        iteration.getDagPath(dagPath, component)
        dagPath.pop()  # Grab the parent of the shape node
        node = dagPath.partialPathName()
        fnComp = OpenMaya.MFnSingleIndexedComponent(component)
        getWeight = lambda i: fnComp.weight(i).influence() if fnComp.hasWeights() else 1.0
        for i in range(fnComp.elementCount()):
            cvs[str('{}.cv[{}]'.format(node, fnComp.element(i)))] = getWeight(i)
        iteration.next()
    return cvs


def get_parameter_u(curve, node):
    """ get parameter u form position """
    pos = mc.xform(node, q=True, ws=True, t=True)
    npoc = mc.createNode('nearestPointOnCurve', n='npoc_parameterU')
    mc.setAttr('{}.inPosition'.format(npoc), pos[0], pos[1], pos[2])
    shape = mc.listRelatives(curve, ni=True, s=True)[-1]
    mc.connectAttr('{}.worldSpace[0]'.format(shape), '{}.inputCurve'.format(npoc), f=True)
    param_u = mc.getAttr('{}.parameter'.format(npoc))
    mc.delete(npoc)
    return param_u


def reorderNodesByCurveParams(curve, nodes):
    cvParams = {}
    for node in nodes:
        parameterU = get_parameter_u(curve, node)
        cvParams[node] = parameterU
    cvParams = [(str(key), value) for key, value in sorted(cvParams.iteritems(), key=lambda (k, v): (v, k))]
    return cvParams


def autoWeightCurveOnClusters(crv, nodes):
    """ connect curve to cluster with auto weighting about soft selection weights """
    # init
    nodes_by_params = reorderNodesByCurveParams(crv, nodes)
    cvs = mc.ls(crv + '.cv[*]', fl=True)
    # check clusters
    clusters = []
    warning = False
    for node in nodes_by_params:
        if mc.listConnections(node[0], type='cluster'):
            clusters.append(mc.listConnections(node[0], type='cluster')[0])
        else:
            mc.warning('[ReM_liTools][autoWeightCurveOnClusters] --- No cluster on ' + node[0])
            warning = True
    if warning:
        sys.exit()
    print clusters
    # add curve to clusterSet
    for clst in clusters:
        cluster_set = mc.listConnections(clst, type='objectSet')[0]
        mc.sets(crv, add=cluster_set)
    # begin loop
    for i, clst in enumerate(clusters):
        print i, clst
        if i == len(clusters)-1:
            clst1 = clst
            clst2 = clusters[0]
            node1 = nodes_by_params[i][0]
            node2 = nodes_by_params[0][0]
        else:
            clst1 = clst
            clst2 = clusters[i+1]
            node1 = nodes_by_params[i][0]
            node2 = nodes_by_params[i+1][0]
        # get cvRange between node1 and node2
        cv1 = getNearestCvOnCurve(crv, node1)
        cv2 = getNearestCvOnCurve(crv, node2)
        if cv1 < cv2:
            cv_range = [crv + '.cv[{}]'.format(j) for j in xrange(cv1, cv2)]
        elif cv2 < cv1:
            cv_range1 = [crv + '.cv[{}]'.format(j) for j in xrange(cv1, len(cvs))]
            cv_range2 = [crv + '.cv[{}]'.format(j) for j in xrange(0, cv2)]
            cv_range = cv_range1 + cv_range2
        # set soft select and get weights
        pos1 = mc.xform(node1, q=1, ws=1, rp=1)
        pos2 = mc.xform(node2, q=1, ws=1, rp=1)
        distance = sqrt(pow((pos1[0] - pos2[0]), 2) + pow((pos1[1] - pos2[1]), 2) + pow((pos1[2] - pos2[2]), 2))
        mc.select(cv_range[0])
        mc.softSelect(sse=1, ssd=distance, ssf=1)
        softCvs = getCurveCVSoftSelection()
        # set cluster weights list
        weightsRange = [0] * len(cv_range)
        for j in xrange(0, len(cv_range)):
            if cv_range[j] in softCvs.keys():
                weightsRange[j] = softCvs[cv_range[j]]
            else:
                weightsRange[j] = 0
        # apply cluster weight on each cvs in range
        for k in xrange(0, len(cv_range)):
            val1 = weightsRange[k]
            val2 = 1 - val1
            for clst in clusters:
                if clst == clst1:
                    mc.percent(clst1, cv_range[k], v=val1)
                elif clst == clst2:
                    mc.percent(clst2, cv_range[k], v=val2)
                else:
                    mc.percent(clst, cv_range[k], v=0)


def deformCurveWithClusters(curve, *nodes):
    # init
    nodes = ReM_core.convertToList(nodes)
    nodesByParams = reorderNodesByCurveParams(curve, nodes)
    cvs = mc.ls(curve + '.cv[*]', fl=True)
    # check clusters
    clusters = []
    for node in nodesByParams:
        if not mc.nodeType(node[0]) == 'cluster':
            cluster = ReM_lib.createClusters(node[0])[0]
        else:
            cluster = node[0]
        clusters.append(cluster)
    # add curve to clusterSet
    for clst in clusters:
        cluster_set = mc.listConnections(clst, type='objectSet')[0]
        mc.sets(curve, add=cluster_set)
    # begin loop
    for i, clst in enumerate(clusters):
        if i == len(clusters) - 1:
            clst1 = clst
            clst2 = clusters[0]
            node1 = nodesByParams[i][0]
            node2 = nodesByParams[0][0]
        else:
            clst1 = clst
            clst2 = clusters[i + 1]
            node1 = nodesByParams[i][0]
            node2 = nodesByParams[i + 1][0]
        # get cvRange between node1 and node2
        cv1 = getNearestCvOnCurve(curve, node1)
        cv2 = getNearestCvOnCurve(curve, node2)
        print node1, cv1
        print node2, cv2
        if cv1 < cv2:
            cvRange = [curve + '.cv[{}]'.format(j) for j in xrange(cv1, cv2)]
        elif cv2 < cv1:
            cvRange1 = [curve + '.cv[{}]'.format(j) for j in xrange(cv1, len(cvs))]
            cvRange2 = [curve + '.cv[{}]'.format(j) for j in xrange(0, cv2)]
            cvRange = cvRange1 + cvRange2
        print cvRange
        # set soft select and get weights
        pos1 = mc.xform(node1, q=1, ws=1, rp=1)
        pos2 = mc.xform(node2, q=1, ws=1, rp=1)
        distance = sqrt(pow((pos1[0] - pos2[0]), 2) + pow((pos1[1] - pos2[1]), 2) + pow((pos1[2] - pos2[2]), 2))
        mc.select(cvRange[0])
        mc.softSelect(sse=1, ssd=distance, ssf=1)
        softCvs = getCurveCVSoftSelection()
        # set cluster weights list
        weightsRange = [0] * len(cvRange)
        for j in xrange(0, len(cvRange)):
            if cvRange[j] in softCvs.keys():
                weightsRange[j] = softCvs[cvRange[j]]
            else:
                weightsRange[j] = 0
        # apply cluster weight on each cvs in range
        for k in xrange(0, len(cvRange)):
            val1 = weightsRange[k]
            val2 = 1 - val1
            for clst in clusters:
                if clst == clst1:
                    mc.percent(clst1, cvRange[k], v=val1)
                elif clst == clst2:
                    mc.percent(clst2, cvRange[k], v=val2)
                else:
                    mc.percent(clst, cvRange[k], v=0)
