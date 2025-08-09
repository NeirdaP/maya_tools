# -*- coding: utf-8 -*-
'''
Created on 9 sept. 2016

@author: ogeorges
'''

from PySide2.QtWidgets import QProgressBar

from maya.api.OpenMaya import MVector, MPoint, MMatrix, MBoundingBox
from maya.OpenMaya import MSpace

import maya.cmds as cmds
from series.llc.maya.setup.rig_S3.rigFacial import genericTools
from series.llc.maya.setup.rig_S3.rigFacial.foundations import dagLib, skinClusterLib, nameLib, dgLib, typeLib, \
    attributeLib, skeletonLib, riggingLib, animLib, mathLib, meshLib
from series.llc.maya.setup.rig_S3.rigFacial.foundations.decorators import time_usage
import duplicateSkinningSkeleton


__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2014 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


@time_usage
def createProxies(skinCluster,
                  proxiesGroup=None,
                  useWeightThreshold=False, weightThreshold=0.01, internal=False, minFaceCount=10, adjustOnBoundingBox=False,
                  keepHistory=True, advancedMode=True, onJointOrient=True, autoMirror=True, reducePoly=True, reductionAmount=0, verbose=False, progressBar=None):
    """
    Create the proxies for the skinCluster
    :param skinCluster: The skinCluster to extract the weight from
    :param proxiesGroup: The group where the proxies will be stored
    :param useWeightThreshold: If we limit the weight search to the weight above weightThreshold
    :param weightThreshold: The weightThreshold
    :param internal: If only the face contains entirely by the weighted vertices are used
    :param minFaceCount: The minimun face count for a proxy
    :param adjustOnBoundingBox: adjust the position of the cut plane on the proxy boundingBox
    :param keepHistory: If we allow the artist to tweak the history after the creation of the proxy
    :param advancedMode: Create a more advanced proxy with finer borders tweakable by the user if history is On
    :param onJointOrient: Redirect the aimConstraints on the jointOrient
    :param autoMirror: If advancedMode is True and keepHistory is True, then with autoMirror True, the mirror proxies are automatically adjusted from left to right
    :param reducePoly: Allow to reduce in real time the complexity of the proxies
    :param reductionAmount: The amount of reduction in percentage
    """
    createdProxies = []
    if not cmds.objectType(skinCluster, isType='skinCluster'):
        cmds.error('[createProxy] The suppLied node {0} is not a skinCLuster'.format(skinCluster))

    deformedGeometries = cmds.skinCluster(skinCluster, query=True, geometry=True) or []
    if not deformedGeometries:
        cmds.error('[createProxies] No deformed geometries found for the suppLied skinCLuster {0}'.format(skinCluster))

    deformedGeometries = [deformedGeometry for deformedGeometry in deformedGeometries if dagLib.isAMesh(deformedGeometry)]

    deformedShape = None
    if deformedGeometries:
        deformedShape = deformedGeometries[0]
    else:
        cmds.error('[createProxies] No deformed geometry of type "mesh" found for skinCluster {0}'.format(skinCluster))

    influences = cmds.skinCluster(skinCluster, query=True, inf=True) or []
    if not influences:
        cmds.error('[createProxies] No influences found for the suppLied skinCLuster {0}'.format(skinCluster))

    deformedTransform = dagLib.getFirstTransform(deformedShape)
    if not proxiesGroup:
        proxiesGroupName = nameLib.buildNewName(nameLib.nameWithoutNamespace(nameLib.nameWithoutPath(deformedTransform)), nameVariant='Proxies', newPrefix='grp')
        if not cmds.objExists(proxiesGroupName):
            proxiesGroup = cmds.createNode('transform', name=proxiesGroupName)
            typeLib.ObjectType(proxiesGroup).setRigNodeType('proxiesGroup', lockIt=True)
            cmds.addAttr(proxiesGroup, ln='edited', sn='edtd', at='message')
        elif typeLib.ObjectType(proxiesGroupName).isOfType('proxiesGroup'):
            proxiesGroup = proxiesGroupName
        else:
            cmds.error('[createProxies] Node {0} exists, but is not a proxies group'.format(proxiesGroupName))
    elif not cmds.objExists(proxiesGroup) or not typeLib.ObjectType(proxiesGroup).isOfType('proxiesGroup'):
        cmds.error('[createProxies] Invalid proxies group supplied {0}'.format(proxiesGroup))

    newDeformedTransform = cmds.duplicate(deformedTransform, renameChildren=True, returnRootsOnly=True)[0]
    attributeLib.unlockAttributes(newDeformedTransform, ['tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz'])
    if dagLib.getFirstParentOfType(newDeformedTransform, typ='dagNode', traverse=True):
        newDeformedTransform = cmds.parent(newDeformedTransform, proxiesGroup)[0]
        cmds.hide(newDeformedTransform)
    dagLib.cleanShapeOrig(newDeformedTransform, fix=True)
    newDeformedShape = dagLib.getFirstShape(newDeformedTransform)
    newDeformedShape = cmds.rename(newDeformedShape, newDeformedShape.replace('Deformed', ''))

    # duplicate the skinning hierarchy
    #
    root = None
    for i, influence in enumerate(influences):
        curRoot = dagLib.getHierarchyRoot(influence, nodeType='transform', traverse=True)
        curDepth = dagLib.getHierarchyNodeDepth(curRoot, typ='transform', traverse=True)
        if i == 0:
            depth = curDepth
            root = curRoot
        elif curDepth < depth:
            root = curRoot

    createdBar = False
    if not progressBar:
        progressBar = QProgressBar()
        progressBar.setWindowTitle('Creating proxies...')
        createdBar = True

    skHierarchy = duplicateSkinningSkeleton.duplicateSkinningSkeleton(root, progressBar=progressBar, verbose=False)
    newSkinCluster = cmds.skinCluster(skHierarchy, newDeformedShape, tsb=True)[0]
    dgLib.muteIsHistoricallyInteresting(newSkinCluster)
    skinClusterLib.fastCopySkinOneToMany(deformedTransform, newDeformedTransform, srfAssociation='closestPoint', infAssociation='label')
    weightedInfluences = cmds.skinCluster(newSkinCluster, query=True, weightedInfluence=True) or []

    matched = nameLib.nodesMatcher(weightedInfluences, influences, method='Nomenclature', criterias=['Short name'], verbose=False, progressBar=progressBar)

    progressBar.setMinimum(0)
    progressBar.setMaximum(len(weightedInfluences))
    progressBar.setVisible(True)

    for i, joint in enumerate(weightedInfluences):
        if isinstance(progressBar, QProgressBar):
            progressBar.setValue(i)
            progressBar.setFormat('Creating proxy for joint {0} %p%'.format(joint))
        try:
            proxy = createProxy(joint, newSkinCluster, proxiesGroup, useWeightThreshold, weightThreshold, internal, minFaceCount, adjustOnBoundingBox, advancedMode, onJointOrient, reducePoly, reductionAmount, keepHistory, verbose)
            if proxy:
                # search the original influence
                if joint in matched:
                    if cmds.attributeQuery('influence', node=proxy, exists=True):
                        cmds.connectAttr('{0}.message'.format(matched[joint]), '{0}.influence'.format(proxy), force=True)
                if cmds.attributeQuery('skinCluster', node=proxy, exists=True):
                    cmds.connectAttr('{0}.message'.format(skinCluster), '{0}.skinCluster'.format(proxy), force=True)

                createdProxies.append(proxy)
        except:
            raise

    # now search for the mirrors
    #
    if advancedMode and autoMirror and keepHistory:
        linkMirrorProxies(proxiesGroup, onJointOrient, verbose, progressBar)

    if isinstance(progressBar, QProgressBar):
        progressBar.reset()
        progressBar.setVisible(False)
        if createdBar:
            progressBar.deleteLater()

    return createdProxies


def createProxy(joint, skinCluster, proxiesGroup=None,
                useWeightThreshold=False, weightThreshold=0.01, internal=False, minFaceCount=10, adjustOnBoundingBox=False,
                advancedMode=True, onJointOrient=True, reducePoly=True, reductionAmount=0,
                keepHistory=True, verbose=False):
    """
    Create a poLygonaL proxy matching the weighting of the joint on the skinCLuster
    :param joint: An influence joint of the skinCluster
    :param skinCluster: The skinCluster to extract the weight from
    :param proxiesGroup: The group where the proxies will be stored
    :param useWeightThreshold: If we limit the weight search to the weight above weightThreshold
    :param weightThreshold: The weightThreshold
    :param internal: If only the face contains entirely by the weighted vertices are used
    :param minFaceCount: The minimun face count for a proxy
    :param adjustOnBoundingBox: adjust the position of the cut plane on the proxy boundingBox
    :param advancedMode: Create a more advanced proxy with finer borders tweakable by the user if history is On
    :param onJointOrient: Redirect the aimConstraints on the jointOrient
    :param reducePoly: Allow to reduce in real time the complexity of the proxies
    :param reductionAmount: The amount of reduction in percentage
    :param keepHistory: If we allow the artist to tweak the history after the creation of the proxy
    """
    proxyTransform = None

    # ===========================================================================
    # if joint != 'sk_clav_L' and joint != 'sk_clav_R' and joint != 'sk_spine0' and joint != 'sk_spine4' and joint != 'sk_elbowArc3_L' and joint != 'sk_elbowArc3_R':
    #     return proxyTransform
    # ===========================================================================


    #===========================================================================
    # if not joint.startswith('sk_shoulder') or not joint.endswith('_L'):
    #     return proxyTransform
    #===========================================================================

    #===========================================================================
    # if joint != 'sk_shoulderArcRoll3_L':
    #     return proxyTransform
    #===========================================================================


    deformedGeometries = cmds.skinCluster(skinCluster, query=True, geometry=True) or []
    if not deformedGeometries:
        cmds.error('[createProxy] No deformed geometries found for the suppLied skinCLuster {0}'.format(skinCluster))

    deformedGeometries = [deformedGeometry for deformedGeometry in deformedGeometries if dagLib.isAMesh(deformedGeometry)]

    deformedShape = None
    if deformedGeometries:
        deformedShape = deformedGeometries[0]
    else:
        cmds.error('[createProxy] No deformed geometry of type "mesh" found for skinCluster {0}'.format(skinCluster))

    influences = cmds.skinCluster(skinCluster, query=True, inf=True) or []
    if not influences:
        cmds.error('[createProxy] No influences found for the suppLied skinCLuster {0}'.format(skinCluster))

    if not cmds.objectType(joint, isType='joint') or joint not in influences:
        cmds.error('[createProxy] The supplied joint {0} does not exist or is not an influence of the suppLied skinCLuster {1}'.format(joint, skinCluster))

    facesToRemove = []
    influencedVertices = skinClusterLib.getInfluencedPoints(joint, skinCluster, useWeightThreshold, weightThreshold)
    influencedFaces = []
    if influencedVertices:
        influencedFaces = cmds.ls(cmds.polyListComponentConversion(influencedVertices, tf=True, internal=internal), fl=True)
        if influencedFaces:
            allFaces = cmds.ls('{0}.f[*]'.format(deformedShape), fl=True)
            facesToRemove = [face.split('.')[-1] for face in list(set(allFaces) - set(influencedFaces))]
            if len(influencedFaces) < minFaceCount:
                return proxyTransform

    # if not facesToRemove:
        # return proxyTransform

    try:
        proxyName = nameLib.NameParser(joint).setNamePrefix('msh')
        polyDelFacetName = nameLib.buildNewName(joint, nameVariant='PolyDelFacet', newPrefix='')
        polyDelFacet = cmds.createNode('polyDelFacet', n=polyDelFacetName)
        dgLib.muteIsHistoricallyInteresting(polyDelFacet)

        cmds.setAttr('{0}.inputComponents'.format(polyDelFacet), len(facesToRemove), *facesToRemove, type='componentList')

        cmds.connectAttr('{0}.worldMesh'.format(deformedShape), '{0}.inputPolymesh'.format(polyDelFacet), force=True)
        if proxiesGroup and cmds.objectType(proxiesGroup, isAType='transform'):
            proxyTransform = cmds.createNode('transform', name=proxyName, parent=proxiesGroup)
        else:
            proxyTransform = cmds.createNode('transform', name=proxyName)

        typeLib.ObjectType(proxyTransform).setRigNodeType('proxyTransform', lockIt=True)
        cmds.addAttr(proxyTransform, ln='influence', sn='inf', at='message')
        cmds.addAttr(proxyTransform, ln='skinCluster', sn='skclst', at='message')
        cmds.addAttr(proxyTransform, ln='polyDelFacet', sn='pldfct', at='message')
        cmds.addAttr(proxyTransform, ln='baseLoc', sn='bslc', at='message')
        cmds.addAttr(proxyTransform, ln='tipLoc', sn='tplc', at='message')
        cmds.addAttr(proxyTransform, ln='mirrorProxy', sn='mprx', at='message')

        cmds.addAttr(proxyTransform, k=True, ln='showManipulators', sn='smnp', at='bool')
        cmds.setAttr('{0}.showManipulators'.format(proxyTransform), cb=True)

        cmds.addAttr(proxyTransform, k=True, ln='disableBaseCut', sn='dsbc', at='bool')
        cmds.setAttr('{0}.disableBaseCut'.format(proxyTransform), cb=True)

        cmds.addAttr(proxyTransform, k=True, ln='disableTipCut', sn='dstc', at='bool')
        cmds.setAttr('{0}.disableTipCut'.format(proxyTransform), cb=True)

        proxyShape = cmds.createNode('mesh', name=nameLib.buildNewName(proxyName, nameVariant='Shape', newPrefix=None), parent=proxyTransform)

        cmds.connectAttr('{0}.output'.format(polyDelFacet), '{0}.inMesh'.format(proxyShape), force=True)
        cmds.connectAttr('{0}.message'.format(polyDelFacet), '{0}.polyDelFacet'.format(proxyTransform), force=True)
        cmds.polyOptions(proxyShape, db=True)

        shadingEngines = dgLib.getShadingEngines(deformedShape)
        if not shadingEngines:
            cmds.sets(proxyShape, edit=True, forceElement='initialShadingGroup')
        else:
            cmds.sets(proxyShape, edit=True, forceElement=shadingEngines[0])

        # propagate
        #
        cmds.getAttr('{0}.outMesh'.format(proxyShape), silent=True, type=True)

        if advancedMode:  # Create a rig in order to refine the cutting of the proy shape
            # parents = cmds.listRelatives(joint, p=True, pa=True, type='joint') or []
            parent = skeletonLib.getFirstNonOverlapParent(joint, mixed=False)
            children = cmds.listRelatives(joint, c=True, pa=True, type='joint') or []

            baseLocatorName = nameLib.buildNewName(proxyTransform, nameVariant='Base', newPrefix='loc')
            baseLocator = cmds.createNode('joint', ss=True)
            cmds.setAttr('{0}.displayHandle'.format(baseLocator), True)
            cmds.setAttr('{0}.radius'.format(baseLocator), .0)
            result = cmds.polyPlane(w=2, h=2, sx=3, sy=3, ax=[0, 0, 1])
            dgLib.muteIsHistoricallyInteresting(result[0])
            dgLib.muteIsHistoricallyInteresting(result[1])
            cmds.parent(dagLib.getFirstShape(result[0]), baseLocator, r=True, s=True)
            baseLocator = cmds.rename(baseLocator, baseLocatorName)
            pntCnst = cmds.pointConstraint(joint, baseLocator)
            cmds.delete(pntCnst, result[0])
            typeLib.ObjectType(baseLocator).setRigNodeType('proxyBaseManip', lockIt=True)

            tipLocatorName = nameLib.buildNewName(proxyTransform, nameVariant='Tip', newPrefix='loc')
            tipLocator = cmds.createNode('joint', ss=True)
            cmds.setAttr('{0}.displayHandle'.format(tipLocator), True)
            cmds.setAttr('{0}.radius'.format(tipLocator), .0)
            result = cmds.polyPlane(w=2, h=2, sx=3, sy=3, ax=[0, 0, 1])
            dgLib.muteIsHistoricallyInteresting(result[0])
            dgLib.muteIsHistoricallyInteresting(result[1])
            cmds.parent(dagLib.getFirstShape(result[0]), tipLocator, r=True, s=True)
            tipLocator = cmds.rename(tipLocator, tipLocatorName)
            cmds.delete(result[0])
            typeLib.ObjectType(tipLocator).setRigNodeType('proxyTipManip', lockIt=True)

            for loc in [baseLocator, tipLocator]:

                cmds.connectAttr('{0}.showManipulators'.format(proxyTransform), '{0}.visibility'.format(loc), force=True)

                locShape = dagLib.getFirstShape(loc)
                riggingLib.setDisplayOverrides(locShape, enable=True, displayType='Reference', overrideShading=False)

                cmds.addAttr(loc, k=True, ln='showCutPlane', sn='scp', at='bool')
                cmds.setAttr('{0}.showCutPlane'.format(loc), cb=True)
                cmds.connectAttr('{0}.showCutPlane'.format(loc), '{0}.visibility'.format(locShape), force=True)

                polyPlane = dgLib.getFirstTypedConnected('polyPlane', locShape, False, True, False, depth=2, verbose=False)
                if cmds.objExists(polyPlane):
                    cmds.addAttr(loc, k=True, ln='cutPlaneWidth', sn='pw', at='float', minValue=0.1, dv=2.0)
                    cmds.setAttr('{0}.cutPlaneWidth'.format(loc), cb=True)
                    cmds.connectAttr('{0}.cutPlaneWidth'.format(loc), '{0}.width'.format(polyPlane), force=True)

                    cmds.addAttr(loc, k=True, ln='cutPlaneHeight', sn='ph', at='float', minValue=0.1, dv=2.0)
                    cmds.setAttr('{0}.cutPlaneHeight'.format(loc), cb=True)
                    cmds.connectAttr('{0}.cutPlaneHeight'.format(loc), '{0}.height'.format(polyPlane), force=True)

                if not onJointOrient:
                    cmds.addAttr(loc, ln='cutPlaneRotate', at='double3')
                    cmds.addAttr(loc, k=True, ln='cutPlaneRotateX', at='doubleAngle', p='cutPlaneRotate')
                    cmds.addAttr(loc, k=True, ln='cutPlaneRotateY', at='doubleAngle', p='cutPlaneRotate')
                    cmds.addAttr(loc, k=True, ln='cutPlaneRotateZ', at='doubleAngle', p='cutPlaneRotate')

            if children:
                # I place a dummy transform at the barycenter of the children in order to choose between the barycenter or the mainChild
                #
                barycenter = dagLib.childrenBarycenter(joint, mixed=True, space=1)
                dummy = cmds.createNode('transform', parent=joint)
                cmds.setAttr('{0}.translate'.format(dummy), barycenter[0], barycenter[1], barycenter[2], type='double3')
                mainChild = skeletonLib.getJointMainChild(joint, mixed=True)  # mixed is important to allow the proc to analyse my dummy too
                if mainChild == dummy:  # i will search for the closest children in distance
                    v1 = MVector(barycenter).normal()
                    l1 = 1.0
                    if len(children) > 1:
                        for child in children:
                            v2 = MVector(cmds.xform(child, q=True, t=True))
                            l2 = v2.length()
                            if l2 > l1:
                                l1 = l2
                    else:
                        v2 = MVector(cmds.xform(children[0], q=True, t=True))
                        l1 = v2.length()

                    v1 *= l1
                    cmds.setAttr('{0}.translate'.format(dummy), v1.x, v1.y, v1.z, type='double3')
                else:
                    mainChildPos = cmds.getAttr('{0}.translate'.format(mainChild))[0]
                    cmds.setAttr('{0}.translate'.format(dummy), mainChildPos[0], mainChildPos[1], mainChildPos[2], type='double3')

                pntCnst = cmds.pointConstraint(dummy, tipLocator)
                cmds.delete(pntCnst, dummy)

                baseLocatorAimName = nameLib.buildNewName(baseLocator, nameVariant='', newPrefix='aim')
                baseLocatorAim = cmds.createNode('transform', ss=True, name=baseLocatorAimName, parent=tipLocator)
                baseLocatorAim = cmds.parent(baseLocatorAim, world=True)[0]
                aimCnst = cmds.aimConstraint(baseLocatorAim, baseLocator, aimVector=[0, 0, 1], worldUpType='none')[0]

                if onJointOrient:
                    animLib.redirectOnJointOrient(aimCnst, False)
                else:
                    cmds.connectAttr('{0}.cutPlaneRotate'.format(baseLocator), '{0}.offset'.format(aimCnst), force=True)

                tipLocatorAimName = nameLib.buildNewName(tipLocator, nameVariant='', newPrefix='aim')
                tipLocatorAim = cmds.createNode('transform', ss=True, name=tipLocatorAimName, parent=joint)
                tipLocatorAim = cmds.parent(tipLocatorAim, world=True)[0]
                aimCnst = cmds.aimConstraint(tipLocatorAim, tipLocator, aimVector=[0, 0, 1], upVector=[1, 0, 0], worldUpType='objectrotation', worldUpVector=[1, 0, 0], worldUpObject=baseLocator)[0]

                if onJointOrient:
                    animLib.redirectOnJointOrient(aimCnst, False)
                else:
                    cmds.connectAttr('{0}.cutPlaneRotate'.format(tipLocator), '{0}.offset'.format(aimCnst), force=True)
            elif parent:
                jointPos = MVector(cmds.xform(joint, q=True, ws=True, t=True))
                parentPos = MVector(cmds.xform(parent, q=True, ws=True, t=True))
                siblings = skeletonLib.getJointSiblings(joint, mixed=False)
                parentMainChild = ''
                if not siblings:
                    aimCnst = cmds.aimConstraint(parent, baseLocator, aimVector=[0, 0, -1], worldUpType='none')[0]
                else:
                    parentMainChild = skeletonLib.getJointMainChild(parent, mixed=True)
                    if cmds.objExists(parentMainChild):
                        parentMainChildPos = MVector(cmds.xform(parentMainChild, q=True, ws=True, t=True))
                        dot = (parentMainChildPos - jointPos).normal() * (jointPos - parentPos).normal()
                        if dot < mathLib.kDoubleEpsilon:
                            aimCnst = cmds.aimConstraint(parent, baseLocator, aimVector=[0, 0, -1], worldUpType='none')[0]
                        else:
                            aimCnst = cmds.aimConstraint(parentMainChild, baseLocator, aimVector=[0, 0, 1], worldUpType='none')[0]
                    else:
                        aimCnst = cmds.aimConstraint(parent, baseLocator, aimVector=[0, 0, -1], worldUpType='none')[0]

                cmds.delete(aimCnst)
                if not siblings:
                    v1 = jointPos - parentPos
                    l1 = v1.length()
                    v1 = MVector([0, 0, 1]) * l1
                else:
                    while siblings:
                        closestRes = dagLib.getClosestTransformToPoint((jointPos.x, jointPos.y, jointPos.z), otherTransforms=siblings)
                        if closestRes[1] < mathLib.kDoubleEpsilon:
                            siblings.pop(siblings.index(closestRes[0]))
                        else:
                            break

                    v1 = MVector([0, 0, 1]) * closestRes[1]

                tipLocator = cmds.parent(tipLocator, baseLocator)[0]
                cmds.makeIdentity(tipLocator, apply=False, t=True, r=True, s=True)
                cmds.setAttr('{0}.translate'.format(tipLocator), v1.x, v1.y, v1.z, type='double3')
                tipLocator = cmds.parent(tipLocator, world=True)[0]

                baseLocatorAimName = nameLib.buildNewName(baseLocator, nameVariant='', newPrefix='aim')
                baseLocatorAim = cmds.createNode('transform', ss=True, name=baseLocatorAimName, parent=tipLocator)
                baseLocatorAim = cmds.parent(baseLocatorAim, world=True)[0]

                aimCnst = cmds.aimConstraint(baseLocatorAim, baseLocator, aimVector=[0, 0, 1], worldUpType='none')[0]
                if onJointOrient:
                    animLib.redirectOnJointOrient(aimCnst, False)
                else:
                    cmds.connectAttr('{0}.cutPlaneRotate'.format(baseLocator), '{0}.offset'.format(aimCnst), force=True)

                tipLocatorAimName = nameLib.buildNewName(tipLocator, nameVariant='', newPrefix='aim')
                tipLocatorAim = cmds.createNode('transform', ss=True, name=tipLocatorAimName, parent=joint)
                tipLocatorAim = cmds.parent(tipLocatorAim, world=True)[0]

                aimCnst = cmds.aimConstraint(tipLocatorAim, tipLocator, aimVector=[0, 0, 1], upVector=[1, 0, 0], worldUpType='objectrotation', worldUpVector=[1, 0, 0], worldUpObject=baseLocator)[0]
                if onJointOrient:
                    animLib.redirectOnJointOrient(aimCnst, False)
                else:
                    cmds.connectAttr('{0}.cutPlaneRotate'.format(tipLocator), '{0}.offset'.format(aimCnst), force=True)
            else:
                tipLocator = cmds.parent(tipLocator, baseLocator)[0]
                cmds.makeIdentity(tipLocator, apply=False, t=True, r=True, s=True)
                cmds.setAttr('{0}.translate'.format(tipLocator), 0, 0, 1, type='double3')
                tipLocator = cmds.parent(tipLocator, world=True)[0]

                baseLocatorAimName = nameLib.buildNewName(baseLocator, nameVariant='', newPrefix='aim')
                baseLocatorAim = cmds.createNode('transform', ss=True, name=baseLocatorAimName, parent=tipLocator)
                baseLocatorAim = cmds.parent(baseLocatorAim, world=True)[0]

                aimCnst = cmds.aimConstraint(baseLocatorAim, baseLocator, aimVector=[0, 0, 1], worldUpType='none')[0]
                if onJointOrient:
                    animLib.redirectOnJointOrient(aimCnst, False)
                else:
                    cmds.connectAttr('{0}.cutPlaneRotate'.format(baseLocator), '{0}.offset'.format(aimCnst), force=True)

                tipLocatorAimName = nameLib.buildNewName(tipLocator, nameVariant='', newPrefix='aim')
                tipLocatorAim = cmds.createNode('transform', ss=True, name=tipLocatorAimName, parent=joint)
                tipLocatorAim = cmds.parent(tipLocatorAim, world=True)[0]

                aimCnst = cmds.aimConstraint(tipLocatorAim, tipLocator, aimVector=[0, 0, 1], upVector=[1, 0, 0], worldUpType='objectrotation', worldUpVector=[1, 0, 0], worldUpObject=baseLocator)[0]
                if onJointOrient:
                    animLib.redirectOnJointOrient(aimCnst, False)
                else:
                    cmds.connectAttr('{0}.cutPlaneRotate'.format(tipLocator), '{0}.offset'.format(aimCnst), force=True)

                adjustOnBoundingBox = True  # force a BB calculation, because it was impossible to determine the length of the bone

            if advancedMode:
                cmds.connectAttr('{0}.message'.format(baseLocator), '{0}.baseLoc'.format(proxyTransform), force=True)
                cmds.connectAttr('{0}.message'.format(tipLocator), '{0}.tipLoc'.format(proxyTransform), force=True)
                # calculation of the length in Z of the proxy's boundingBox
                # in order to adjust the distance of the tip cut
                #
                if adjustOnBoundingBox:
                    cmds.disconnectAttr('{0}.output'.format(polyDelFacet), '{0}.inMesh'.format(proxyShape))
                    proxyTransform = cmds.parent(proxyTransform, baseLocator)[0]
                    cmds.makeIdentity(proxyTransform, apply=True, t=True, r=True, s=True)
                    l = cmds.getAttr('{0}.boundingBoxSizeZ'.format(proxyTransform))
                    if proxiesGroup and cmds.objExists(proxiesGroup):
                        proxyTransform = cmds.parent(proxyTransform, proxiesGroup)[0]
                    else:
                        proxyTransform = cmds.parent(proxyTransform, world=True)[0]
                    cmds.makeIdentity(proxyTransform, apply=True, t=True, r=True, s=True)
                    cmds.connectAttr('{0}.output'.format(polyDelFacet), '{0}.inMesh'.format(proxyShape), force=True)

                    wpos = MPoint(0, 0, (l * .5), 1) * MMatrix(cmds.getAttr('{0}.worldMatrix'.format(baseLocator)))
                    cmds.setAttr('{0}.translate'.format(tipLocator), wpos.x, wpos.y, wpos.z, type='double3')

                cutBase = cmds.polyCut(proxyShape)[0]
                dgLib.muteIsHistoricallyInteresting(cutBase)
                cmds.setAttr('{0}.deleteFaces'.format(cutBase), True)
                cmds.connectAttr('{0}.disableBaseCut'.format(proxyTransform), '{0}.nodeState'.format(cutBase), force=True)

                decomposeMatrix = cmds.createNode('decomposeMatrix')
                dgLib.muteIsHistoricallyInteresting(decomposeMatrix)
                multMatrixBase = cmds.createNode('multMatrix')
                dgLib.muteIsHistoricallyInteresting(multMatrixBase)
                cmds.connectAttr('{0}.worldMatrix'.format(baseLocator), '{0}.matrixIn[0]'.format(multMatrixBase), force=True)
                cmds.connectAttr('{0}.worldInverseMatrix'.format(proxyShape), '{0}.matrixIn[1]'.format(multMatrixBase), force=True)

                cmds.connectAttr('{0}.matrixSum'.format(multMatrixBase), '{0}.inputMatrix'.format(decomposeMatrix), force=True)
                cmds.connectAttr('{0}.outputTranslate'.format(decomposeMatrix), '{0}.cutPlaneCenter'.format(cutBase), force=True)
                cmds.connectAttr('{0}.outputRotate'.format(decomposeMatrix), '{0}.cutPlaneRotate'.format(cutBase), force=True)

                cutTip = cmds.polyCut(proxyShape)[0]
                dgLib.muteIsHistoricallyInteresting(cutTip)
                cmds.setAttr('{0}.deleteFaces'.format(cutTip), True)
                cmds.connectAttr('{0}.disableTipCut'.format(proxyTransform), '{0}.nodeState'.format(cutTip), force=True)

                decomposeMatrix = cmds.createNode('decomposeMatrix')
                dgLib.muteIsHistoricallyInteresting(decomposeMatrix)
                multMatrixTip = cmds.createNode('multMatrix')
                dgLib.muteIsHistoricallyInteresting(multMatrixTip)
                cmds.connectAttr('{0}.worldMatrix'.format(tipLocator), '{0}.matrixIn[0]'.format(multMatrixTip), force=True)
                cmds.connectAttr('{0}.worldInverseMatrix'.format(proxyShape), '{0}.matrixIn[1]'.format(multMatrixTip), force=True)

                cmds.connectAttr('{0}.matrixSum'.format(multMatrixTip), '{0}.inputMatrix'.format(decomposeMatrix), force=True)
                cmds.connectAttr('{0}.outputTranslate'.format(decomposeMatrix), '{0}.cutPlaneCenter'.format(cutTip), force=True)
                cmds.connectAttr('{0}.outputRotate'.format(decomposeMatrix), '{0}.cutPlaneRotate'.format(cutTip), force=True)

                cleanGroupName = nameLib.NameParser(joint).setNamePrefix('prx')
                cleanGroup = cmds.createNode('transform', parent=baseLocator, name=cleanGroupName)
                if proxiesGroup and cmds.objExists(proxiesGroup):
                    cleanGroup = cmds.parent(cleanGroup, proxiesGroup)[0]
                else:
                    cleanGroup = cmds.parent(cleanGroup, world=True)[0]

                # switch the upVector of tipLocator and baseLocator so it is no more dependent of the rotation of baseLocator
                #
                aimCnst = dgLib.getFirstTypedConnected(nodeType='aimConstraint', nodeOrPlug=baseLocator, returnPlug=False, source=True, destination=False, depth=2, verbose=False)
                if cmds.objExists(aimCnst):
                    cmds.aimConstraint(aimCnst, edit=True, worldUpVector=[1, 0, 0], worldUpType='objectrotation', worldUpObject=cleanGroup)
                    wp = cmds.xform(baseLocator, query=True, t=True, ws=True)
                    if wp[0] < .0:  # reverse the upvector for the right side
                        upv = cmds.aimConstraint(aimCnst, query=True, upVector=True)
                        cmds.aimConstraint(aimCnst, edit=True, upVector=[upv[0] * -1, upv[1] * -1, upv[2] * -1])

                aimCnst = dgLib.getFirstTypedConnected(nodeType='aimConstraint', nodeOrPlug=tipLocator, returnPlug=False, source=True, destination=False, depth=2, verbose=False)
                if cmds.objExists(aimCnst):
                    cmds.aimConstraint(aimCnst, edit=True, worldUpObject=cleanGroup)

                attributeLib.lockAllAttributes(cleanGroup)
                proxyTransform, baseLocator, tipLocator, baseLocatorAim, tipLocatorAim = cmds.parent(proxyTransform, baseLocator, tipLocator, baseLocatorAim, tipLocatorAim, cleanGroup)

                # retreive the new names of the proxy elements after re-parenting
                #
                proxyElements = cmds.listRelatives(cleanGroup, ad=True, pa=True, type='transform') or []
                for element in proxyElements:
                    if typeLib.ObjectType(element).isOfType('proxyTransform'):
                        proxyTransform = element
                        proxyShape = dagLib.getFirstShape(proxyTransform)
                    elif typeLib.ObjectType(element).isOfType('proxyBaseManip'):
                        baseLocator = element
                    elif typeLib.ObjectType(element).isOfType('proxyTipManip'):
                        tipLocator = element

                attributeLib.lockAllAttributes(proxyTransform)
                if onJointOrient:
                    attributeLib.lockAttributes(baseLocator, ['sx', 'sy', 'sz', 'v'])
                    attributeLib.hideAttributes(baseLocator, ['sx', 'sy', 'sz', 'v'])
                    attributeLib.lockAttributes(tipLocator, ['sx', 'sy', 'sz', 'v'])
                    attributeLib.hideAttributes(tipLocator, ['sx', 'sy', 'sz', 'v'])
                else:
                    attributeLib.lockAttributes(baseLocator, ['rx', 'ry', 'rz', 'sx', 'sy', 'sz', 'v'])
                    attributeLib.hideAttributes(baseLocator, ['rx', 'ry', 'rz', 'sx', 'sy', 'sz', 'v'])
                    attributeLib.lockAttributes(tipLocator, ['rx', 'ry', 'rz', 'sx', 'sy', 'sz', 'v'])
                    attributeLib.hideAttributes(tipLocator, ['rx', 'ry', 'rz', 'sx', 'sy', 'sz', 'v'])

                cmds.dgdirty(baseLocator)
                cmds.dgdirty(tipLocator)

                cmds.setAttr('{0}.intermediateObject'.format(baseLocatorAim), True)
                cmds.setAttr('{0}.intermediateObject'.format(tipLocatorAim), True)
                attributeLib.lockAllAttributes(baseLocatorAim)
                attributeLib.lockAllAttributes(tipLocatorAim)

            if reducePoly:
                polyReduce = cmds.polyReduce(proxyShape, version=1, termination=0, percentage=reductionAmount, shp=0, keepQuadsWeight=1.0, cachingReduce=True)[0]
                dgLib.muteIsHistoricallyInteresting(polyReduce)
                cmds.addAttr(proxyTransform, k=True, ln='decimation', sn='dcmt', at='double', min=.0, dv=reductionAmount, max=100.0)
                cmds.setAttr('{0}.decimation'.format(proxyTransform), cb=True)
                cmds.connectAttr('{0}.decimation'.format(proxyTransform), '{0}.percentage'.format(polyReduce), force=True)

        if not keepHistory:
            # cmds.disconnectAttr('{0}.worldMesh'.format(deformedShape), '{0}.inputPolymesh'.format(polyDelFacet))
            # cmds.disconnectAttr('{0}.output'.format(polyDelFacet), '{0}.inMesh'.format(proxyShape))
            # cmds.delete(polyDelFacet)
            cmds.delete(proxyShape, ch=True)
            if advancedMode:
                cmds.delete(polyDelFacet, baseLocator, tipLocator, baseLocatorAim, tipLocatorAim)

    except:
        raise
        # raise RuntimeError('[createProxy] Problems occured during the creation of proxy {0}'.format(proxyName))

    return proxyTransform


def getProxyNode(proxyTransform, nodeType=None):
    """
    Get one of the registered node in a proxy rig
    :param proxyTransform: The transform of a proxy
    :param nodeType: one of the registered type: 'influence', 'skinCluster', 'polyDelFacet', 'baseLoc', 'tipLoc' and 'mirrorProxy'
    """
    node = None
    registeredType = ['influence', 'skinCluster', 'polyDelFacet', 'baseLoc', 'tipLoc', 'mirrorProxy']
    if proxyTransform and cmds.objExists(proxyTransform) and typeLib.ObjectType(proxyTransform).isOfType('proxyTransform'):
        if nodeType in registeredType:
            inCx = cmds.listConnections('{0}.{1}'.format(proxyTransform, nodeType), s=True, d=False) or []
            if inCx:
                node = inCx[0]

    return node


def finalizeProxies(proxiesGroup, switchPlug=None, progressBar=None):
    """
    Clean the proxies, parent then to their corresponding joint, the history, if present, for each proxy is killed
    :param proxiesGroup: The group where the proxies are stored
    :param switchPlug: The switch plug to switch between full and proxy geometry
    """
    success = True
    if not proxiesGroup or not cmds.objExists(proxiesGroup):
        cmds.error('[finalizeProxies] No proxy group supplied')

    proxies = cmds.listRelatives(proxiesGroup, c=True, pa=True, type='transform') or []
    if proxies:
        createdBar = False
        if not progressBar:
            progressBar = QProgressBar()
            progressBar.setWindowTitle('Finalizing proxies...')
            createdBar = True

        progressBar.setMinimum(0)
        progressBar.setMaximum(len(proxies))
        progressBar.setVisible(True)

        for i, proxy, in enumerate(proxies):
            if isinstance(progressBar, QProgressBar):
                progressBar.setValue(i)
                progressBar.setFormat('Finalizing proxy {0} %p%'.format(proxy))
            success *= finalizeProxy(proxy, switchPlug)

        proxies = cmds.listRelatives(proxiesGroup, c=True, pa=True, type='transform') or []
        if len(proxies) <= 1:
            cmds.delete(proxiesGroup)
        else:
            cmds.warning('[finalizeProxies] Not all the proxies have been stored in the rig')

        skinningJointsGroup = 'grp_skinningJoints'
        if cmds.objExists(skinningJointsGroup):
            cmds.delete(skinningJointsGroup)

        if isinstance(progressBar, QProgressBar):
            progressBar.reset()
            progressBar.setVisible(False)
            if createdBar:
                progressBar.deleteLater()
    else:
        success *= False

    return success


def finalizeProxy(proxy, switchPlug=None):
    """
    Clean the proxy, parent it to its corresponding joint, the history, if present, for each proxy is killed
    :param proxy: The proxy
    :param switchPlug: The switch plug to switch between full and proxy geometry
    """
    success = True
    if proxy and cmds.objExists(proxy):
        children = cmds.listRelatives(proxy, c=True, pa=True) or []
        proxyTransform = None
        for child in children:
            if typeLib.ObjectType(child).isOfType('proxyTransform'):
                proxyTransform = child
                break

        if proxyTransform:
            unlinkProxyToInfluence(proxyTransform)
            # History deletion
            #
            proxyShape = dagLib.getFirstShape(proxyTransform)
            cmds.delete(proxyShape, ch=True)
            polyDelFacet = getProxyNode(proxyTransform, nodeType='polyDelFacet')
            if polyDelFacet and cmds.objExists(polyDelFacet):
                cmds.delete(polyDelFacet)
            else:
                success *= False

            baseLoc = getProxyNode(proxyTransform, nodeType='baseLoc')
            if baseLoc and cmds.objExists(baseLoc):
                cmds.delete(baseLoc)
            else:
                success *= False

            tipLoc = getProxyNode(proxyTransform, nodeType='tipLoc')
            if tipLoc and cmds.objExists(tipLoc):
                cmds.delete(tipLoc)
            else:
                success *= False

            influence = getProxyNode(proxyTransform, nodeType='influence')
            if influence and cmds.objExists(influence):
                attributeLib.unlockAllAttributes(proxy)
                skinCluster = getProxyNode(proxyTransform, nodeType='skinCluster')
                if skinCluster and cmds.objExists(skinCluster):
                    deformedGeometries = cmds.skinCluster(skinCluster, query=True, geometry=True) or []
                    deformedGeometries = [deformedGeometry for deformedGeometry in deformedGeometries if dagLib.isAMesh(deformedGeometry)]
                    if not deformedGeometries:
                        cmds.error('[finalizeProxy] No deformed geometries found for the suppLied skinCLuster {0}'.format(skinCluster))
                    deformedShape = None
                    if deformedGeometries:
                        deformedShape = deformedGeometries[0]
                        deformedTransform = dagLib.getFirstTransform(deformedShape)

                if not switchPlug:
                    if not cmds.attributeQuery('proxies', node=deformedTransform, exists=True):
                        cmds.addAttr(deformedTransform, k=True, ln='proxies', sn='prx', at='bool')
                        cmds.setAttr('{0}.proxies'.format(deformedTransform), cb=True)
                        switchPlug = '{0}.proxies'.format(deformedTransform)
                    else:
                        switchPlug = '{0}.proxies'.format(deformedTransform)

                elif not attributeLib.checkPlug(switchPlug):
                    node = attributeLib.nodeFromPlug(switchPlug)
                    attr = attributeLib.attributeFromPlug(switchPlug)
                    if cmds.objExists(node):
                        cmds.addAttr(node, k=True, ln=attr, sn=attr, at='bool')
                        cmds.setAttr(switchPlug, cb=True)
                    else:
                        cmds.error('[finalizeProxy] Node {0} does not exist'.format(node))

                elif 'bool' != cmds.getAttr(switchPlug, type=True):
                    cmds.error('[finalizeProxy] Invalid supplied switch plug {0}'.format(switchPlug))

                outCx = cmds.listConnections(switchPlug, s=False, d=True, scn=True, type='reverse') or []
                reverse = ''
                if outCx:
                    reverse = outCx[0]

                cmds.connectAttr(switchPlug, '{0}.visibility'.format(proxy), force=True)
                if not attributeLib.isPlugConnected('{0}.visibility'.format(deformedShape), side=0):
                    if not cmds.objExists(reverse):
                        reverse = cmds.createNode('reverse')
                    if not attributeLib.isPlugConnected('{0}.inputX'.format(reverse), side=0):
                        cmds.connectAttr(switchPlug, '{0}.inputX'.format(reverse), force=True)
                    cmds.connectAttr('{0}.outputX'.format(reverse), '{0}.visibility'.format(deformedShape), force=True)

                # now the proxy can be parented
                #
                riggingLib.setDisplayOverrides(proxyShape, enable=True, displayType='Reference')
                proxy = cmds.parent(proxy, influence)[0]
                attributeLib.hideAttributes(proxy, 'visibility')
                attributeLib.lockAllAttributes(proxy)
            else:
                success *= False

        else:
            success *= False
    else:
        success *= False

    return success


def linkMirrorProxies(proxiesGroups, onJointOrient=False, verbose=False, progressBar=None):
    """
    Connect mirror proxies with history from Left to right
    :param proxiesGroups: The group where are the stored the proxies
    """
    if not genericTools.isIterable(proxiesGroups):
        if isinstance(proxiesGroups, basestring):
            if not cmds.objExists(proxiesGroups):
                cmds.error('[linkMirrorProxies] Invalid parameter for proxiesGroups supplied')
            else:
                proxiesGroups = [proxiesGroups]
        else:
            cmds.error('[linkMirrorProxies] Invalid parameter for proxiesGroups supplied')
    else:
        temp = [proxiesGroup for proxiesGroup in proxiesGroups if isinstance(proxiesGroup, basestring) and cmds.objExists(proxiesGroup) and cmds.objectType(proxiesGroup, isType='transform')]
        if temp:
            proxiesGroups = temp

    proxies = []
    for proxiesGroup in proxiesGroups:
        dags = cmds.listRelatives(proxiesGroup, c=True, pa=True, type='transform') or []
        if dags:
            for dag in dags:
                children = cmds.listRelatives(dag, c=True, pa=True) or []
                for child in children:
                    if typeLib.ObjectType(child).isOfType('proxyTransform'):
                        proxies.append(child)
                        break

    createdBar = False
    if not progressBar:
        progressBar = QProgressBar()
        progressBar.setWindowTitle('Wiring mirror proxies...')
        createdBar = True

    # now search for the mirrors
    #
    progressBar.setMinimum(0)
    progressBar.setMaximum(len(proxies))
    progressBar.setVisible(True)
    mirrors = []
    nameParser = nameLib.NameParser()
    for i, proxy in enumerate(proxies):
        if isinstance(progressBar, QProgressBar):
            progressBar.setValue(i)
            progressBar.setFormat('Mirroring for proxy {0} %p%'.format(proxy))
        if proxy not in mirrors:
            nameParser.setName(proxy)
            suffix = nameParser.getNameSuffix()
            if suffix and nameLib.isValidSuffixLocation(suffix) and 'L' == suffix:  # we mirror from left to right
                inverseLocationSuffix = nameLib.inverseLocationSuffix(suffix)
                newName = nameParser.setNameSuffix(inverseLocationSuffix)
                filters = nameLib.filterByName(newName, proxies)
                if filters:
                    mirrorProxy = filters[0]
                    if cmds.attributeQuery('mirrorProxy', node=proxy, exists=True):
                        if not attributeLib.isPlugConnected('{0}.mirrorProxy'.format(proxy), side=0) and not attributeLib.isPlugConnected('{0}.mirrorProxy'.format(mirrorProxy), side=0):
                            cmds.connectAttr('{0}.message'.format(mirrorProxy), '{0}.mirrorProxy'.format(proxy), force=True)
                            cmds.connectAttr('{0}.message'.format(proxy), '{0}.mirrorProxy'.format(mirrorProxy), force=True)
                            mirrors.append(proxy)
                            mirrors.append(mirrorProxy)
                            if verbose:
                                print 'Register mirrors:', proxy, ' <-> ', mirrorProxy
                        else:
                            print 'Proxies:', proxy, 'and', mirrorProxy, 'have already been registered has mirrors !!'
                            continue

                        if cmds.attributeQuery('decimation', node=proxy, exists=True) and cmds.attributeQuery('decimation', node=mirrorProxy, exists=True):
                            if not attributeLib.isPlugConnected('{0}.decimation'.format(mirrorProxy), side=0):
                                cmds.connectAttr('{0}.decimation'.format(proxy), '{0}.decimation'.format(mirrorProxy), force=True)
                                print('\t{0}.decimation connected.'.format(mirrorProxy))
                            else:
                                print('\t{0}.decimation already connected.'.format(mirrorProxy))

                        # now connect the transformations of the locator from left to right
                        #
                        for locAttr in ['baseLoc', 'tipLoc']:
                            loc, mirrorLoc = getProxyNode(proxy, nodeType=locAttr), getProxyNode(mirrorProxy, nodeType=locAttr)
                            if loc and mirrorLoc:
                                if not attributeLib.isPlugConnected('{0}.tx'.format(mirrorLoc), side=0):
                                    dgLib.insertMultDoubleLinear('{0}.tx'.format(loc), -1.0, outPlug='{0}.tx'.format(mirrorLoc))
                                    print('\t{0}.tx connected.'.format(mirrorLoc))
                                else:
                                    print('\t{0}.tx already connected.'.format(mirrorLoc))

                                if not attributeLib.isPlugConnected('{0}.ty'.format(mirrorLoc), side=0):
                                    cmds.connectAttr('{0}.ty'.format(loc), '{0}.ty'.format(mirrorLoc), force=True)
                                    print('\t{0}.ty connected.'.format(mirrorLoc))
                                else:
                                    print('\t{0}.ty already connected.'.format(mirrorLoc))

                                if not attributeLib.isPlugConnected('{0}.tz'.format(mirrorLoc), side=0):
                                    cmds.connectAttr('{0}.tz'.format(loc), '{0}.tz'.format(mirrorLoc), force=True)
                                    print('\t{0}.tz connected.'.format(mirrorLoc))
                                else:
                                    print('\t{0}.tz already connected.'.format(mirrorLoc))

                                if onJointOrient:
                                    if not attributeLib.isPlugConnected('{0}.rx'.format(mirrorLoc), side=0):
                                        cmds.connectAttr('{0}.rx'.format(loc), '{0}.rx'.format(mirrorLoc), force=True)
                                        print('\t{0}.rx connected.'.format(mirrorLoc))
                                    else:
                                        print('\t{0}.rx already connected.'.format(mirrorLoc))

                                    if not attributeLib.isPlugConnected('{0}.ry'.format(mirrorLoc), side=0):
                                        dgLib.insertMultDoubleLinear('{0}.ry'.format(loc), -1.0, outPlug='{0}.ry'.format(mirrorLoc))
                                        print('\t{0}.ry connected.'.format(mirrorLoc))
                                    else:
                                        print('\t{0}.ry already connected.'.format(mirrorLoc))

                                    if not attributeLib.isPlugConnected('{0}.rz'.format(mirrorLoc), side=0):
                                        dgLib.insertMultDoubleLinear('{0}.rz'.format(loc), -1.0, outPlug='{0}.rz'.format(mirrorLoc))
                                        print('\t{0}.rz connected.'.format(mirrorLoc))
                                    else:
                                        print('\t{0}.rz already connected.'.format(mirrorLoc))

                                else:
                                    if cmds.attributeQuery('cutPlaneRotate', node=loc, exists=True) and cmds.attributeQuery('cutPlaneRotate', node=mirrorLoc, exists=True):
                                        if not attributeLib.isPlugConnected('{0}.cutPlaneRotateX'.format(mirrorLoc), side=0):
                                            cmds.connectAttr('{0}.cutPlaneRotateX'.format(loc), '{0}.cutPlaneRotateX'.format(mirrorLoc), force=True)
                                            print('\t{0}.cutPlaneRotateX connected.'.format(mirrorLoc))
                                        else:
                                            print('\t{0}.cutPlaneRotateX already connected.'.format(mirrorLoc))

                                        if not attributeLib.isPlugConnected('{0}.cutPlaneRotateY'.format(mirrorLoc), side=0):
                                            dgLib.insertMultDoubleLinear('{0}.cutPlaneRotateY'.format(loc), -1.0, outPlug='{0}.cutPlaneRotateY'.format(mirrorLoc))
                                            print('\t{0}.cutPlaneRotateY connected.'.format(mirrorLoc))
                                        else:
                                            print('\t{0}.cutPlaneRotateY already connected.'.format(mirrorLoc))

                                        if not attributeLib.isPlugConnected('{0}.cutPlaneRotateZ'.format(mirrorLoc), side=0):
                                            dgLib.insertMultDoubleLinear('{0}.cutPlaneRotateZ'.format(loc), -1.0, outPlug='{0}.cutPlaneRotateZ'.format(mirrorLoc))
                                            print('\t{0}.cutPlaneRotateZ connected.'.format(mirrorLoc))
                                        else:
                                            print('\t{0}.cutPlaneRotateZ already connected.'.format(mirrorLoc))
                elif verbose:
                    cmds.warning('[linkMirrorProxies] No mirror found for node {0}'.format(proxy))

    if isinstance(progressBar, QProgressBar):
        progressBar.reset()
        progressBar.setVisible(False)
        if createdBar:
            progressBar.deleteLater()

    return mirrors


def editProxy(proxy, modelPanel='modelPanel4', verbose=False):
    """
    Set the persp view in edit mode for the proxy, the componentList of the polyDelFacet can be edited
    :param proxy: The proxy
    :param verbose: Debug info
    """
    if not proxy or not cmds.objExists(proxy):
        cmds.error('[editProxy] No proxy supplied')

    if not typeLib.ObjectType(proxy).isOfType('proxyTransform'):
        cmds.error('[editProxy] Invalid proxy supplied, {0}'.format(proxy))

    if not cmds.panel(modelPanel, query=True, exists=True):
        cmds.error('[editProxy] Invalid panel supplied, {0}'.format(modelPanel))

    polyDelFacet = getProxyNode(proxy, nodeType='polyDelFacet')
    if not cmds.objExists(polyDelFacet):
        cmds.error('[editProxy] No history found on proxy {0}'.format(proxy))

    inputShapes = cmds.listConnections('{0}.inputPolymesh'.format(polyDelFacet), s=True, d=False, type='mesh', shapes=True) or []
    if not inputShapes:
        cmds.error('[editProxy] Unable to find input mesh for proxy {0}'.format(proxy))

    inputShape = inputShapes[0]
    inputTransform = dagLib.getFirstTransform(inputShape)

    cmds.setAttr('{0}.showManipulators'.format(proxy), True)

    baseLoc = getProxyNode(proxy, nodeType='baseLoc')
    if cmds.objExists(baseLoc):
        cmds.setAttr('{0}.showCutPlane'.format(baseLoc), True)

    tipLoc = getProxyNode(proxy, nodeType='tipLoc')
    if cmds.objExists(tipLoc):
        cmds.setAttr('{0}.showCutPlane'.format(tipLoc), True)

    # set the display of the persp view
    # and isolate the necessary items
    #
    if not dagLib.nodeIsVisible(inputTransform):
        cmds.showHidden(inputTransform, above=True)

    if cmds.isolateSelect(modelPanel, query=True, state=True):
        cmds.isolateSelect(modelPanel, state=False)

    cmds.selectMode(object=True)
    cmds.select(cl=True)
    cmds.isolateSelect(modelPanel, state=True)
    cmds.select(inputTransform, proxy, baseLoc, tipLoc)
    cmds.isolateSelect(modelPanel, addSelected=True)
    cmds.select(cl=True)

    riggingLib.setDisplayOverrides(proxy, enable=True, displayType='Reference', levelOfDetail='Full', color=0, overrideShading=True)

    cmds.displaySurface(inputShape, xRay=True)
    cmds.modelEditor(modelPanel, edit=True, displayAppearance="smoothShaded", displayTextures=False, shadows=False, displayLights="default")

    # Select the face coming to the polyDelFacet
    #
    faces = cmds.getAttr('{0}.inputComponents'.format(polyDelFacet)) or []
    if not faces:
        cmds.error('[editPolyDelFacet] Unable to retreive the face from the proxy {0}'.format(proxy))

    allFaces = [face.split('.')[-1] for face in cmds.ls('{0}.f[*]'.format(inputShape), fl=True)]
    facesToSelect = list(set(allFaces) - set(faces))

    # set the selection mode and type
    #
    if cmds.selectMode(query=True, object=True):
        cmds.selectType(objectComponent=True, allComponents=False)
        cmds.selectType(objectComponent=True, facet=True)
    else:
        cmds.selectType(allComponents=False)
        cmds.selectType(facet=True)

    cmds.selectMode(component=True)
    cmds.hilite(inputShape)
    selection = []
    for face in facesToSelect:
        selection.append('{0}.{1}'.format(inputTransform, face))

    cmds.select(selection)

    # set to a paintSelection context on facet
    #
    cmds.setToolTo('artSelectContext')
    currentCtx = cmds.currentCtx()
    cmds.artSelectCtx(currentCtx, edit=True, sop='select')


def updateProxy(proxy, update=True, modelPanel='modelPanel4', verbose=False):
    """
    Update the componentList of the polyDelFacet of the proxy
    :param proxy: The proxy
    :param verbose: Debug info
    """
    if not proxy or not cmds.objExists(proxy):
        cmds.error('[updateProxy] No proxy supplied')

    if not typeLib.ObjectType(proxy).isOfType('proxyTransform'):
        cmds.error('[updateProxy] Invalid proxy supplied, {0}'.format(proxy))

    if not cmds.panel(modelPanel, query=True, exists=True):
        cmds.error('[updateProxy] Invalid panel supplied, {0}'.format(modelPanel))

    polyDelFacet = getProxyNode(proxy, nodeType='polyDelFacet')
    if not cmds.objExists(polyDelFacet):
        cmds.error('[updateProxy] No history found on proxy {0}'.format(proxy))

    inputShapes = cmds.listConnections('{0}.inputPolymesh'.format(polyDelFacet), s=True, d=False, type='mesh', shapes=True) or []
    if not inputShapes:
        cmds.error('[updateProxy] Unable to find input mesh for proxy {0}'.format(proxy))

    # Update the face coming to the polyDelFacet
    #
    if update:
        updateProxyPolyDelFacet(proxy)

    inputShape = inputShapes[0]
    inputTransform = dagLib.getFirstTransform(inputShape)

    baseLoc = getProxyNode(proxy, nodeType='baseLoc')
    if cmds.objExists(baseLoc):
        cmds.setAttr('{0}.showCutPlane'.format(baseLoc), False)

    tipLoc = getProxyNode(proxy, nodeType='tipLoc')
    if cmds.objExists(tipLoc):
        cmds.setAttr('{0}.showCutPlane'.format(tipLoc), False)

    cmds.setAttr('{0}.showManipulators'.format(proxy), False)
    # Restore the display of the persp view
    # and un-isolate the items
    #
    if dagLib.nodeIsVisible(inputShape):
        cmds.hide(inputTransform)

    cmds.isolateSelect(modelPanel, state=False)
    cmds.setFocus(modelPanel)
    cmds.selectMode(object=True)
    cmds.selectType(allObjects=True)

    riggingLib.setDisplayOverrides(proxy, enable=False, displayType='Normal', levelOfDetail='Full', color=0, overrideShading=True)

    cmds.displaySurface(inputShape, xRay=False)

    cmds.select(proxy)
    # Restore the selection context
    #
    cmds.setToolTo('selectSuperContext')


def updateProxyPolyDelFacet(proxy):
    """
    Update the polyDelFacet of the proxy
    :param proxy: The proxy
    """
    if not proxy or not cmds.objExists(proxy):
        cmds.error('[updateProxyPolyDelFacet] No proxy supplied')

    if not typeLib.ObjectType(proxy).isOfType('proxyTransform'):
        cmds.error('[updateProxyPolyDelFacet] Invalid proxy supplied, {0}'.format(proxy))

    polyDelFacet = getProxyNode(proxy, nodeType='polyDelFacet')
    if not cmds.objExists(polyDelFacet):
        cmds.error('[updateProxyPolyDelFacet] No history found on proxy {0}'.format(proxy))

    inputShapes = cmds.listConnections('{0}.inputPolymesh'.format(polyDelFacet), s=True, d=False, type='mesh', shapes=True) or []
    if not inputShapes:
        cmds.error('[updateProxyPolyDelFacet] Unable to find input mesh for proxy {0}'.format(proxy))

    inputShape = inputShapes[0]
    inputTransform = dagLib.getFirstTransform(inputShape)

    # Update the face coming to the polyDelFacet
    #
    allFaces = cmds.ls('{0}.f[*]'.format(inputTransform), fl=True)
    selectedFaces = cmds.filterExpand(ex=True, sm=34 or [])
    if selectedFaces:
        for selectedFace in selectedFaces:
            node = attributeLib.nodeFromPlug(selectedFace)
            if node == inputTransform:
                allFaces.pop(allFaces.index(selectedFace))

        allFaces = [face.split('.')[-1] for face in allFaces]
        cmds.setAttr('{0}.inputComponents'.format(polyDelFacet), len(allFaces), *allFaces, type='componentList')


def isProxiesGroupInEditMode(proxiesGroup):
    """
    Check if the current proxies group is set in edit mode
    :param proxiesGroup: The proxiesGroup
    """
    editMode = False
    if proxiesGroup and cmds.objExists(proxiesGroup) and typeLib.ObjectType(proxiesGroup).isOfType('proxiesGroup'):
        editMessagePlug = '{0}.edited'.format(proxiesGroup)
        inPlugs = cmds.listConnections(editMessagePlug, s=True, d=False, p=True) or []
        if inPlugs:
            node = attributeLib.nodeFromPlug(inPlugs[0])
            attribute = attributeLib.attributeFromPlug(inPlugs[0])
            if typeLib.ObjectType(node).isOfType('proxyTransform') and attribute == 'message':
                editMode = True
    else:
        cmds.error('[isProxiesGroupInEditMode] Invalid proxies group {0}'.format(proxiesGroup))
    return editMode


def isProxyCurrentlyEdited(proxy):
    """
    Check if the current proxy is currently in edit mode
    :param proxy: The proxy transform
    """
    currentlyEdited = False
    if proxy and cmds.objExists(proxy) and typeLib.ObjectType(proxy).isOfType('proxyTransform'):
        editMessagePlug = '{0}.message'.format(proxy)
        outPlugs = cmds.listConnections(editMessagePlug, s=False, d=True, p=True) or []
        if outPlugs:
            for outPlug in outPlugs:
                node = attributeLib.nodeFromPlug(outPlug)
                attribute = attributeLib.attributeFromPlug(outPlug)
                if typeLib.ObjectType(node).isOfType('proxiesGroup') and attribute == 'edited':
                    currentlyEdited = True
                    break
    else:
        cmds.error('[isProxyCurrentlyEdited] Invalid proxy {0}'.format(proxy))

    return currentlyEdited


def getCurrentlyEditedProxy(proxiesGroup):
    """
    Get the current proxy currently in edit mode
    :param proxyGroup:
    """
    currentlyEdited = ''
    if proxiesGroup and cmds.objExists(proxiesGroup) and typeLib.ObjectType(proxiesGroup).isOfType('proxiesGroup'):
        dags = cmds.listRelatives(proxiesGroup, c=True, pa=True, type='transform') or []
        if dags:
            for dag in dags:
                children = cmds.listRelatives(dag, c=True, pa=True) or []
                for child in children:
                    if typeLib.ObjectType(child).isOfType('proxyTransform'):
                        if isProxyCurrentlyEdited(child):
                            currentlyEdited = child
                            break
    else:
        cmds.error('[getCurrentlyEditedProxy] Invalid proxies group {0}'.format(proxiesGroup))

    return currentlyEdited


def proxyBoundingBox(proxy, otherTransform=None, verbose=False):
    """
    Compute the boundingBox in the space of transform
    :param proxy: The proxy transform
    :param transform: The other proxy
    :rtyp MBoundingBox
    """
    boundingBox = MBoundingBox()
    if proxy and cmds.objExists(proxy) and typeLib.ObjectType(proxy).isOfType('proxyTransform'):
        proxyShape = dagLib.getFirstShape(proxy)
        positions = cmds.xform('{0}.vtx[*]'.format(proxyShape), q=True, ws=True, t=True) or []
        positions = zip(positions[::3], positions[1::3], positions[2::3])

        if not otherTransform:
            otherTransform = cmds.listRelatives(proxy, p=True, pa=True, type='transform')[0]

        if verbose:
            print 'BoundingBox for', proxy, 'Use transform', otherTransform

        if otherTransform and cmds.objExists(otherTransform) and cmds.objectType(otherTransform, isAType='transform'):
            worldInverseMatrix = MMatrix(cmds.getAttr('{0}.worldInverseMatrix'.format(otherTransform)))

            for position in positions:
                localPoint = MPoint(position) * worldInverseMatrix
                boundingBox.expand(localPoint)

    return boundingBox


def mergeProxies(proxy, *otherProxies, **kwargs):
    """
    Merge the first proxy withe the other proxies
    :param proxy: The proxy source that will receive the other proxies
    :param *otherProxies: the other proxies
    """
    if proxy and cmds.objExists(proxy) and typeLib.ObjectType(proxy).isOfType('proxyTransform'):
        if not genericTools.isIterable(otherProxies):
            if isinstance(otherProxies, basestring):
                if not cmds.objExists(otherProxies):
                    raise ValueError('[mergeProxies] Invalid parameter for otherProxies supplied')
                else:
                    otherProxies = [otherProxies]
            else:
                raise ValueError('[mergeProxies] Invalid parameter for otherProxies supplied')
        else:
            temp = [prx for prx in otherProxies if isinstance(prx, basestring) and cmds.objExists(prx) and typeLib.ObjectType(prx).isOfType('proxyTransform')]
            if temp:
                otherProxies = temp

        verbose = genericTools.getKWargs(kwargs, 'verbose', defaultValue=False)  # @UnusedVariable
        if otherProxies:
            proxyBB = proxyBoundingBox(proxy, otherTransform=None)
            toDelete = []
            polyDelFacet = getProxyNode(proxy, nodeType='polyDelFacet')

            inputShapes = cmds.listConnections('{0}.inputPolymesh'.format(polyDelFacet), s=True, d=False, type='mesh', shapes=True) or []
            if not inputShapes:
                cmds.error('[mergeProxies] Unable to find input mesh for proxy {0}'.format(proxy))

            inputShape = inputShapes[0]

            faces = cmds.getAttr('{0}.inputComponents'.format(polyDelFacet)) or []
            # Unflatten the list
            #
            faces = set(cmds.ls(['{0}.{1}'.format(inputShape, face) for face in faces], fl=True))

            for otherProxy in otherProxies:
                # Select the face coming to the polyDelFacet
                #
                otherPolyDelfacet = getProxyNode(otherProxy, nodeType='polyDelFacet')

                otherInputShapes = cmds.listConnections('{0}.inputPolymesh'.format(otherPolyDelfacet), s=True, d=False, type='mesh', shapes=True) or []
                if not otherInputShapes:
                    cmds.error('[mergeProxies] Unable to find input mesh for proxy {0}'.format(otherProxy))

                otherInputShape = otherInputShapes[0]
                if otherInputShape != inputShape:  # Must have the same source shape
                    continue

                otherFaces = cmds.getAttr('{0}.inputComponents'.format(otherPolyDelfacet)) or []
                if not otherFaces:
                    cmds.error('[mergeProxies] Unable to retreive the face from the proxy {0}'.format(otherProxy))

                # Unflatten the list
                #
                otherFaces = set(cmds.ls(['{0}.{1}'.format(otherInputShape, otherFace) for otherFace in otherFaces], fl=True))

                faces = faces & otherFaces  # new set with elements common to s and t

                toDelete.append(cmds.listRelatives(otherProxy, p=True, pa=True, type='transform')[0])

                otherProxyBB = proxyBoundingBox(otherProxy, otherTransform=proxy)
                proxyBB.expand(otherProxyBB)

            faces = [face.split('.')[-1] for face in faces]
            cmds.setAttr('{0}.inputComponents'.format(polyDelFacet), len(faces), *faces, type='componentList')

            cmds.delete(toDelete)

            baseLocator = getProxyNode(proxy, nodeType='baseLoc')
            tipLocator = getProxyNode(proxy, nodeType='tipLoc')

            cmds.setAttr('{0}.translateZ'.format(baseLocator), (proxyBB.min.z * 0.9))
            cmds.setAttr('{0}.translateZ'.format(tipLocator), (proxyBB.max.z * 0.9))

            cmds.setAttr('{0}.disableBaseCut'.format(proxy), False)
            cmds.setAttr('{0}.disableTipCut'.format(proxy), False)


def isProxyLinkedToInfluence(proxy):
    """
    Test if a proxy is connected by a decomposeMatrix to its influence
    :param proxy: The proxy
    """
    proxyLinkedToInfluence = False
    if proxy and cmds.objExists(proxy) and typeLib.ObjectType(proxy).isOfType('proxyTransform'):
        proxyGroup = cmds.listRelatives(proxy, p=True, pa=True, type='transform')[0]
        decomposeMatrix = dgLib.getFirstTypedConnected('decomposeMatrix', proxyGroup, returnPlug=False, source=True, destination=False, depth=1, verbose=False)
        if cmds.objExists(decomposeMatrix):
            proxyLinkedToInfluence = True

    return proxyLinkedToInfluence


def linkProxyToInfluence(proxy):
    """
    Link the proxy to its matching influence in the rig
    :param proxy: The proxy
    """
    if proxy and cmds.objExists(proxy) and typeLib.ObjectType(proxy).isOfType('proxyTransform'):
        influence = getProxyNode(proxy, nodeType='influence')
        proxyGroup = cmds.listRelatives(proxy, p=True, pa=True, type='transform')[0]
        if not isProxyLinkedToInfluence(proxy):
            attributeLib.unlockAllAttributes(proxyGroup)
            infNull = cmds.createNode('transform', p=influence)
            proxyNull = cmds.createNode('transform', p=proxyGroup)
            proxyNull = cmds.parent(proxyNull, infNull)[0]

            decomposeMatrix = cmds.createNode('decomposeMatrix')
            cmds.connectAttr('{0}.worldMatrix'.format(proxyNull), '{0}.inputMatrix'.format(decomposeMatrix), force=True)
            cmds.connectAttr('{0}.outputTranslate'.format(decomposeMatrix), '{0}.translate'.format(proxyGroup), force=True)
            cmds.connectAttr('{0}.outputRotate'.format(decomposeMatrix), '{0}.rotate'.format(proxyGroup), force=True)
            cmds.connectAttr('{0}.outputScale'.format(decomposeMatrix), '{0}.scale'.format(proxyGroup), force=True)
            cmds.connectAttr('{0}.outputShear'.format(decomposeMatrix), '{0}.shear'.format(proxyGroup), force=True)
        else:
            cmds.warning('[linkProxyToInfluence] Proxy {0} is already linked to influence {1}'.format(proxy, influence))


def unlinkProxyToInfluence(proxy):
    """
    Unlink the proxy to its matching influence in the rig
    :param proxy: The proxy
    """
    if proxy and cmds.objExists(proxy) and typeLib.ObjectType(proxy).isOfType('proxyTransform'):
        proxyGroup = cmds.listRelatives(proxy, p=True, pa=True, type='transform')[0]
        if isProxyLinkedToInfluence(proxy):
            decomposeMatrix = dgLib.getFirstTypedConnected('decomposeMatrix', proxyGroup, returnPlug=False, source=True, destination=False, depth=1, verbose=False)
            upStreamPlug = cmds.connectionInfo('{0}.inputMatrix'.format(decomposeMatrix), sfd=True)
            if cmds.objExists(upStreamPlug):
                proxyNull = attributeLib.nodeFromPlug(upStreamPlug)
                cmds.disconnectAttr('{0}.worldMatrix'.format(proxyNull), '{0}.inputMatrix'.format(decomposeMatrix))

                cmds.disconnectAttr('{0}.outputTranslate'.format(decomposeMatrix), '{0}.translate'.format(proxyGroup))
                cmds.disconnectAttr('{0}.outputRotate'.format(decomposeMatrix), '{0}.rotate'.format(proxyGroup))
                cmds.disconnectAttr('{0}.outputScale'.format(decomposeMatrix), '{0}.scale'.format(proxyGroup))
                cmds.disconnectAttr('{0}.outputShear'.format(decomposeMatrix), '{0}.shear'.format(proxyGroup))

                cmds.delete(decomposeMatrix)
                cmds.delete(cmds.listRelatives(proxyNull, p=True, pa=True, type='transform')[0])
                attributeLib.lockAllAttributes(proxyGroup)


def mirrorProxyFacets(proxy, direction='-x', update=True, progressBar=None):
    """
    Mirror the facet of the polyDelFacet to the mirror proxy
    :param proxy: The proxy
    :param direction: could be -x +x -y +y -z +z
    :rtype list
    :return The mirror faces
    """
    mirrorFaces = []
    validAxes = {'-x': [-1, 1, 1], '+x': [-1, 1, 1], '-y': [1, -1, 1], '+y': [1, -1, 1], '-z': [1, 1, -1], '+z': [1, 1, -1]}
    default = [-1, 1, 1]
    if proxy and cmds.objExists(proxy) and typeLib.ObjectType(proxy).isOfType('proxyTransform'):
        mirrorProxy = getProxyNode(proxy, nodeType='mirrorProxy')
        if mirrorProxy and cmds.objExists(mirrorProxy):
            proxyPolyDelFacet = getProxyNode(proxy, nodeType='polyDelFacet')
            mirrorProxyPolyDelFacet = getProxyNode(mirrorProxy, nodeType='polyDelFacet')

            inputShapes = cmds.listConnections('{0}.inputPolymesh'.format(proxyPolyDelFacet), s=True, d=False, type='mesh', shapes=True) or []
            if not inputShapes:
                cmds.error('[mirrorProxyFacets] Unable to find input mesh for proxy {0}'.format(proxy))

            inputShape = inputShapes[0]
            inputTransform = dagLib.getFirstTransform(inputShape)

            # Get the face coming to the polyDelFacet
            #
            faces = cmds.getAttr('{0}.inputComponents'.format(proxyPolyDelFacet))
            faces = ['{0}.{1}'.format(inputTransform, face) for face in faces]

            facesCenter = meshLib.getFacesCenter(*faces)

            mirrorInputShapes = cmds.listConnections('{0}.inputPolymesh'.format(mirrorProxyPolyDelFacet), s=True, d=False, type='mesh', shapes=True) or []
            if not mirrorInputShapes:
                cmds.error('[mirrorProxyFacets] Unable to find input mesh for proxy {0}'.format(mirrorProxy))

            mirrorInputShape = mirrorInputShapes[0]
            mirrorInputTransform = dagLib.getFirstTransform(mirrorInputShape)

            createdBar = False
            if not progressBar:
                progressBar = QProgressBar()
                progressBar.setWindowTitle('Mirroring facets...')
                createdBar = True

            progressBar.setMinimum(0)
            progressBar.setMaximum(len(facesCenter))
            progressBar.setVisible(True)

            for index in facesCenter:
                if isinstance(progressBar, QProgressBar):
                    progressBar.setValue(index)
                    progressBar.setFormat('Mirroring facets #{0} %p%'.format(index))
                point = facesCenter[index]
                worldPos = [point[0] * validAxes.get(direction, default)[0], point[1] * validAxes.get(direction, default)[1], point[2] * validAxes.get(direction, default)[2]]
                # result is a tuple (closestVertex, closestPolygonId, closestVertIdx, minLength)
                closestPolygonId = meshLib.getClosestVertexOnMesh(mirrorInputTransform, worldPos, space=MSpace.kWorld)[1]
                mirrorFaces.append('f[{0}]'.format(closestPolygonId))

                print index, closestPolygonId

            if isinstance(progressBar, QProgressBar):
                progressBar.reset()
                progressBar.setVisible(False)
                if createdBar:
                    progressBar.deleteLater()

            if mirrorFaces:
                if update:
                    cmds.setAttr('{0}.inputComponents'.format(mirrorProxyPolyDelFacet), len(mirrorFaces), *mirrorFaces, type='componentList')
                else:
                    for i, face in enumerate(mirrorFaces):
                        mirrorFaces[i] = '{0}.{1}'.format(mirrorInputTransform, mirrorFaces[i])

                    cmds.select(mirrorFaces)

    return mirrorFaces







