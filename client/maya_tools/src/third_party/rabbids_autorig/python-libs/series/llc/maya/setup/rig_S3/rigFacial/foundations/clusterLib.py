# -*- coding: utf-8 -*-
'''
Created on 24 juil. 2014

@author: ogeorges

Module to handle the sticky cluster creation
reroot a cluster

hierarchy

root
  |_hook
    |_offset
      |_control

|root.worldInverseMatrix[0] >> cluster1.bindPreMatrix  // classic connection du bindPreMtrix
|root.worldMatrix[0] >> cluster1.preMatrix             // matrix de depart du weight

// calcul de la matrix de weight wghtMat = ctrlWorldMat * rootWorldInvMat
|root|hook|offset|control.worldMatrix[0] >> multMatrix4.matrixIn[0]
|root.worldInverseMatrix[0] >> multMatrix4.matrixIn[1]
multMatrix4.matrixSum >> cluster1.weightedMatrix

// connection habituelle du cluster
|root|hook|offset|control.worldMatrix[0] >> cluster1.matrix

'''
import json
import os.path
from collections import OrderedDict

from uas.common.ui.qt_abstraction import QProgressBar

import maya.cmds as cmds
from maya.api.OpenMaya import MGlobal, MPoint
import attributeLib, dagLib, dgLib, meshLib, nameLib


__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2014 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


def doCreateCluster(typ='cluster'):
    '''
    Interactive version of createCluster
    '''
    results = []
    selection = cmds.ls(sl=True, tr=True)
    if selection:
        for transform in selection:
            if not isTweakedCluster(transform):
                result = createCluster(transform, typ, root=None)
                results.append(result)

    return results


def createCluster(handle, typ='cluster', root=None, baseName=''):
    '''
    '''
    result = []

    if not cmds.objExists(handle) or not cmds.objectType(handle, isAType='transform'):
        cmds.error('[createCluster] No handle supplied or the supplied object is not a transform')

    if isTweakedCluster(handle):
        cmds.warning('[createCluster] The supplied handle is already a tweaked cluster')

    if not nameLib.isValidObjectName(baseName):
        baseName = nameLib.NameParser(handle).getBaseName() + nameLib.NameParser(handle).getNameIndex()

    suffix = nameLib.NameParser(handle).getNameSuffix()
    if suffix:
        suffix = '_' + suffix
    else:
        suffix = ''

    clst = cmds.listConnections(handle, s=0, d=1, type=typ)
    if clst:
        raise RuntimeError('%s is already connected to a cluster deformer' % handle)

    currentSelection = cmds.ls(sl=True)
    cmds.select(cl=True)

    clst = cmds.deformer(typ=typ)[0]

    prefix = 'clst_'
    if typ == 'softMod':
        prefix = 'sftmd_'

    cmds.connectAttr(('%s.parentMatrix' % handle), ('%s.%sXforms.preMatrix' % (clst, typ)), force=True)
    cmds.connectAttr(('%s.matrix' % handle), ('%s.%sXforms.weightedMatrix' % (clst, typ)), force=True)

    cmds.connectAttr(('%s.parentInverseMatrix' % handle), ('%s.bindPreMatrix' % clst), force=True)
    cmds.connectAttr(('%s.worldMatrix' % handle), ('%s.matrix' % clst), force=True)

    clst = cmds.rename(clst, ('{0}{1}{2}'.format(prefix, baseName, suffix)))
    objectSet = cmds.listConnections(clst, d=True, type='objectSet')[0]
    objectSet = cmds.rename(objectSet, ('{0}{1}Set{2}'.format(prefix, baseName, suffix)))

    result.extend([clst, objectSet])

    if typ == 'softMod':
        worldPos = cmds.pointPosition(handle, world=True)
        cmds.setAttr(clst + '.falloffCenter', worldPos[0], worldPos[1], worldPos[2], type='double3')

    if root is not None:
        root = addClusterRoot(handle, root)
        result.append(root)

        if typ == 'softMod':
            parent = dagLib.getFirstParentOfType(handle)
            falloffCenterName = ('falloffCenter' + baseName[0].upper() + baseName[1:] + suffix)
            children = cmds.listRelatives(parent, c=True, pa=True, type='transform') or []
            falloffCenter = ''
            for child in children:
                if nameLib.shortName(child) == falloffCenterName:
                    falloffCenter = child
                    break

            if not cmds.objExists(falloffCenter):
                falloffCenter = cmds.createNode('transform', parent=handle, name=falloffCenterName)
                falloffCenter = cmds.parent(falloffCenter, parent)[0]
            else:
                cmds.makeIdentity(falloffCenter)

            decomposeMatrix = cmds.createNode('decomposeMatrix')
            cmds.connectAttr(falloffCenter + '.worldMatrix', decomposeMatrix + '.inputMatrix', force=True)
            cmds.connectAttr(decomposeMatrix + '.outputTranslate', clst + '.falloffCenter', force=True)

            if not cmds.attributeQuery('falloffRadius', n=handle, exists=True):
                cmds.addAttr(handle, keyable=True, ln='falloffRadius', at='double', min=.0, dv=5.0)
            cmds.connectAttr(handle + '.falloffRadius', clst + '.falloffRadius', force=True)

    cmds.select(currentSelection)

    return result


def doAddClusterRoot():
    '''
    Add a root to the sticky cluster rig
    '''
    selection = cmds.ls(sl=True, tr=True) or []
    if len(selection) == 2:
        root = selection[0]
        if isTweakedCluster(selection[1]):
            handle = selection[1]
            addClusterRoot(handle, root)
        else:
            cmds.error('[doAddClusterRoot] The selected node {0} is not a sticky cluster'.format(selection[1]))
    elif len(selection) == 1:
        if isTweakedCluster(selection[0]):
            handle = selection[0]
            addClusterRoot(handle)
        else:
            cmds.error('[doAddClusterRoot] The selected node {0} is not a sticky cluster'.format(selection[0]))
    else:
        cmds.warning('[doAddClusterRoot] Select a sticky cluster or a sticky softMod handle and eventually a root above it')


def addClusterRoot(handle, root=None):
    '''
    '''
    clusterRoot = None
    if cmds.objExists(handle):
        tweaked = isTweakedCluster(handle)
        if tweaked:
            currentRoot = getClusterRoot(handle)
            if not currentRoot:
                baseName = nameLib.NameParser(handle).getBaseName() + nameLib.NameParser(handle).getNameIndex()

                suffix = nameLib.NameParser(handle).getNameSuffix()
                if suffix:
                    suffix = '_' + suffix
                else:
                    suffix = ''

                prefix = 'root_'

                if root is None:
                    clusterRoot = cmds.createNode('transform', name=('{0}{1}{2}'.format(prefix, baseName, suffix)), p=handle)
                    parents = cmds.listRelatives(handle, p=True, pa=True)
                    if parents:
                        clusterRoot = cmds.parent(clusterRoot, parents[0])[0]
                    else:
                        clusterRoot = cmds.parent(clusterRoot, world=True)[0]

                    handle = cmds.parent(handle, clusterRoot)[0]
                else:
                    clusterRoot = root

                cluster = getClusterFromHandle(handle)[0]
                try:
                    multMatrix = cmds.createNode('multMatrix', n=('multMat_{0}{1}'.format(baseName, suffix)))
                    cmds.connectAttr(handle + '.worldMatrix', multMatrix + '.matrixIn[0]', force=True)
                    cmds.connectAttr(clusterRoot + '.worldInverseMatrix', multMatrix + '.matrixIn[1]', force=True)

                    inPre = cmds.connectionInfo(cluster + '.preMatrix', sfd=True)
                    cmds.disconnectAttr(inPre, cluster + '.preMatrix')
                    cmds.connectAttr(clusterRoot + '.worldMatrix', cluster + '.preMatrix', force=True)

                    inWght = cmds.connectionInfo(cluster + '.weightedMatrix', sfd=True)
                    cmds.disconnectAttr(inWght, cluster + '.weightedMatrix')
                    cmds.connectAttr(multMatrix + '.matrixSum', cluster + '.weightedMatrix', force=True)

                    oldBpm = cmds.connectionInfo(cluster + '.bindPreMatrix', sfd=True)
                    cmds.disconnectAttr(oldBpm, cluster + '.bindPreMatrix')
                    cmds.connectAttr(clusterRoot + '.worldInverseMatrix', cluster + '.bindPreMatrix', force=True)
                except:
                    raise
            else:
                cmds.warning('[addClusterRoot] There is already a root for the handle %s, use reRootCluster function' % handle)
        else:
            cmds.warning('[addClusterRoot] The supplied handle %s is not connected to a tweaked cluster' % handle)

    return clusterRoot


def doReRootCluster():
    '''
    ReRoot a sticky cluster rig
    '''
    selection = cmds.ls(sl=True, tr=True) or []
    if len(selection) == 2:
        root = selection[0]
        if isTweakedCluster(selection[1]):
            handle = selection[1]
            reRootCluster(handle, root)
        else:
            cmds.error('[doReRootCluster] The selected node {0} is not a sticky cluster'.format(selection[1]))
    else:
        cmds.warning('[doReRootCluster] Select a sticky cluster or a sticky softMod handle and a root above it')


def reRootCluster(handle, root):
    '''
    on pour postulat
    '''
    clusterRoot = None
    if cmds.objExists(handle):
        tweaked = isTweakedCluster(handle)
        if tweaked:
            currentRoot = getClusterRoot(handle)
            if currentRoot:
                if cmds.objExists(root) and cmds.objectType(root, isAType='transform'):
                    cluster = getClusterFromHandle(handle)[0]
                    multMatrix = cmds.connectionInfo(cluster + '.weightedMatrix', sfd=True).split('.')[0]
                    oldPre = cmds.connectionInfo(cluster + '.preMatrix', sfd=True)
                    oldRoot = cmds.connectionInfo(multMatrix + '.matrixIn[1]', sfd=True)
                    oldBpm = cmds.connectionInfo(cluster + '.bindPreMatrix', sfd=True)
                    try:
                        cmds.disconnectAttr(oldPre, cluster + '.preMatrix')
                        cmds.connectAttr(root + '.worldMatrix', cluster + '.preMatrix', force=True)

                        cmds.disconnectAttr(oldRoot, multMatrix + '.matrixIn[1]')
                        cmds.connectAttr(root + '.worldInverseMatrix', multMatrix + '.matrixIn[1]', force=True)

                        cmds.disconnectAttr(oldBpm, cluster + '.bindPreMatrix')
                        cmds.connectAttr(root + '.worldInverseMatrix', cluster + '.bindPreMatrix', force=True)
                        clusterRoot = root
                    except:
                        raise
                else:
                    cmds.error('[reRootCluster] The supplied root %s does not exists or is not a transform' % root)
            else:
                cmds.warning('[reRootCluster] The supplied handle %s is not rooted, a root is going to be added with "addClusterRoot"' % handle)
                clusterRoot = addClusterRoot(handle, root=root)
        else:
            cmds.warning('[reRootCluster] The supplied handle %s is not connected to a tweaked cluster' % handle)
    else:
        return clusterRoot


def isTweakedCluster(handle):
    '''
    '''
    tweaked = False
    if cmds.objExists(handle):
        clusters = getClusterFromHandle(handle)
        if clusters:
            cluster = clusters[0]
            inCx = cmds.listConnections(cluster + '.weightedMatrix', s=True, d=False)
            if inCx:
                tweaked = True
    return tweaked


def getClusterFromHandle(handle):
    '''
    '''
    clusters = None
    if cmds.objExists(handle):
        nodes = cmds.listConnections((handle + '.worldMatrix'), s=False, d=True)
        if nodes:
            clusters = cmds.ls(nodes, exactType=['cluster', 'softMod'])

    return clusters


def getClusterType(handle):
    '''
    '''
    clusterType = None
    if cmds.objExists(handle):
        clusters = getClusterFromHandle(handle)
        if clusters:
            clusterType = cmds.nodeType(clusters[0])

    return clusterType


def isClusterRooted(handle):
    '''
    '''
    rooted = False
    root = getClusterRoot(handle)
    if root:
        rooted = True

    return rooted


def getClusterRoot(handle):
    """
    Get the root of a tweaked cluster
    :param handle:
    :rtyp: the maya dagNode
    """
    root = None
    if cmds.objExists(handle):
        clusters = getClusterFromHandle(handle)
        if clusters:
            cluster = clusters[0]
            inCx = cmds.listConnections(cluster + '.weightedMatrix', s=True, d=False, type='multMatrix')
            if inCx:
                multMatrix = inCx[0]
                inTrs = cmds.listConnections(multMatrix + '.matrixIn[1]', s=True, d=False, type='transform')
                if inTrs:
                    root = inTrs[0].split('.')[0]

    return root


def getObjectSetFromHandle(handle):
    """
    Get the objectSet of the cluster deformer
    :param handle: The cluster's handle
    :rtyp: the maya objectSet
    """
    objectSet = None
    if cmds.objExists(handle):
        clusters = getClusterFromHandle(handle)
        if clusters:
            cluster = clusters[0]
            clusterSets = cmds.listConnections(cluster, s=False, d=True, type='objectSet')
            if clusterSets:
                objectSet = clusterSets[0]
    return objectSet


def addComponentToCluster(handle, components):
    """
    Add a components list to a cluster's objectSet
    :param handle: The cluster's handle
    :param components: the component list
    :rtyp: boolean
    """
    success = False
    if cmds.objExists(handle) and isinstance(components, (list, tuple)):
        if components:
            cpList = cmds.filterExpand(components, ex=True, sm=(31, 28, 36, 47, 46)) or []
            if cpList:
                clusterSet = getObjectSetFromHandle(handle)
                if clusterSet:
                    try:
                        cmds.sets(cpList, forceElement=clusterSet)
                        success = True
                    except:
                        pass
    return success


def addShapesToCluster(handle, shapes):
    """
    Add a deformable shape to a cluster objectSet
    :param handle: The cluster's handle
    :param shapes: the list of shapes to add
    :rtyp: boolean
    """
    success = True
    if cmds.objExists(handle) and isinstance(shapes, (list, tuple)):
        if shapes:
            clusters = getClusterFromHandle(handle)
            if clusters:
                cluster = clusters[0]
                for node in shapes:
                    shape = dagLib.getFirstShape(node)
                    if dagLib.isDeformable(shape):
                        try:
                            alreadyDeformed = cmds.deformer(cluster, query=True, geometry=True) or []
                            if shape not in alreadyDeformed:
                                cmds.deformer(cluster, edit=True, geometry=shape)
                            else:
                                MGlobal.displayWarning('[addShapesToCluster] Shape {0} is already deformed by cluster {1}'.format(shape, cluster))
                        except:
                            success *= False
                            pass

    return success


def removeComponentFromCluster(handle, components):
    """
    Remove the components from the objectSet
    :param handle: the cluster's handle
    :param components: the components list
    :rtyp: boolean
    """
    success = True
    if cmds.objExists(handle) and isinstance(components, (list, tuple)):
        if components:
            cpList = cmds.filterExpand(components, ex=True, sm=(31, 28, 36, 47, 46)) or []
            if cpList:
                clusterSet = getObjectSetFromHandle(handle)
                if clusterSet:
                    for cp in cpList:
                        if cmds.sets(cp, isMember=clusterSet):
                            try:
                                cmds.sets(cp, remove=clusterSet)
                            except:
                                success *= False
                                continue
    return success


def pruneCluster(handle):
    """
    Removes any points not being deformed by the deformer in its current configuration from the deformer set
    :param Maya unicode handle: the cluster handle
    """
    if cmds.objExists(handle):
        clusters = getClusterFromHandle(handle)
        if clusters:
            if cmds.nodeType(clusters[0]) == 'cluster':
                cmds.cluster(clusters[0], edit=True, prune=True)
            elif cmds.nodeType(clusters[0]) == 'softMod':
                cmds.softMod(clusters[0], edit=True, prune=True)


def mirrorClusterWeight(sourceCluster, destinationCluster, sourceMesh, destinationMesh, axe='+x', flip=False, tolerance=0.001, mirrorMap=None, progressBar=None):
    """
    Mirror/flip the painted weigth of cluster
    :param sourceCluster:
    :param destinationCluster:
    :param sourceMesh:
    :param destinationMesh:
    :param axe:
    :param flip:
    :param tolerance:
    :param mirrorMap:
    :param progressBar:
    """
    validAxes = {'-x': [-1, 1, 1], '+x': [-1, 1, 1], '-y': [1, -1, 1], '+y': [1, -1, 1], '-z': [1, 1, -1], '+z': [1, 1, -1]}
    if axe not in validAxes:
        MGlobal.displayError('[mirrorClusterWeight] The Supplied axe {0} is invalide, valid axes: {1}'.format(axe, validAxes.keys()))

    if not cmds.objExists(sourceCluster) or not (cmds.objectType(sourceCluster, isAType='cluster') or cmds.objectType(sourceCluster, isAType='softMod')):
        MGlobal.displayError('[mirrorClusterWeight] supplied source cluster {0} is nor a cluster neither a softMod deformer'.format(sourceCluster))

    if not cmds.objExists(destinationCluster) or not (cmds.objectType(destinationCluster, isAType='cluster') or cmds.objectType(destinationCluster, isAType='softMod')):
        MGlobal.displayError('[mirrorClusterWeight] The Supplied destination cluster {0} is nor a cluster neither a softMod deformer'.format(destinationCluster))

    if not cmds.objExists(sourceMesh):
        MGlobal.displayError('[mirrorClusterWeight] The supplied source mesh {0} does not exist'.format(sourceMesh))

    if not cmds.objExists(destinationMesh):
        MGlobal.displayError('[mirrorClusterWeight] The supplied destination mesh {0} does not exist'.format(destinationMesh))

    sourceMesh = dagLib.getFirstShape(sourceMesh)
    if not cmds.objectType(sourceMesh, isType='mesh'):
        MGlobal.displayError('[mirrorClusterWeight] The supplied source mesh {0} is not a polygon mesh'.format(sourceMesh))

    destinationMesh = dagLib.getFirstShape(destinationMesh)
    if not cmds.objectType(destinationMesh, isType='mesh'):
        MGlobal.displayError('[mirrorClusterWeight] The supplied destinationMesh {0} is not a polygon mesh'.format(destinationMesh))

    deformedBySource = cmds.deformer(sourceCluster, query=True, geometry=True) or []
    if sourceMesh not in deformedBySource:
        MGlobal.displayError('[mirrorClusterWeight] The supplied source mesh {0} is not deformed by deformer {1}'.format(sourceMesh, sourceCluster))

    deformedByDestination = cmds.deformer(destinationCluster, query=True, geometry=True) or []
    if destinationMesh not in deformedByDestination:
        MGlobal.displayWarning('[mirrorClusterWeight] The supplied destination mesh {0} is not deformed by deformer {1}'.format(destinationMesh, destinationCluster))

    ###########################################################################
    # sourceVtx = cmds.xform(sourceMesh + '.vtx[*]', q=True, os=True, t=True) or []
    # destinationVtx = cmds.xform(destinationMesh + '.vtx[*]', q=True, os=True, t=True) or []
    # sourceVtx = zip(sourceVtx[::3], sourceVtx[1::3], sourceVtx[2::3])
    # destinationVtx = zip(destinationVtx[::3], destinationVtx[1::3], destinationVtx[2::3])
    ###########################################################################

    if cmds.polyCompare(sourceMesh, destinationMesh, vertices=True) != 0:
        MGlobal.displayError('[mirrorClusterWeight] The supplied source mesh {0} and destination mesh {1} have a different indexation number of vertices'.format(sourceMesh, destinationMesh))

    sourceVtx = cmds.ls(sourceMesh + '.vtx[*]', fl=True) or []
    destinationVtx = cmds.ls(destinationMesh + '.vtx[*]', fl=True) or []

    if (not mirrorMap) or (isinstance(mirrorMap, dict) and len(mirrorMap) != len(sourceVtx)):
        mirrorMap = meshLib.buildMirrorMap(sourceMesh, axe=axe, tolerance=tolerance, progressBar=progressBar)

    reverseMirrorMap = {}
    for index in mirrorMap:
        mirrorIndex = mirrorMap[index]
        reverseMirrorMap[mirrorIndex] = index

    clusterSets = cmds.listConnections(sourceCluster, s=False, d=True, type='objectSet')
    sourceObjectSet = ''
    if clusterSets:
        sourceObjectSet = clusterSets[0]
    else:
        MGlobal.displayError('[mirrorClusterWeight] Unable to find the objectSet for deformer {0}'.format(sourceCluster))

    clusterSets = cmds.listConnections(destinationCluster, s=False, d=True, type='objectSet')
    destinationObjectSet = ''
    if clusterSets:
        destinationObjectSet = clusterSets[0]
    else:
        MGlobal.displayError('[mirrorClusterWeight] Unable to find the objectSet for deformer {0}'.format(destinationObjectSet))

    sourceMembers = cmds.sets(sourceObjectSet, query=True) or []
    if not sourceMembers:
        MGlobal.displayError('[mirrorClusterWeight] The objectSet {0} is empty'.format(sourceObjectSet))

    sourceMembers = cmds.ls(sourceMembers, fl=True) or []

    if isinstance(progressBar, QProgressBar):
        progressBar.setMinimum(0)
        progressBar.setMaximum(len(sourceMembers))
        progressBar.setVisible(True)
    count = 0
    for sourceMember in sourceMembers:
        sourceIndex = attributeLib.attributeIndexFromPlug(sourceMember, 'vtx')

        if sourceIndex in mirrorMap:
            mirrorIndex = mirrorMap[sourceIndex]
        else:
            if (sourceCluster != destinationCluster) and (sourceIndex in reverseMirrorMap):
                mirrorIndex = reverseMirrorMap[sourceIndex]
            else:
                if isinstance(progressBar, QProgressBar):
                    progressBar.reset()
                    progressBar.setVisible(False)
                continue

        sourceVtx = sourceMesh + '.vtx[{0}]'.format(sourceIndex)
        destinationVtx = destinationMesh + '.vtx[{0}]'.format(mirrorIndex)

        #######################################################################
        # cmds.select(sourceVtx)
        # cmds.refresh()
        # cmds.pause(seconds=1)
        # cmds.select(destinationVtx)
        # cmds.refresh()
        # cmds.pause(seconds=1)
        #######################################################################

        sourceValues = cmds.percent(sourceCluster, sourceVtx, query=True, value=True) or []
        sourceValue = .0
        if sourceValues:
            sourceValue = sourceValues[0]

        destinationValue = .0
        if flip:
            if not cmds.sets(destinationVtx, isMember=destinationObjectSet):  # Add the control point in the cluster's destination set for the flip operation, and sets its weight to .0
                cmds.sets(destinationVtx, edit=True, forceElement=destinationObjectSet)
                cmds.percent(destinationCluster, destinationVtx, value=.0)

            destinationValues = cmds.percent(destinationCluster, destinationVtx, query=True, value=True) or []
            if destinationValues:
                destinationValue = destinationValues[0]

        if not cmds.sets(destinationVtx, isMember=destinationObjectSet):
            cmds.sets(destinationVtx, edit=True, forceElement=destinationObjectSet)  # Add the control point in the cluster's destination set for the mirror operation

        cmds.percent(destinationCluster, destinationVtx, value=sourceValue)
        if flip:
            cmds.percent(sourceCluster, sourceVtx, value=destinationValue)

        count += 1
        if isinstance(progressBar, QProgressBar):
            progressBar.setValue(count)

    if isinstance(progressBar, QProgressBar):
        progressBar.reset()
        progressBar.setVisible(False)


def copyClusterWeight(sourceCluster, destinationCluster, sourceMesh, destinationMesh, progressBar=None):
    """
    Ccopy the painted weigth from source to destination cluster
    :param sourceCluster:
    :param destinationCluster:
    :param sourceMesh:
    :param destinationMesh:
    :param progressBar:
    """
    if not cmds.objExists(sourceCluster) or not (cmds.objectType(sourceCluster, isAType='cluster') or cmds.objectType(sourceCluster, isAType='softMod')):
        cmds.error('[copyClusterWeight] The supplied source cluster {0} is nor a cluster neither a softMod deformer'.format(sourceCluster))

    if not cmds.objExists(destinationCluster) or not (cmds.objectType(destinationCluster, isAType='cluster') or cmds.objectType(destinationCluster, isAType='softMod')):
        cmds.error('[copyClusterWeight] The supplied destination cluster {0} is nor a cluster neither a softMod deformer'.format(destinationCluster))

    if not cmds.objExists(sourceMesh):
        cmds.error('[copyClusterWeight] The supplied source mesh {0} does not exist'.format(sourceMesh))

    if not cmds.objExists(destinationMesh):
        cmds.error('[copyClusterWeight] The supplied destination mesh {0} does not exist'.format(destinationMesh))

    sourceMesh = dagLib.getFirstShape(sourceMesh)
    if not cmds.objectType(sourceMesh, isType='mesh'):
        cmds.error('[copyClusterWeight] The supplied source mesh {0} is not a polygon mesh'.format(sourceMesh))

    destinationMesh = dagLib.getFirstShape(destinationMesh)
    if not cmds.objectType(destinationMesh, isType='mesh'):
        cmds.error('[copyClusterWeight] The supplied destinationMesh {0} is not a polygon mesh'.format(destinationMesh))

    deformedBySource = cmds.deformer(sourceCluster, query=True, geometry=True) or []
    if sourceMesh not in deformedBySource:
        cmds.error('[copyClusterWeight] The supplied source mesh {0} is not deformed by deformer {1}'.format(sourceMesh, sourceCluster))

    deformedByDestination = cmds.deformer(destinationCluster, query=True, geometry=True) or []
    if destinationMesh not in deformedByDestination:
        cmds.warning('[copyClusterWeight] The supplied destination mesh {0} is not deformed by deformer {1}'.format(destinationMesh, destinationCluster))

    if cmds.polyCompare(sourceMesh, destinationMesh, vertices=True) != 0:
        cmds.error('[copyClusterWeight] The supplied source mesh {0} and destination mesh {1} have a different indexation number of vertices'.format(sourceMesh, destinationMesh))

    sourceVtx = cmds.ls(sourceMesh + '.vtx[*]', fl=True) or []
    destinationVtx = cmds.ls(destinationMesh + '.vtx[*]', fl=True) or []

    clusterSets = cmds.listConnections(sourceCluster, s=False, d=True, type='objectSet')
    sourceObjectSet = ''
    if clusterSets:
        sourceObjectSet = clusterSets[0]
    else:
        cmds.error('[copyClusterWeight] Unable to find the objectSet for deformer {0}'.format(sourceCluster))

    clusterSets = cmds.listConnections(destinationCluster, s=False, d=True, type='objectSet')
    destinationObjectSet = ''
    if clusterSets:
        destinationObjectSet = clusterSets[0]
    else:
        cmds.error('[copyClusterWeight] Unable to find the objectSet for deformer {0}'.format(destinationObjectSet))

    sourceMembers = cmds.sets(sourceObjectSet, query=True) or []
    if not sourceMembers:
        cmds.error('[copyClusterWeight] The objectSet {0} is empty'.format(sourceObjectSet))

    sourceMembers = cmds.ls(sourceMembers, fl=True) or []

    if isinstance(progressBar, QProgressBar):
        progressBar.setMinimum(0)
        progressBar.setMaximum(len(sourceMembers))
        progressBar.setVisible(True)
    count = 0
    for sourceMember in sourceMembers:
        index = attributeLib.attributeIndexFromPlug(sourceMember, 'vtx')

        sourceVtx = sourceMesh + '.vtx[{0}]'.format(index)
        destinationVtx = destinationMesh + '.vtx[{0}]'.format(index)
        sourceValue = cmds.percent(sourceCluster, sourceVtx, query=True, value=True)[0]

        if not cmds.sets(destinationVtx, isMember=destinationObjectSet):
            cmds.sets(destinationVtx, edit=True, forceElement=destinationObjectSet)

        cmds.percent(destinationCluster, destinationVtx, value=sourceValue)

        count += 1
        if isinstance(progressBar, QProgressBar):
            progressBar.setValue(count)

    if isinstance(progressBar, QProgressBar):
        progressBar.reset()
        progressBar.setVisible(False)


def saveClusterWeights(cluster, shape, filename, roundTo=3, production='LLC3', version='0.1b', progressBar=None):
    """
    Save the painted weigth of a cluster
    :param cluster: the cluster from where the weights are saved
    :param shape: The deformed shape
    :param filename: the weight file
    :param progressBar: QT progressBar
    :rtyp boolean
    """

    result = 'Yes'
    if os.path.exists(filename):
        result = cmds.confirmDialog(title='Save cluster weights', icon='critical', messageAlign='center', message=('The file {0} already exist,\noverwrite Yes/No'.format(filename)), button=('Yes', 'No'), defaultButton='No', cancelButton='No', dismissString='No')

    if result != 'Yes':
        return False

    if not cmds.objExists(cluster) or not (cmds.objectType(cluster, isAType='cluster') or cmds.objectType(cluster, isAType='softMod')):
        MGlobal.displayError('[saveClusterWeight] The supplied source cluster {0} is nor a cluster neither a softMod deformer'.format(cluster))

    if not cmds.objExists(shape):
        MGlobal.displayError('[saveClusterWeight] The supplied shape {0} does not exist'.format(shape))

    shape = dagLib.getFirstShape(shape)
    if not dagLib.isDeformable(shape):
        MGlobal.displayError('[saveClusterWeight] The supplied shape {0} is not a deformable shape'.format(shape))

    deformedBy = cmds.deformer(cluster, query=True, geometry=True) or []
    if shape not in deformedBy:
        MGlobal.displayError('[saveClusterWeight] The supplied mesh {0} is not deformed by deformer {1}'.format(shape, cluster))

    clusterSets = cmds.listConnections(cluster, s=False, d=True, type='objectSet')
    objectSet = ''
    if clusterSets:
        objectSet = clusterSets[0]
    else:
        MGlobal.displayError('[saveClusterWeight] Unable to find the objectSet for deformer {0}'.format(cluster))

    # ensure that no deformer influence the geometry
    #
    dgLib.setDeformersChainEnvelop(shape, .0, excludeList=None)

    members = cmds.sets(objectSet, query=True) or []
    if not members:
        MGlobal.displayError('[saveClusterWeight] The objectSet {0} is empty'.format(objectSet))

    members = cmds.ls(members, fl=True) or []
    controlPoints = cmds.ls(shape + '.controlPoints[*]', fl=True) or []

    if isinstance(progressBar, QProgressBar):
        progressBar.setMinimum(0)
        progressBar.setMaximum(len(members))
        progressBar.setVisible(True)
    count = 0
    clusterWeights = OrderedDict()

    clusterWeights['__class__'] = 'clusterWeights'
    clusterWeights['__production__'] = production
    clusterWeights['__version__'] = version
    clusterWeights['deformerType'] = cmds.nodeType(cluster)
    clusterWeights['shapeType'] = cmds.nodeType(shape)
    components = []
    for controlPoint in controlPoints:
        if not cmds.sets(controlPoint, isMember=objectSet) and not cmds.sets(
                dagLib.getFirstTransform(controlPoint), isMember=objectSet):  # Nor the shape neither the transform is in the set
            continue
        cp = attributeLib.attributeFromPlug(controlPoint)
        component = OrderedDict()
        component['cpId'] = cp
        component['localPos'] = cmds.pointPosition(controlPoint, local=True)
        component['worldPos'] = cmds.pointPosition(controlPoint, world=True)

        values = cmds.percent(cluster, controlPoint, query=True, value=True) or []
        if values:
            value = values[0]

        component['weight'] = round(value, roundTo)

        components.append(component)

        count += 1
        if isinstance(progressBar, QProgressBar):
            progressBar.setValue(count)

    clusterWeights['components'] = components

    if isinstance(progressBar, QProgressBar):
        progressBar.reset()
        progressBar.setVisible(False)

    with open(filename, 'w') as jsonFile:
        json.dump(clusterWeights, jsonFile, indent=4)

    # restore the deformers env
    #
    dgLib.setDeformersChainEnvelop(shape, 1.0, excludeList=None)

    return True


def loadClusterWeights(cluster, shape, filename, cleanMemberShip=True, method='Point order', tolerance=.001, verbose=False, progressBar=None):
    """
    Load the painted weigth of a cluster
    :param cluster: the cluster where the weights are loaded
    :param mesh: The deformed mesh
    :param filename: the weight file
    :param cleanMemberShip: boolean, il the membership of the cluster is clear before applying the new weights
    :param progressBar: QT progressBar
    :rtyp boolean
    """
    if not cmds.objExists(cluster) or not (cmds.objectType(cluster, isAType='cluster') or cmds.objectType(cluster, isAType='softMod')):
        MGlobal.displayError('[loadClusterWeights] The supplied source cluster {0} is nor a cluster neither a softMod deformer'.format(cluster))

    if not cmds.objExists(shape):
        MGlobal.displayError('[loadClusterWeights] The supplied shape {0} does not exist'.format(shape))

    shape = dagLib.getFirstShape(shape)
    if not dagLib.isDeformable(shape):
        MGlobal.displayError('[loadClusterWeights] The supplied shape {0} is not a deformable shape'.format(shape))

    shapeType = cmds.nodeType(shape)

    if not os.path.exists(filename):
        MGlobal.displayError('[loadClusterWeights] The filename {0} does not exist'.format(filename))

    with open(filename, 'r') as jsonFile:
        clusterWeights = json.load(jsonFile)
        if '__class__' not in clusterWeights or clusterWeights['__class__'] != 'clusterWeights':
            MGlobal.displayError('[loadClusterWeights] Unable to determine the file type')

        if 'shapeType' not in clusterWeights:
            MGlobal.displayError('[loadClusterWeights] Unable to determine the shape type registered in the weight file')
        else:
            if shapeType != clusterWeights['shapeType']:
                MGlobal.displayError('[loadClusterWeights] The shape type registered in the weight file and the supplied shape {0} are not compatible'.format(shape))

        if 'components' not in clusterWeights:
            MGlobal.displayError('[loadClusterWeights] Unable to load components')

        components = clusterWeights['components']

        clusterSets = cmds.listConnections(cluster, s=False, d=True, type='objectSet')
        objectSet = None
        if clusterSets:
            objectSet = clusterSets[0]
        else:
            MGlobal.displayError('[loadClusterWeights] Unable to find the object set')

        # ensure that no deformer influence the geometry
        #
        dgLib.setDeformersChainEnvelop(shape, .0, excludeList=None)

        controlPoints = []
        positions = []
        if method == 'World position' or method == 'Local position':
            controlPoints = cmds.ls(shape + '.controlPoints[*]', fl=True) or []
            for controlPoint in controlPoints:
                if method == 'World position':
                    positions.append(MPoint(cmds.pointPosition(controlPoint, world=True)))
                elif method == 'Local position':
                    positions.append(MPoint(cmds.pointPosition(controlPoint, local=True)))

                if cleanMemberShip:
                    if cmds.sets(controlPoint, isMember=objectSet):
                        cmds.sets(controlPoint, remove=objectSet)

        if cleanMemberShip and not controlPoints:
            controlPoints = cmds.ls(shape + '.controlPoints[*]', fl=True) or []
            for controlPoint in controlPoints:
                if cmds.sets(controlPoint, isMember=objectSet):
                    cmds.sets(controlPoint, remove=objectSet)

        if isinstance(progressBar, QProgressBar):
            progressBar.setMinimum(0)
            progressBar.setMaximum(len(components))
            progressBar.setVisible(True)
        count = 0
        for component in components:
            cp = component['cpId']
            member = shape + '.' + cp
            weight = component['weight']
            if method == 'Point order':
                if not cmds.sets(member, isMember=objectSet):
                    cmds.sets(member, edit=True, forceElement=objectSet)

                cmds.percent(cluster, member, value=weight)
            elif method == 'World position' or method == 'Local position':
                if method == 'World position':
                    pos = MPoint(component['worldPos'])
                elif method == 'Local position':
                    pos = MPoint(component['localPos'])

                idxClosest = -1
                closestDist = -1.0

                for idx, position in enumerate(positions):
                    length = (position - pos).length()

                    # Now if we are closer, or if first round, store...
                    if length < closestDist or idxClosest == -1:
                        idxClosest = idx
                        closestDist = length

                #  Now we have a closest point..but make sure it is within threshold
                if closestDist > tolerance and tolerance >= 0.0:  # The closest match was not close enough....neg tol means ignore tolerance
                    MGlobal.displayWarning('[loadClusterWeights] component {0} distance {1} is out of tolerance {2} for closest point INDEX {3}'.format(member, closestDist, tolerance, idxClosest))
                    continue

                if verbose:
                    MGlobal.displayWarning('[loadClusterWeights] ControlPoint {0} matches {1} (Internal Index {2})'.format(member, controlPoints[idxClosest], idxClosest))
                if not cmds.sets(controlPoints[idxClosest], isMember=objectSet):
                    cmds.sets(controlPoints[idxClosest], edit=True, forceElement=objectSet)

                cmds.percent(cluster, controlPoints[idxClosest], value=weight)

            count += 1
            if isinstance(progressBar, QProgressBar):
                progressBar.setValue(count)

        if isinstance(progressBar, QProgressBar):
            progressBar.reset()
            progressBar.setVisible(False)
        # restore the deformers env
        #
        dgLib.setDeformersChainEnvelop(shape, 1.0, excludeList=None)

        return True


def fixGeomMatrix(deformer, verbose=False):
    """
    refresh the shape connections to the geomMatrix plug
    :param cluster: Maya cluster
    :param boolean Verbose: display debug info
    :rtyp: boolean
    """
    success = True
    if cmds.objExists(deformer) and dgLib.isDeformer(deformer):
        geometryIndices = cmds.deformer(deformer, query=True, geometryIndices=True) or []
        if geometryIndices:
            geometries = cmds.deformer(deformer, query=True, geometry=True) or []
            for i, geometry in enumerate(geometries):
                plugSource = '{0}.worldMatrix'.format(geometry)
                plugDest = '{0}.geomMatrix[{1}]'.format(deformer, geometryIndices[i])
                if not cmds.isConnected(plugSource, plugDest):
                    try:
                        cmds.connectAttr(plugSource, plugDest, force=True)
                        if verbose:
                            print 'Connecting ', plugSource, 'to', plugDest
                    except:
                        success *= False
                        continue


def cleanUpDeformer(deformer, verbose=False):
    """
    cleanUp a deformer with multi input and unconnected shapes
    :param cluster: Maya cluster
    :param boolean Verbose: display debug info
    :rtyp: boolean
    """
    success = True
    if cmds.objExists(deformer) and dgLib.isDeformer(deformer):
        currentSelection = cmds.ls(sl=True)
        cmds.select(cl=True)
        geometryIndices = cmds.deformer(deformer, query=True, geometryIndices=True) or []
        inputIndices = cmds.getAttr(deformer + '.input', multiIndices=True) or []
        outputIndices = cmds.getAttr(deformer + '.outputGeometry', multiIndices=True) or []

        remainingIndices = list(set(inputIndices) - set(geometryIndices))

        if remainingIndices:
            for index in remainingIndices:
                indices = cmds.getAttr(('{0}.input'.format(deformer)), multiIndices=True) or []
                if index in indices:
                    if verbose:
                        print('{0}: Removing index {1} from multi attribute input'.format(deformer, index))
                    try:
                        cmds.removeMultiInstance(('{0}.input[{1}]'.format(deformer, index)), b=True)
                    except:
                        success *= False

                indices = cmds.getAttr(('{0}.weightList'.format(deformer)), multiIndices=True) or []
                if index in indices:
                    if verbose:
                        print('{0}: Removing index {1} from multi attribute weightList'.format(deformer, index))
                    try:
                        cmds.removeMultiInstance(('{0}.weightList[{1}]'.format(deformer, index)), b=True)
                    except:
                        success *= False

                indices = cmds.getAttr(('{0}.geomMatrix'.format(deformer)), multiIndices=True) or []
                if index in indices:
                    if verbose:
                        print('{0}: Removing index {1} from multi attribute geomMatrix'.format(deformer, index))
                    try:
                        cmds.removeMultiInstance(('{0}.geomMatrix[{1}]'.format(deformer, index)), b=True)
                    except:
                        success *= False

                indices = cmds.getAttr(('{0}.outputGeometry'.format(deformer)), multiIndices=True) or []
                if index in indices:
                    outputGeometryPlug = '{0}.outputGeometry[{1}]'.format(deformer, index)
                    deformedShapes = cmds.ls(
                        dgLib.getPrunedTypedConnected('shape', outputGeometryPlug, False, False, True, '', -1, False), ni=True) or []
                    if deformedShapes:
                        deformedShape = deformedShapes[0]
                        # Tip to remove a deformer from the channelBox history if this one doesnt deform the shape anymore
                        # Use reorderDeformer, if the deformer does not deform the shape, it will be automatically clean-up from the history by Maya
                        #
                        history = cmds.listHistory(deformedShape)
                        allDeformers = filter(dgLib.isDeformer, history)
                        beforeDeformer = allDeformers[(allDeformers.index(deformer)) - 1]
                        if verbose:
                            print('{0}: Removing outputGeometry {1} at index {2}'.format(deformer, deformedShape, index))
                        try:
                            cmds.reorderDeformers(deformer, beforeDeformer, deformedShape)
                        except:
                            pass

                        cmds.removeMultiInstance(('{0}.outputGeometry[{1}]'.format(deformer, index)), b=True)
                    else:
                        cmds.removeMultiInstance(('{0}.outputGeometry[{1}]'.format(deformer, index)), b=True)

        if currentSelection:
            cmds.select(currentSelection)
    else:
        success = False

    return success



























