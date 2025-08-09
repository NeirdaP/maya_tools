# -*- coding: utf-8 -*-
'''
Created on 24 juil. 2014

@author: ogeorges

'''

import json
import os
from collections import OrderedDict
from uas.common.ui.qt_abstraction import QProgressBar

import maya.api.OpenMaya as om
import maya.cmds as cmds
import dagLib, meshLib, nameLib, attributeLib, dgLib, mathLib
from decorators import time_usage


__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2014 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"


def computeWeightsFromVolumeWeighter(weighter, softCurve='1,0.5,2,0,1,2,1,0,2', softFalloff=1, progressBar=False):
    '''
    Based on the volume weighter, compute the new weights
    '''
    weights = []
    currentSelection = cmds.ls(sl=True, tr=True)
    if cmds.objExists(weighter):
        if cmds.attributeQuery('blendShapeNode', n=weighter, exists=True):
            blendShapeNode = cmds.connectionInfo('{0}.blendShapeNode'.format(weighter), sfd=True).split('.')[0]
        else:
            raise RuntimeError('[computeWeightsFromVolumeWeighter] Attribute "blendShapeNode" does not exist on node {0}'.format(weighter))

        if cmds.attributeQuery('deformedNode', n=weighter, exists=True):
            deformedNode = cmds.connectionInfo('{0}.deformedNode'.format(weighter), sfd=True).split('.')[0]
        else:
            raise RuntimeError('[computeWeightsFromVolumeWeighter] Attribute "deformedNode" does not exist on node {0}'.format(weighter))

        if cmds.attributeQuery('sphereNode', n=weighter, exists=True):
            sphereNode = cmds.connectionInfo('{0}.sphereNode'.format(weighter), sfd=True).split('.')[0]
        else:
            raise RuntimeError('[computeWeightsFromVolumeWeighter] Attribute "sphereNode" does not exist on node {0}'.format(weighter))

        center = cmds.xform(sphereNode, query=True, rp=True, a=True, ws=True)
        radius = 0.0
        influenceSphereShape = dagLib.getFirstShape(sphereNode)
        if cmds.attributeQuery('radius', n=influenceSphereShape, exists=True):
            radius = cmds.getAttr('{0}.radius'.format(influenceSphereShape))
        else:
            raise RuntimeError('[computeWeightsFromVolumeWeighter] Attribute radius does not exist on node {0}'.format(influenceSphereShape))

        if cmds.objExists(deformedNode) and cmds.objExists(blendShapeNode):
            shape = dagLib.getFirstShape(deformedNode)
            if cmds.objectType(blendShapeNode, isAType='blendShape'):
                deformed = cmds.blendShape(blendShapeNode, query=True, geometry=True)
                deformedIndexes = cmds.blendShape(blendShapeNode, query=True, geometryIndices=True)
                if shape in deformed:
                    deformIndex = deformedIndexes[deformed.index(shape)]
                    cpCount = len(cmds.ls('{0}.cp[*]'.format(shape), fl=True) or [])
                    # Retreive the closest point on the deformed mesh
                    #
                    envelope = cmds.getAttr('{0}.envelope'.format(blendShapeNode))
                    cmds.setAttr('{0}.envelope'.format(blendShapeNode), .0)
                    result = meshLib.getClosestVertexOnMesh(deformedNode, center)
                    cmds.setAttr('{0}.envelope'.format(blendShapeNode), envelope)
                    closestVertex = result[0]
                    distance = result[3]
                    radius = max(.0, radius - distance)
                    if radius:
                        # Enable soft selection
                        #
                        cmds.softSelect(softSelectEnabled=True, softSelectDistance=radius, softSelectCurve=softCurve, softSelectFalloff=softFalloff, enableFalseColor=True)
                        cmds.select(closestVertex)
                        opacities = meshLib.getSoftSelection(opacityMult=1.0)[-1][0]
                        for i in xrange(cpCount):
                            baseWeightsPlug = '{0}.inputTarget[{1}].baseWeights[{2}]'.format(blendShapeNode, deformIndex, i)
                            weights.append(opacities.get(i, 0.0))
                            cmds.setAttr(baseWeightsPlug, opacities.get(i, 0.0))
                    else:
                        for i in xrange(cpCount):
                            baseWeightsPlug = '{0}.inputTarget[{1}].baseWeights[{2}]'.format(blendShapeNode, deformIndex, i)
                            weights.append(.0)
                            cmds.setAttr(baseWeightsPlug, .0)

                    cmds.softSelect(softSelectEnabled=False)
                    cmds.select(currentSelection)

    return weights


def computeWeightsFromPlaneWeighter(weighter, progressBar=False):
    '''
    Based on the plane weighter, compute the new weights
    '''
    weights = []
    if cmds.objExists(weighter):
        if cmds.attributeQuery('blendShapeNode', n=weighter, exists=True):
            blendShapeNode = cmds.connectionInfo('{0}.blendShapeNode'.format(weighter), sfd=True).split('.')[0]
        else:
            raise RuntimeError('[computeWeightsFromPlaneWeighter] Attribute "blendShapeNode" does not exist on node {0}'.format(weighter))

        if cmds.attributeQuery('deformedNode', n=weighter, exists=True):
            deformedNode = cmds.connectionInfo('{0}.deformedNode'.format(weighter), sfd=True).split('.')[0]
        else:
            raise RuntimeError('[computeWeightsFromPlaneWeighter] Attribute "deformedNode" does not exist on node {0}'.format(weighter))

        if cmds.attributeQuery('planeNode', n=weighter, exists=True):
            planeNode = cmds.connectionInfo('{0}.planeNode'.format(weighter), sfd=True).split('.')[0]
        else:
            raise RuntimeError('[computeWeightsFromPlaneWeighter] Attribute "planeNode" does not exist on node {0}'.format(weighter))

        if cmds.attributeQuery('rampNode', n=weighter, exists=True):
            rampNode = cmds.connectionInfo('{0}.rampNode'.format(weighter), sfd=True).split('.')[0]
        else:
            raise RuntimeError('[computeWeightsFromPlaneWeighter] Attribute "rampNode" does not exist on node {0}'.format(weighter))

        if cmds.attributeQuery('normalNode', n=weighter, exists=True):
            normalNode = cmds.connectionInfo('{0}.normalNode'.format(weighter), sfd=True).split('.')[0]
        else:
            raise RuntimeError('[computeWeightsFromPlaneWeighter] Attribute "normalNode" does not exist on node {0}'.format(weighter))

        if cmds.objExists(blendShapeNode) and cmds.objExists(deformedNode) and cmds.objExists(planeNode) and cmds.objExists(rampNode) and cmds.objExists(normalNode):
            shape = dagLib.getFirstShape(deformedNode)
            if dagLib.isDeformable(shape):
                # compute weighter in plane node local space
                #
                worldMat = om.MMatrix(cmds.xform(planeNode, query=True, ws=True, a=True, matrix=True))
                worldInverseMat = worldMat.inverse()
                worldNormalPoint = om.MPoint(cmds.xform(normalNode, query=True, ws=True, a=True, rp=True))
                localNormalPoint = worldNormalPoint * worldInverseMat
                # compute the weight for each controlPoint
                #
                controlPoints = cmds.ls('{0}.controlPoints[*]'.format(shape), fl=True)
                # DEBUG
                #
                # print('controlPoints: {0}'.format(controlPoints))
                envelope = cmds.getAttr('{0}.envelope'.format(blendShapeNode))
                cmds.setAttr('{0}.envelope'.format(blendShapeNode), .0)
                if progressBar:
                    amount = len(controlPoints)
                    cmds.progressWindow(title='Computing Weights for {0}'.format(blendShapeNode),
                                        progress=amount,
                                        minValue=0,
                                        maxValue=100,
                                        status='Percent Done: 0%',
                                        isInterruptable=True)

                for idx, controlPoint in enumerate(controlPoints):
                    if progressBar and cmds.progressWindow(query=True, isCancelled=True):
                        break
                    worldPoint = om.MPoint(cmds.xform(controlPoint, query=True, ws=True, a=True, t=True))
                    localPoint = worldPoint * worldInverseMat
                    # The plane axis is X
                    #
                    parameterU = min(1.0, (max(.0, localPoint.x) / localNormalPoint.x))
                    # DEBUG
                    #
                    # cmds.select(controlPoint)
                    # print('controlPoint: {0}'.format(controlPoint))
                    # print('\tlocalPointX: {0} localWeighterPointX: {1}'.format(localPoint.x, localWeighterPoint.x))
                    # print('\tparameter: {0}'.format(parameterU))
                    cmds.setAttr('{0}.uCoord'.format(rampNode), parameterU)
                    weight = cmds.getAttr('{0}.outAlpha'.format(rampNode))
                    # DEBUG
                    #
                    # print('controlPoint: {0}, weight: {1}'.format(controlPoint, weight))
                    weights.append(weight)
                    if progressBar:
                        percentage = (float(idx) / float(amount)) * 100.0
                        cmds.progressWindow(edit=True, progress=percentage, status='Percent Done: {0}%'.format(percentage))
                if progressBar:
                    cmds.progressWindow(endProgress=True)
                # reset the envelope attr
                #
                cmds.setAttr('{0}.envelope'.format(blendShapeNode), envelope)
    else:
        raise ValueError('[computeWeights] The node {0} does not exist'.format(weighter))

    return weights


def installVolumeWeighterCallback(weighter, progressBar=False):
    '''
    Install the callback that will track any change on the weighter and will update the corresponding blendShape
    '''
    callbackId = -1
    if cmds.objExists(weighter):
        if cmds.attributeQuery('callbackId', n=weighter, exists=True):
            callbackId = cmds.getAttr('{0}.callbackId'.format(weighter))
            if cmds.scriptJob(exists=callbackId):
                cmds.warning('[installVolumeWeighterCallback] A callback ({0}) for the weighter {1} already exists'.format(callbackId, weighter))
            else:
                if cmds.attributeQuery('radiusNode', n=weighter, exists=True):
                    radiusNode = cmds.connectionInfo('{0}.radiusNode'.format(weighter), sfd=True).split('.')[0]
                else:
                    cmds.error('[installVolumeWeighterCallback] Unable to retreive the radius node from weighter {0}'.format(weighter))

                attributeChange = '{0}.worldPosition[0]'.format(radiusNode)
                callback = 'blendShapeLib.computeWeightsFromVolumeWeighter(\'{0}\', progressBar={1})'.format(weighter, progressBar)
                callbackId = cmds.scriptJob(allChildren=True, attributeChange=[attributeChange, callback], compressUndo=True)
                cmds.setAttr('{0}.callbackId'.format(weighter), callbackId)
                print('[installVolumeWeighterCallback] A callback ({0}) for the weighter {1} has been install'.format(callbackId, weighter))
        else:
            raise RuntimeError('[installVolumeWeighterCallback] The attribute {0} does not exist on node {1}'.format(callbackId, weighter))
    else:
        raise ValueError('[installVolumeWeighterCallback] The node {0} does not exist'.format(weighter))

    return callbackId


def installPlaneWeighterCallback(weighter, base=True, inputTargetIndex=0, inputTargetGroupIndex=0, progressBar=False):
    '''
    Install the callback that will track any change on the weighter and will update the corresponding blendShape
    '''
    callbackId = -1
    if cmds.objExists(weighter):
        if cmds.attributeQuery('callbackId', n=weighter, exists=True):
            callbackId = cmds.getAttr('{0}.callbackId'.format(weighter))
            if cmds.scriptJob(exists=callbackId):
                cmds.warning('[installPlaneWeighterCallback] A callback ({0}) for the weighter {1} already exists'.format(callbackId, weighter))
            else:
                if cmds.attributeQuery('biasNode', n=weighter, exists=True):
                    biasNode = cmds.connectionInfo('{0}.biasNode'.format(weighter), sfd=True).split('.')[0]
                else:
                    cmds.error('[installPlaneWeighterCallback] Unable to retreive the bias node from weighter {0}'.format(weighter))

                if cmds.attributeQuery('blendShapeNode', n=weighter, exists=True):
                    blendShapeNode = cmds.connectionInfo('{0}.blendShapeNode'.format(weighter), sfd=True).split('.')[0]
                else:
                    cmds.error('[installPlaneWeighterCallback] Unable to retreive the blendShape node from weighter {0}'.format(weighter))

                if cmds.attributeQuery('deformedNode', n=weighter, exists=True):
                    deformedNode = cmds.connectionInfo('{0}.deformedNode'.format(weighter), sfd=True).split('.')[0]
                else:
                    cmds.error('[installPlaneWeighterCallback] Unable to retreive the deformed node from weighter {0}'.format(weighter))

                attributeChange = '{0}.translate'.format(biasNode)
                if base:
                    callback = 'blendShapeLib.setBlendShapeBaseWeights(\'{0}\', \'{1}\', blendShapeLib.computeWeightsFromPlaneWeighter(\'{2}\', progressBar={3}))'.format(deformedNode, blendShapeNode, weighter, progressBar)
                else:
                    callback = 'blendShapeLib.setBlendShapeTargetWeights(\'{0}\', {1}, {2}, blendShapeLib.computeWeightsFromPlaneWeighter(\'{3}\', progressBar={4}))'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, weighter, progressBar)
                callbackId = cmds.scriptJob(allChildren=True, attributeChange=[attributeChange, callback], compressUndo=True)
                cmds.setAttr('{0}.callbackId'.format(weighter), callbackId)
                print('[installPlaneWeighterCallback] A callback ({0}) for the weighter {1} has been install'.format(callbackId, weighter))
        else:
            raise RuntimeError('[installPlaneWeighterCallback] The attribute {0} does not exist on node {1}'.format(callbackId, weighter))
    else:
        raise ValueError('[installPlaneWeighterCallback] The node {0} does not exist'.format(weighter))

    return callbackId


def installPlaneWeighterCallback_v002(weighter, base=True, inputTargetIndex=0, inputTargetGroupIndex=0, progressBar=False):
    '''
    Install the callback that will track any change on the weighter and will update the corresponding blendShape
    '''
    callbackId = -1
    if cmds.objExists(weighter):
        if cmds.attributeQuery('callbackId', n=weighter, exists=True):
            callbackId = cmds.getAttr('{0}.callbackId'.format(weighter))
            if cmds.scriptJob(exists=callbackId):
                cmds.warning('[installPlaneWeighterCallback_v002] A callback ({0}) for the weighter {1} already exists'.format(callbackId, weighter))
            else:
                if cmds.attributeQuery('blendShapeNode', n=weighter, exists=True):
                    blendShapeNode = cmds.connectionInfo('{0}.blendShapeNode'.format(weighter), sfd=True).split('.')[0]
                else:
                    cmds.error('[installPlaneWeighterCallback_v002] Unable to retreive the blendShape node from weighter {0}'.format(weighter))

                if cmds.attributeQuery('deformedNode', n=weighter, exists=True):
                    deformedNode = cmds.connectionInfo('{0}.deformedNode'.format(weighter), sfd=True).split('.')[0]
                else:
                    cmds.error('[installPlaneWeighterCallback_v002] Unable to retreive the deformed node from weighter {0}'.format(weighter))

                if cmds.attributeQuery('triggerNode', n=weighter, exists=True):
                    triggerNode = cmds.connectionInfo('{0}.triggerNode'.format(weighter), sfd=True).split('.')[0]
                else:
                    cmds.error('[installPlaneWeighterCallback] Unable to retreive the trigger node from weighter {0}'.format(weighter))

                attributeChange = '{0}.translate'.format(triggerNode)
                if base:
                    callback = 'blendShapeLib.setBlendShapeBaseWeights(\'{0}\', \'{1}\', blendShapeLib.computeWeightsFromPlaneWeighter(\'{2}\', progressBar={3}))'.format(deformedNode, blendShapeNode, weighter, progressBar)
                else:
                    callback = 'blendShapeLib.setBlendShapeTargetWeights(\'{0}\', {1}, {2}, blendShapeLib.computeWeightsFromPlaneWeighter(\'{3}\', progressBar={4}))'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, weighter, progressBar)

                callbackId = cmds.scriptJob(allChildren=True, attributeChange=[attributeChange, callback], compressUndo=True)
                cmds.setAttr('{0}.callbackId'.format(weighter), callbackId)

                print('[installPlaneWeighterCallback_v002] A callback ({0}) for the weighter {1} has been install'.format(callbackId, weighter))
        else:
            raise RuntimeError('[installPlaneWeighterCallback_v002] The attribute {0} does not exist on node {1}'.format(callbackId, weighter))
    else:
        raise ValueError('[installPlaneWeighterCallback_v002] The node {0} does not exist'.format(weighter))

    return callbackId


def unInstallWeighterCallback(weighter):
    '''
    Uninstall the callback previously install by installWeighterCallback
    '''
    success = False
    if cmds.objExists(weighter):
        if cmds.attributeQuery('callbackId', n=weighter, exists=True):
            callbackId = cmds.getAttr('{0}.callbackId'.format(weighter))
            if cmds.scriptJob(exists=callbackId):
                try:
                    cmds.scriptJob(force=True, kill=callbackId)
                    cmds.setAttr('{0}.callbackId'.format(weighter), -1)
                    print('[unInstallWeighterCallback] The callback ({0}) of the weighter {1} has been uninstall'.format(callbackId, weighter))
                    success = True
                except:
                    cmds.error('[unInstallWeighterCallback] Unable to uninstall the callback ({0}) of the weighter {1}'.format(callbackId, weighter))
                    pass
            else:
                cmds.warning('[unInstallWeighterCallback] The callback ({0}) of the weighter {1} does not exist'.format(callbackId, weighter))
                cmds.setAttr('{0}.callbackId'.format(weighter), -1)
        else:
            raise RuntimeError('[unInstallWeighterCallback] The attribute {0} does not exist on node {1}'.format(callbackId, weighter))
    else:
        raise ValueError('[unInstallWeighterCallback] The node {0} does not exist'.format(weighter))

    return success


def setBlendShapeBaseWeights(deformedNode, blendShapeNode, baseWeights):
    '''
    Update the blendShape weights based on the weighter position
    '''
    if cmds.objExists(deformedNode) and cmds.objExists(blendShapeNode) and isinstance(baseWeights, list):
        shape = dagLib.getFirstShape(deformedNode)
        if cmds.objectType(blendShapeNode, isAType='blendShape'):
            deformed = cmds.blendShape(blendShapeNode, query=True, geometry=True)
            deformedIndexes = cmds.blendShape(blendShapeNode, query=True, geometryIndices=True)
            if shape in deformed:
                deformIndex = deformedIndexes[deformed.index(shape)]
                cpCount = len(cmds.ls('{0}.cp[*]'.format(shape), fl=True) or [])
                # If the supplied baseWeights list length is inferior of the controlPoints size, fill with the remaining weights with .0
                #
                if len(baseWeights) < cpCount:
                    baseWeights.extend([w - w for w in xrange(cpCount - len(baseWeights))])

                for i in xrange(cpCount):
                    baseWeightsPlug = '{0}.inputTarget[{1}].baseWeights[{2}]'.format(blendShapeNode, deformIndex, i)
                    cmds.setAttr(baseWeightsPlug, baseWeights[i])
            else:
                raise ValueError('[setBlendShapeBaseWeights] The node {0} is not deformed by {1}'.format(deformedNode, blendShapeNode))
        else:
            raise ValueError('[setBlendShapeBaseWeights] The node {0} is not a blendShape'.format(blendShapeNode))
    else:
        raise ValueError('[setBlendShapeBaseWeights] At least one of the supplied objects does not exist or the supplied parameter for baseWeights is invalid')


def getBlendShapeBaseWeights(deformedNode, blendShapeNode):
    '''
    Get the blendShape base weights
    '''
    baseWeights = []
    if cmds.objExists(deformedNode) and cmds.objExists(blendShapeNode):
        shape = dagLib.getFirstShape(deformedNode)
        if cmds.objectType(blendShapeNode, isAType='blendShape'):
            deformed = cmds.blendShape(blendShapeNode, query=True, geometry=True)
            deformedIndexes = cmds.blendShape(blendShapeNode, query=True, geometryIndices=True)
            if shape in deformed:
                deformIndex = deformedIndexes[deformed.index(shape)]
                cpCount = len(cmds.ls('{0}.cp[*]'.format(shape), fl=True) or [])

                for i in xrange(cpCount):
                    baseWeightsPlug = '{0}.inputTarget[{1}].baseWeights[{2}]'.format(blendShapeNode, deformIndex, i)
                    baseWeights.append(cmds.getAttr(baseWeightsPlug))
            else:
                raise ValueError('[setBlendShapeBaseWeights] The node {0} is not deformed by {1}'.format(deformedNode, blendShapeNode))
        else:
            raise ValueError('[setBlendShapeBaseWeights] The node {0} is not a blendShape'.format(blendShapeNode))
    else:
        raise ValueError('[setBlendShapeBaseWeights] At least one of the supplied objects does not exist or the supplied parameter for baseWeights is invalid')

    return baseWeights


def getBlendShapeAliasAttrIndex(blendShapeNode, aliasAttr):
    '''
    Get the weight from its aliasAttr
    '''
    if cmds.objExists(blendShapeNode) and cmds.objectType(blendShapeNode, isType='blendShape'):
        index = -1
        aliasAttrs = cmds.aliasAttr(blendShapeNode, query=True)
        for i in xrange(0, len(aliasAttrs), 2):
            alias = aliasAttrs[i]
            weight = aliasAttrs[i + 1]
            if alias == aliasAttr:
                plug = '{0}.{1}'.format(blendShapeNode, weight)
                index = attributeLib.attributeIndexFromPlug(plug, 'weight')
                break
        if index == -1:
            raise RuntimeWarning('[getBlendShapeAliasAttrIndex] The supplied aliasAttr {0} is not present on node {1}'.format(aliasAttr, blendShapeNode))
    else:
        raise ValueError('[getBlendShapeAliasAttrIndex] Invalid node supplied {0}'.format(blendShapeNode))

    return index


def getAliasAttrFromWeightAttr(blendShapeNode, weightAttr):
    '''
    Get the aliasAttr from its weight
    '''
    aliasAttr = ''
    if cmds.objExists(blendShapeNode) and cmds.objectType(blendShapeNode, isType='blendShape'):
        weightPlug = '{0}.{1}'.format(blendShapeNode, weightAttr)
        if cmds.objExists(weightPlug):
            aliasAttrs = cmds.aliasAttr(blendShapeNode, query=True)
        for i in xrange(0, len(aliasAttrs), 2):
            alias = aliasAttrs[i]
            weight = aliasAttrs[i + 1]
            if weight == weightAttr:
                aliasAttr = '{0}'.format(alias)
                break
        if not len(aliasAttr):
            raise RuntimeWarning('[getAliasAttrFromWeightAttr] Unable to find an aliasAttr for attribute {0} on node {1}'.format(weightAttr, blendShapeNode))
    else:
        raise ValueError('[getAliasAttrFromWeightAttr] Invalid node supplied {0}'.fomrat(blendShapeNode))

    return aliasAttr


def isBlendShapeInputTargetItemConnected(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex):
        '''
        '''
        connected = False
        if cmds.objExists(blendShapeNode):
            inputGeomTargetplug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].inputTargetItem[{3}].inputGeomTarget'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex)
            inputGeomTarget = cmds.connectionInfo(inputGeomTargetplug, sfd=True)
            if cmds.objExists(inputGeomTarget):
                connected = True

        return connected


def getBlendShapeInputTargetItem(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex):
        '''
        '''
        inputTargetItem = ''
        if cmds.objExists(blendShapeNode):
            inputGeomTargetplug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].inputTargetItem[{3}].inputGeomTarget'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex)
            inputGeomTarget = cmds.connectionInfo(inputGeomTargetplug, sfd=True)
            if cmds.objExists(inputGeomTarget):
                inputTargetItem = attributeLib.nodeFromPlug(inputGeomTarget)

        return inputTargetItem


def getBlendShapeInputGeomTargets(blendShapeNode, inputTargetIndex=0):
    '''
    Retreive all the targets of a blendShape node for a specific inputTarget
    '''
    inputGeomTargets = []
    if cmds.objExists(blendShapeNode) and cmds.objectType(blendShapeNode, isType='blendShape'):
        inputTargetPlug = '{0}.inputTarget'.format(blendShapeNode)
        inputTargetIndexes = cmds.getAttr(inputTargetPlug, multiIndices=True)
        if inputTargetIndex not in inputTargetIndexes:
            raise ValueError('[getBlendShapeInputGeomTargets] Invalid inputTargetIndex {0}'.format(inputTargetIndex))

        inputTargetGroupPlug = '{0}.inputTarget[{1}].inputTargetGroup'.format(blendShapeNode, inputTargetIndex)
        inputTargetGroupIndexes = cmds.getAttr(inputTargetGroupPlug, multiIndices=True) or []
        for inputTargetGroupIndex in inputTargetGroupIndexes:
            inputTargetItemPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].inputTargetItem'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex)
            inputTargetItemIndexes = cmds.getAttr(inputTargetItemPlug, multiIndices=True)
            for inputTargetItemIndex in inputTargetItemIndexes:
                inputGeomTargetplug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].inputTargetItem[{3}].inputGeomTarget'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex)
                inputGeomTarget = cmds.connectionInfo(inputGeomTargetplug, sfd=True)
                if cmds.objExists(inputGeomTarget):
                    inputGeomTargets.append(dagLib.getFirstTransform(inputGeomTarget.split('.')[0]))
    else:
        raise ValueError('[getBlendShapeInputGeomTargets] Invalid node {0}'.format(blendShapeNode))

    return inputGeomTargets


def getBlendShapeInputIndex(blendShapeNode, outputGeometryShape):
    '''
    Retreive the input index of a blendShape node
    '''
    index = -1
    if cmds.objExists(blendShapeNode) and cmds.objectType(blendShapeNode, isType='blendShape'):
        deformedGeometries = cmds.blendShape(blendShapeNode, query=True, geometry=True) or []
        geometryIndices = cmds.blendShape(blendShapeNode, query=True, geometryIndices=True) or []
        if outputGeometryShape in deformedGeometries:
            idx = deformedGeometries.index(outputGeometryShape)
            index = geometryIndices[idx]

    return index


def isTargetOfBlendShape(target, blendShapeNode):
    '''
    Test if a deformable object is a taret of the supplied blendShape
    '''
    isTargetOfBlendShape = False
    if filter(cmds.objExists, [target, blendShapeNode]) and cmds.nodeType(blendShapeNode) == 'blendShape':
        shape = dagLib.getFirstShape(target)
        target = dagLib.getFirstTransform(shape)
        inputTargetPlug = '{0}.inputTarget'.format(blendShapeNode)
        inputTargetIndexes = cmds.getAttr(inputTargetPlug, multiIndices=True) or []
        for inputTargetIndex in inputTargetIndexes:
            inputGeomTargets = getBlendShapeInputGeomTargets(blendShapeNode, inputTargetIndex)
            if target in inputGeomTargets:
                isTargetOfBlendShape = True
                break
    else:
        raise ValueError('[isTargetOfBlendShape] Invalid nodes {0} and/or {1} supplied'.format(target, blendShapeNode))

    return isTargetOfBlendShape


def getBlendShapeTargetInfos(blendShapeNode, target):
    '''
    Retreive infos about a target: inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex, aliasAttr, activation weight
    '''
    infos = []
    if filter(cmds.objExists, [target, blendShapeNode]) and cmds.nodeType(blendShapeNode) == 'blendShape':
        shape = dagLib.getFirstShape(target)
        downStreamBlendShapes = cmds.listConnections(shape, source=False, destination=True, type='blendShape', shapes=True)
        for idx, blendShape in enumerate(downStreamBlendShapes):
            if blendShape == blendShapeNode:
                downStreamBlendShapesPlug = cmds.listConnections(shape, source=False, destination=True, type='blendShape', shapes=True, plugs=True)[idx]
                inputTargetIndex = attributeLib.attributeIndexFromPlug(downStreamBlendShapesPlug, 'inputTarget')
                inputTargetGroupIndex = attributeLib.attributeIndexFromPlug(downStreamBlendShapesPlug, 'inputTargetGroup')
                inputTargetItemIndex = attributeLib.attributeIndexFromPlug(downStreamBlendShapesPlug, 'inputTargetItem')
                aliasAttr = getAliasAttrFromWeightAttr(blendShapeNode, 'weight[{0}]'.format(inputTargetGroupIndex))
                activationWeight = (inputTargetItemIndex - 5000) / 1000.0
                infos.append((inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex, aliasAttr, activationWeight))
    else:
        raise ValueError('[getBlendShapeTargetInfos] Invalid node {0}'.format(blendShapeNode))

    return infos


def getBlendShapeAliasAttrs(blendShapeNode):
    '''
    Retreive all the alias attribute of the blendShape
    '''
    aliasAttrs = []
    if cmds.objExists(blendShapeNode) and cmds.nodeType(blendShapeNode) == 'blendShape':
        # aliasAttrs = attributeLib.getAliasAttrs(blendShapeNode)[::2]
        indices = cmds.getAttr('{0}.weight'.format(blendShapeNode), multiIndices=True) or []
        if indices:
            for index in indices:
                alias = cmds.aliasAttr('{0}.weight[{1}]'.format(blendShapeNode, index), query=True)
                if len(alias):
                    aliasAttrs.append(alias)

    return aliasAttrs


def setBlendShapeAliasAttrsWeight(blendShapeNode, value, force=False):
    '''
    Set all the blendShape targets to .0, return the value before resetting, as well as the lock state
    '''
    lockedAliasPlugs = []
    initialWeights = []

    if cmds.objExists(blendShapeNode) and cmds.nodeType(blendShapeNode) == 'blendShape':
        aliasAttrs = getBlendShapeAliasAttrs(blendShapeNode)
        for alias in aliasAttrs:
            aliasPlug = '{0}.{1}'.format(blendShapeNode, alias)
            if cmds.getAttr(aliasPlug, lock=True) and not cmds.referenceQuery(blendShapeNode, isNodeReferenced=True) and not cmds.lockNode(blendShapeNode, query=True)[0]:
                if force:
                    cmds.setAttr(aliasPlug, lock=False)
                    lockedAliasPlugs.append(aliasPlug)

            initialWeights.append(cmds.getAttr(aliasPlug))
            if not cmds.getAttr(aliasPlug, lock=True):
                cmds.setAttr(aliasPlug, .0)

    return initialWeights, lockedAliasPlugs


def regenerateBlendShapeTarget(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex):
    '''
    '''
    regeneratedTarget = ''
    inputGeomTargetPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].inputTargetItem[{3}].inputGeomTarget'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex)
    if not cmds.objExists(inputGeomTargetPlug):
        raise RuntimeError('[regenerateShape] Plug {0} does not exist'.format(inputGeomTargetPlug))

    inputGeomTarget = cmds.connectionInfo(inputGeomTargetPlug, sfd=True)
    if cmds.objExists(inputGeomTarget):
        return regeneratedTarget

    deformedGeometries = cmds.blendShape(blendShapeNode, query=True, geometry=True)
    deformedIndexes = cmds.blendShape(blendShapeNode, query=True, geometryIndices=True)
    outputGeometryShape = ''
    if inputTargetIndex in deformedIndexes:
        outputGeometryShape = deformedGeometries[deformedIndexes.index(inputTargetIndex)]
        savedPlugs = attributeLib.savePlugConnections('{0}.weight[{1}]'.format(blendShapeNode, inputTargetGroupIndex), side=2)
        aliasAttrs = getBlendShapeAliasAttrs(blendShapeNode)
        lockedAliasPlugs = []
        initialWeights = []
        for alias in aliasAttrs:
            aliasPlug = '{0}.{1}'.format(blendShapeNode, alias)
            if cmds.getAttr(aliasPlug, lock=True) and not cmds.referenceQuery(blendShapeNode, isNodeReferenced=True) and not cmds.lockNode(blendShapeNode, query=True)[0]:
                cmds.setAttr(aliasPlug, lock=False)
                lockedAliasPlugs.append(aliasPlug)
            initialWeights.append(cmds.getAttr(aliasPlug))
            cmds.setAttr(aliasPlug, .0)

        dgLib.setDeformersChainEnvelop(outputGeometryShape, .0, excludeList=[blendShapeNode])
        outputGeometryTransform = dagLib.getFirstTransform(outputGeometryShape)
        storeGroup = ''
        if not cmds.objExists(storeGroup):
            storeGroupName = 'TARGETS_{0}'.format(
                nameLib.NameParser(outputGeometryTransform).getBaseName())

        weight = (inputTargetItemIndex - 5000) / 1000.0
        inputGeomTarget = cmds.connectionInfo(inputGeomTargetPlug, sfd=True)

        if not cmds.objExists(storeGroup):
            storeGroup = cmds.createNode('transform', name=storeGroupName)

        alias = getAliasAttrFromWeightAttr(blendShapeNode, 'weight[{0}]'.format(inputTargetGroupIndex))
        cmds.setAttr('{0}.{1}'.format(blendShapeNode, alias), weight)
        regeneratedTarget = cmds.duplicate(outputGeometryShape, returnRootsOnly=True)[0]
        cmds.setAttr('{0}.{1}'.format(blendShapeNode, alias), .0)
        dagLib.cleanShapeOrig(regeneratedTarget, fix=True)
        regeneratedTarget = cmds.rename(regeneratedTarget, (alias + '_' + str(int(weight * 100))))
        regeneratedTargetShape = dagLib.getFirstShape(regeneratedTarget)
        cmds.connectAttr('{0}.worldMesh'.format(regeneratedTargetShape), inputGeomTargetPlug, force=True)
        regeneratedTarget = cmds.parent(regeneratedTarget, storeGroup)[0]

        # Restore all the deformers envelope excluding the blendShape node
        #
        dgLib.setDeformersChainEnvelop(outputGeometryShape, 1.0, excludeList=[blendShapeNode])
        if cmds.objExists(storeGroup):
            cmds.hide(storeGroup)
        # Restore the initial weights
        #
        for i, alias in enumerate(aliasAttrs):
            aliasPlug = '{0}.{1}'.format(blendShapeNode, alias)
            cmds.setAttr(aliasPlug, initialWeights[i])
        # Restore the initial connections
        #
        attributeLib.restoreConnections(savedPlugs)
        # Restore the locks
        #
        for lockedAliasPlug in lockedAliasPlugs:
            cmds.setAttr(lockedAliasPlug, lock=True)

    return regeneratedTarget


def regenerateBlendShapeTargets(blendShapeNode, forceRegeneration=True, forceReconnection=True, forceUnlock=True, progressBar=None):
    '''
    Regenerate the missing targets of the blendShape node
    TODO: verify that an inputTargetGroupIndexes is valid (indexes exists on inputTargetItem)
    '''
    regeneratedTargets = []
    if cmds.objExists(blendShapeNode) and cmds.nodeType(blendShapeNode) == 'blendShape':
        # List all the aliasAttrs
        #
        # Save all the input connections on the weight of the blendShape
        #
        savedPlugs = attributeLib.savePlugConnections('{0}.weight'.format(blendShapeNode), side=2)
        aliasAttrs = getBlendShapeAliasAttrs(blendShapeNode)
        lockedAliasPlugs = []
        initialWeights = []
        for alias in aliasAttrs:
            aliasPlug = '{0}.{1}'.format(blendShapeNode, alias)
            if forceUnlock:
                if cmds.getAttr(aliasPlug, lock=True) and not cmds.referenceQuery(blendShapeNode, isNodeReferenced=True) and not cmds.lockNode(blendShapeNode, query=True)[0]:
                    cmds.setAttr(aliasPlug, lock=False)
                    lockedAliasPlugs.append(aliasPlug)
            initialWeights.append(cmds.getAttr(aliasPlug))
            try:
                cmds.setAttr(aliasPlug, .0)
            except:
                cmds.warning('[regenerateBlendShapeTargets] plug {0} is not settable'.format(aliasPlug))

        inputTargetPlug = '{0}.inputTarget'.format(blendShapeNode)
        inputTargetIndexes = cmds.getAttr(inputTargetPlug, multiIndices=True) or []
        deformedGeometries = cmds.blendShape(blendShapeNode, query=True, geometry=True)
        for inputTargetIndex in inputTargetIndexes:
            # retreive the name of the input geometry
            #
            outputGeometryShape = deformedGeometries[inputTargetIndex]
            # Mute all the deformers envelope excluding the blendShape node
            #
            dgLib.setDeformersChainEnvelop(outputGeometryShape, .0, excludeList=[blendShapeNode])
            outputGeometryTransform = dagLib.getFirstTransform(outputGeometryShape)
            storeGroup = ''
            if not cmds.objExists(storeGroup):
                storeGroupName = 'TARGETS_{0}'.format(
                    nameLib.NameParser(outputGeometryTransform).getBaseName())
            inputTargetGroupPlug = '{0}.inputTarget[{1}].inputTargetGroup'.format(blendShapeNode, inputTargetIndex)
            inputTargetGroupIndexes = cmds.getAttr(inputTargetGroupPlug, multiIndices=True) or []
            for inputTargetGroupIndex in inputTargetGroupIndexes:
                inputTargetItemPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].inputTargetItem'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex)
                inputTargetItemIndexes = cmds.getAttr(inputTargetItemPlug, multiIndices=True) or []
                for inputTargetItemIndex in inputTargetItemIndexes:
                    weight = (inputTargetItemIndex - 5000) / 1000.0
                    inputGeomTargetplug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].inputTargetItem[{3}].inputGeomTarget'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex)
                    inputGeomTarget = cmds.connectionInfo(inputGeomTargetplug, sfd=True)
                    if cmds.objExists(inputGeomTarget) and not forceRegeneration:
                        continue
                    else:
                        if not cmds.objExists(storeGroup):
                            storeGroup = cmds.createNode('transform', name=storeGroupName)

                    alias = getAliasAttrFromWeightAttr(blendShapeNode, 'weight[{0}]'.format(inputTargetGroupIndex))
                    if not cmds.getAttr('{0}.{1}'.format(blendShapeNode, alias), se=True):
                        continue
                    cmds.setAttr('{0}.{1}'.format(blendShapeNode, alias), weight)
                    regeneratedTarget = cmds.duplicate(outputGeometryShape, returnRootsOnly=True)[0]
                    cmds.setAttr('{0}.{1}'.format(blendShapeNode, alias), .0)
                    dagLib.cleanShapeOrig(regeneratedTarget, fix=True)
                    regeneratedTarget = cmds.rename(regeneratedTarget, (alias + '_' + str(int(weight * 100))))
                    regeneratedTargetShape = dagLib.getFirstShape(regeneratedTarget)
                    if forceReconnection:
                        cmds.connectAttr('{0}.worldMesh'.format(regeneratedTargetShape), inputGeomTargetplug, force=True)
                    regeneratedTarget = cmds.parent(regeneratedTarget, storeGroup)[0]
                    regeneratedTargets.append(regeneratedTarget)
            # Restore all the deformers envelope excluding the blendShape node
            #
            dgLib.setDeformersChainEnvelop(outputGeometryShape, 1.0, excludeList=[blendShapeNode])
            if cmds.objExists(storeGroup):
                cmds.hide(storeGroup)
        # Restore the initial weights
        #
        for i, alias in enumerate(aliasAttrs):
            aliasPlug = '{0}.{1}'.format(blendShapeNode, alias)
            try:
                if cmds.getAttr(aliasPlug, se=True):
                    cmds.setAttr(aliasPlug, initialWeights[i])
            except:
                pass
        # Restore the initial connections
        #
        attributeLib.restoreConnections(savedPlugs)
        # Restore the locks
        #
        if forceUnlock:
            for lockedAliasPlug in lockedAliasPlugs:
                cmds.setAttr(lockedAliasPlug, lock=True)
    else:
        raise ValueError('[regenerateBlendShapeTargets] Invalid node supplied {0}'.format(blendShapeNode))

    return regeneratedTargets


def doExtractShapeXYZ():
    '''
    '''
    currentSelection = cmds.ls(sl=True)
    if not (len(currentSelection) == 2):
        cmds.error('[doExtractShapeXYZ] Select The base shape then shape to extract')

    return extractShapeXYZ(currentSelection[0], currentSelection[1])


def extractShapeXYZ(base, shape, progressBar=None):
    '''
    Extract x y and z composante of a shape, based on the base shape
    '''
    if not cmds.objExists(base) or not cmds.objExists(shape):
        cmds.error('[extractShapeXYZ] The base shape or the shape does not exist')

    baseShapeControlPoints = cmds.ls('{0}.cp[*]'.format(base), fl=True)
    shapeControlPoints = cmds.ls('{0}.cp[*]'.format(shape), fl=True)

    ex = cmds.duplicate(base, rr=True)[0]
    dagLib.cleanShapeOrig(ex, fix=True)
    ey = cmds.duplicate(base, rr=True)[0]
    dagLib.cleanShapeOrig(ey, fix=True)
    ez = cmds.duplicate(base, rr=True)[0]
    dagLib.cleanShapeOrig(ez, fix=True)

    if isinstance(progressBar, QProgressBar):
        progressBar.setMinimum(0)
        progressBar.setMaximum(len(baseShapeControlPoints))
        progressBar.setVisible(True)

    for i in xrange(len(baseShapeControlPoints)):
        posBaseShape = cmds.xform(baseShapeControlPoints[i], query=True, os=True, a=True, t=True)
        posShape = cmds.xform(shapeControlPoints[i], query=True, os=True, a=True, t=True)

        cmds.xform(('{0}.cp[{1}]'.format(ex, i)), t=[posShape[0], posBaseShape[1], posBaseShape[2]])
        cmds.xform(('{0}.cp[{1}]'.format(ey, i)), t=[posBaseShape[0], posShape[1], posBaseShape[2]])
        cmds.xform(('{0}.cp[{1}]'.format(ez, i)), t=[posBaseShape[0], posBaseShape[1], posShape[2]])

        if isinstance(progressBar, QProgressBar):
            progressBar.setValue(i)

    if isinstance(progressBar, QProgressBar):
        progressBar.reset()
        progressBar.setVisible(False)

    ex = cmds.rename(ex, ('{0}_X'.format(shape)))
    ey = cmds.rename(ey, ('{0}_Y'.format(shape)))
    ez = cmds.rename(ez, ('{0}_Z'.format(shape)))

    return (ex, ey, ez)


def mirrorShape(shape, mirrorMap, axe='-x', createNewObject=False, newName='', flip=False, progressBar=None):
    '''
    '''
    newTransform = None
    if not cmds.objExists(shape):
        cmds.error('[mirrorShape] The shape does not exist')

    validAxes = {'-x': [-1, 1, 1], '+x': [-1, 1, 1], '-y': [1, -1, 1], '+y': [1, -1, 1], '-z': [1, 1, -1], '+z': [1, 1, -1]}
    if axe not in validAxes:
        raise RuntimeError('[mirrorShape]')

    if not len(mirrorMap):
        cmds.error('[mirrorShape] The mirror map has not been initialized')

    newShape = ''
    if createNewObject:
        transform = ''
        if dagLib.isAShape(shape):  # A shape has been supplied
            transform = dagLib.getFirstTransform(shape)
        else:
            transform = shape  # A transform has been supplied

        newTransform = cmds.duplicate(transform, returnRootsOnly=True, name=newName)[0]
        dagLib.cleanShapeOrig(newTransform, fix=True)
        newShape = dagLib.getFirstShape(newTransform)

    count = len(mirrorMap)

    if isinstance(progressBar, QProgressBar):
        progressBar.setMinimum(0)
        progressBar.setMaximum(count)
        progressBar.setVisible(True)

    iteration = 0

    for index in mirrorMap:
        if not createNewObject:
            controlPointSource = '{0}.cp[{1}]'.format(shape, index)
            controlPointDest = '{0}.cp[{1}]'.format(shape, mirrorMap[index])
        else:
            controlPointSource = '{0}.cp[{1}]'.format(newShape, index)
            controlPointDest = '{0}.cp[{1}]'.format(newShape, mirrorMap[index])

        posSource = cmds.xform(controlPointSource, query=True, t=True, os=True)
        if axe == '-x' or axe == '+x':
            if not flip:
                cmds.xform(controlPointDest, t=[(posSource[0] * -1), posSource[1], posSource[2]], os=True)
            else:
                posDest = cmds.xform(controlPointDest, query=True, t=True, os=True)

                cmds.xform(controlPointSource, t=[(posDest[0] * -1), posDest[1], posDest[2]], os=True)
                cmds.xform(controlPointDest, t=[(posSource[0] * -1), posSource[1], posSource[2]], os=True)
        elif axe == '-y' or axe == '+y':
            if not flip:
                cmds.xform(controlPointDest, t=[posSource[0], (posSource[1] * -1), posSource[2]], os=True)
            else:
                posDest = cmds.xform(controlPointDest, query=True, t=True, os=True)

                cmds.xform(controlPointSource, t=[posDest[0], (posDest[1] * -1), posDest[2]], os=True)
                cmds.xform(controlPointDest, t=[posSource[0], (posSource[1] * -1), posSource[2]], os=True)
        elif axe == '-z' or axe == '+z':
            if not flip:
                cmds.xform(controlPointDest, t=[posSource[0], posSource[1], (posSource[2] * -1)], os=True)
            else:
                posDest = cmds.xform(controlPointDest, query=True, t=True, os=True)

                cmds.xform(controlPointSource, t=[posDest[0], posDest[1], (posDest[2] * -1)], os=True)
                cmds.xform(controlPointDest, t=[posSource[0], posSource[1], (posSource[2] * -1)], os=True)

        iteration += 1
        if isinstance(progressBar, QProgressBar):
            progressBar.setValue(iteration)

    if isinstance(progressBar, QProgressBar):
        progressBar.reset()
        progressBar.setVisible(False)

    return newTransform


def getMovedPoints(baseShape, otherShape, tolerance=.001):
    '''
    '''
    movedPointIndexes = []
    if cmds.objExists(baseShape):
        if dagLib.isATransform(baseShape):
            baseShape = dagLib.getFirstShape(baseShape)
            if not dagLib.isAShape(baseShape):
                cmds.error('[getMovedPoints] Unable to retreive shape from node {0}'.format(baseShape))
    else:
        cmds.error('[getMovedPoints] Node {0} does not exist'.format(baseShape))

    if cmds.objExists(otherShape):
        if dagLib.isATransform(otherShape):
            otherShape = dagLib.getFirstShape(otherShape)
            if not dagLib.isAShape(otherShape):
                cmds.error('[getMovedPoints] Unable to retreive shape from node {0}'.format(otherShape))
    else:
        cmds.error('[getMovedPoints] Node {0} does not exist'.format(otherShape))

    baseShapeControlPoints = cmds.ls('{0}.cp[*]'.format(baseShape), fl=True)
    otherShapeControlPoints = cmds.ls('{0}.cp[*]'.format(otherShape), fl=True)

    if len(baseShapeControlPoints) != len(otherShapeControlPoints):
        cmds.error('[getMovedPoints] Object {0} and object {1} does not have the same number of controlPoints'.format(baseShape, otherShape))

    for i, point in enumerate(baseShapeControlPoints):
        pointOther = otherShapeControlPoints[i]

        posBase = cmds.pointPosition(point, local=True)
        posOther = cmds.pointPosition(pointOther, local=True)

        vectorBase = om.MVector(posBase)
        vectorOther = om.MVector(posOther)

        if not vectorOther.isEquivalent(vectorBase, tolerance):
            movedPointIndexes.append(i)

    return movedPointIndexes


def buildControlPointSelection(baseShape, controlPointsIndexes):
    '''
    '''
    pointSelection = []
    if cmds.objExists(baseShape):
        if dagLib.isATransform(baseShape):
            baseShape = dagLib.getFirstShape(baseShape)
            if not dagLib.isAShape(baseShape):
                cmds.error('[buildControlPointSelection] Unable to retreive shape from node {0}'.format(baseShape))
    else:
        cmds.error('[buildControlPointSelection] Node {0} does not exist'.format(baseShape))

    if not isinstance(controlPointsIndexes, (tuple, list)):
        cmds.error('[buildControlPointSelection] Invalid control points indexes supplied')

    for idx in controlPointsIndexes:
        pointSelection.append(('{0}.cp[{1}]'.format(baseShape, idx)))

    return pointSelection


def addBlendShapeTargets(blendShapeNode, inputTargetIndex, target, inputTargetGroupIndex=None, inbetween=False, inbetweenWeight=1.0, topologyCheck=True):
    '''
    Add a blendShape or an inbetween to a blendShape node
    '''
    index = -1
    if cmds.objExists(blendShapeNode) and cmds.objectType(blendShapeNode, isType='blendShape'):
        geometry = cmds.blendShape(blendShapeNode, query=True, geometry=True) or []
        if dagLib.getFirstShape(target) in geometry:
            cmds.error('[addBlendShapeTargets] The target {0} is an object deformed by blendShape {1}'.format(target, blendShapeNode))

        geometryIndices = cmds.blendShape(blendShapeNode, query=True, geometryIndices=True)
        if inputTargetIndex in geometryIndices:
            baseObject = geometry[geometryIndices.index(inputTargetIndex)]
            if not inbetween:
                inputTargetGroupIndex = attributeLib.getMultiFirstAvailableIndex(blendShapeNode, 'inputTarget[{0}].inputTargetGroup'.format(inputTargetIndex))
                cmds.blendShape(blendShapeNode, edit=True, target=(baseObject, inputTargetGroupIndex, target, 1.0), topologyCheck=topologyCheck)
            else:
                inputTargetGroupIndexes = cmds.getAttr('{0}.inputTarget[{1}].inputTargetGroup'.format(blendShapeNode, inputTargetIndex), multiIndices=True)
                if inputTargetGroupIndex in inputTargetGroupIndexes:
                    cmds.blendShape(blendShapeNode, edit=True, inBetween=True, target=(baseObject, inputTargetGroupIndex, target, inbetweenWeight), topologyCheck=topologyCheck)
                else:
                    raise RuntimeError('[addBlendShapeTargets] Invalid value for "inputTargetGroupIndexes": {0}'.format(inputTargetGroupIndex))

            index = inputTargetGroupIndex
            plug = '{0}.weight[{1}]'.format(blendShapeNode, inputTargetGroupIndex)
            if not cmds.aliasAttr(plug, query=True):
                alias = nameLib.shortName(target)
                try:
                    cmds.aliasAttr(alias, plug)
                except:
                    pass
        else:
            raise RuntimeError('[addBlendShapeTargets] Invalid value for "inputTargetIndex": {0}'.format(inputTargetIndex))

    return index


def removeBlendShapeTarget(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex):
    '''
    Remove a target from a blendShapeNode
    '''
    if cmds.objExists(blendShapeNode) and cmds.objectType(blendShapeNode, isType='blendShape'):
        geometry = cmds.blendShape(blendShapeNode, query=True, geometry=True)
        geometryIndices = cmds.blendShape(blendShapeNode, query=True, geometryIndices=True)
        if inputTargetIndex in geometryIndices:
            baseObject = geometry[geometryIndices.index(inputTargetIndex)]
            if not isBlendShapeInputTargetItemConnected(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex):
                regenerateBlendShapeTarget(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex)

            target = getBlendShapeInputTargetItem(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex)
            cmds.blendShape(blendShapeNode, edit=True, remove=True, target=(baseObject, inputTargetGroupIndex, target, 1.0))


def swapBlendShapeTargets(sourceBlendShapeNode, sourceInputTargetIndex, sourceInputTargetGroupIndex, sourceInputTargetItemIndex,
                          destBlendShapeNode, destInputTargetIndex, destInputTargetGroupIndex, destInputTargetItemIndex,
                          topologyCheck=True):
    '''
    '''
    if not cmds.objExists(sourceBlendShapeNode) or not cmds.objExists(destBlendShapeNode):
        raise RuntimeError('[swapBlendShapeTargets] Source or destination blendShape does not exist')

    try:
        sourceInputGeomTargetPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].inputTargetItem[{3}].inputGeomTarget'.format(sourceBlendShapeNode, sourceInputTargetIndex, sourceInputTargetGroupIndex, sourceInputTargetItemIndex)
        destInputGeomTargetPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].inputTargetItem[{3}].inputGeomTarget'.format(destBlendShapeNode, destInputTargetIndex, destInputTargetGroupIndex, destInputTargetItemIndex)
        if cmds.objExists(sourceInputGeomTargetPlug) and cmds.objExists(destInputGeomTargetPlug):
            sourceTargetPlug = cmds.connectionInfo(sourceInputGeomTargetPlug, sfd=True)
            if not cmds.objExists(sourceTargetPlug):
                regenerateBlendShapeTarget(sourceBlendShapeNode, sourceInputTargetIndex, sourceInputTargetGroupIndex, sourceInputTargetItemIndex)
                sourceTargetPlug = cmds.connectionInfo(sourceInputGeomTargetPlug, sfd=True)

            destTargetPlug = cmds.connectionInfo(destInputGeomTargetPlug, sfd=True)
            if not cmds.objExists(destTargetPlug):
                regenerateBlendShapeTarget(destBlendShapeNode, destInputTargetIndex, destInputTargetGroupIndex, destInputTargetItemIndex)
                destTargetPlug = cmds.connectionInfo(destInputGeomTargetPlug, sfd=True)

            if cmds.objExists(sourceTargetPlug) and cmds.objExists(destTargetPlug):
                if topologyCheck:
                    sourceTargetShape = attributeLib.nodeFromPlug(sourceTargetPlug)
                    destTargetShape = attributeLib.nodeFromPlug(destTargetPlug)
                    if dagLib.isAMesh(sourceTargetShape) and dagLib.isAMesh(destTargetShape):
                        vtxCount = cmds.polyEvaluate(sourceTargetShape, vertex=True)
                        if vtxCount != cmds.polyEvaluate(destTargetShape, vertex=True):
                            cmds.error('[swapBlendShapeTargets] Topology on {0} and {1} are different'.format(sourceTargetShape, destTargetShape))
                    else:
                        cmds.error('[swapBlendShapeTargets] The object {0} and {1} are not meshes'.format(sourceTargetShape, destTargetShape))

                cmds.disconnectAttr(sourceTargetPlug, sourceInputGeomTargetPlug)
                cmds.disconnectAttr(destTargetPlug, destInputGeomTargetPlug)

                cmds.connectAttr(sourceTargetPlug, destInputGeomTargetPlug, force=True)
                cmds.connectAttr(destTargetPlug, sourceInputGeomTargetPlug, force=True)
            else:
                cmds.error('[swapBlendShapeTargets] Unable to retreive input target from plug {0} and/or plug {☻1}'.format(sourceTargetPlug, destTargetPlug))
    except:
        raise


def replaceBlendShapeTarget(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex,
                            newTarget,
                            topologyCheck=True):
    '''
    '''
    if not cmds.objExists(blendShapeNode):
        raise RuntimeError('[replaceswapBlendShapeTargets] blendShape node {0} does not exist'.format(blendShapeNode))

    if not cmds.objExists(newTarget):
        raise RuntimeError('[replaceswapBlendShapeTargets] New target node {0} does not exist'.format(newTarget))

    newTargetShape = dagLib.getFirstShape(newTarget)
    if not dagLib.isAMesh(newTargetShape):
        raise RuntimeError('[replaceswapBlendShapeTargets] New target node {0} is not a mesh'.format(newTarget))

    try:
        inputGeomTargetPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].inputTargetItem[{3}].inputGeomTarget'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex)
        if cmds.objExists(inputGeomTargetPlug):
            targetPlug = cmds.connectionInfo(inputGeomTargetPlug, sfd=True)
            if not cmds.objExists(targetPlug):
                regenerateBlendShapeTarget(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex)
                targetPlug = cmds.connectionInfo(inputGeomTargetPlug, sfd=True)
            if cmds.objExists(targetPlug):
                if topologyCheck:
                    targetShape = attributeLib.nodeFromPlug(targetPlug)
                    if dagLib.isAMesh(targetShape):
                        vtxCount = cmds.polyEvaluate(targetShape, vertex=True)
                        if vtxCount != cmds.polyEvaluate(targetShape, vertex=True):
                            cmds.error('[replaceBlendShapeTarget] Topology on {0} and {1} are different'.format(targetShape, newTargetShape))
                    else:
                        cmds.error('[replaceBlendShapeTarget] The object {0} and {1} are not meshes'.format(targetShape, newTargetShape))

                cmds.disconnectAttr(targetPlug, inputGeomTargetPlug)
            else:
                cmds.error('[replaceBlendShapeTarget] Unable to retreive input target from plug {0}'.format(inputGeomTargetPlug))

        cmds.connectAttr('{0}.worldMesh'.format(newTargetShape), inputGeomTargetPlug, force=True)

    except:
        raise


def moveBlendShapeTargetIndex(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, currentInputTargetItemIndex, newInputTargetItemIndex):
    '''
    TODO:
    move the index (so the weight) of a target
    '''
    oldPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].inputTargetItem[{3}].inputGeomTarget'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, currentInputTargetItemIndex)
    if not attributeLib.isMultiIndexExists(oldPlug):
        cmds.error('[moveBlendShapeTargetIndex] Index {0} not present'.format(currentInputTargetItemIndex))

    if not isBlendShapeInputTargetItemConnected(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, currentInputTargetItemIndex):
        regenerateBlendShapeTarget(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, currentInputTargetItemIndex)

    target = getBlendShapeInputTargetItem(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, currentInputTargetItemIndex)
    oldWeight = float((currentInputTargetItemIndex - 5000) / 1000.0)
    # removeBlendShapeTarget(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, currentInputTargetItemIndex)

    newPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].inputTargetItem[{3}].inputGeomTarget'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, newInputTargetItemIndex)
    newWeight = float((newInputTargetItemIndex - 5000) / 1000.0)

    if oldWeight == newWeight:
        return
    elif attributeLib.isMultiIndexExists(oldPlug) and attributeLib.isMultiIndexExists(newPlug):
        swapBlendShapeTargets(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, currentInputTargetItemIndex, blendShapeNode, inputTargetIndex, inputTargetGroupIndex, newInputTargetItemIndex, topologyCheck=True)
    else:
        addBlendShapeTargets(blendShapeNode, inputTargetIndex, target, inputTargetGroupIndex, inbetween=True, inbetweenWeight=newWeight, topologyCheck=True)
        # removeBlendShapeTarget(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, currentInputTargetItemIndex)
        inputTargetItemPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].inputTargetItem[{3}]'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, currentInputTargetItemIndex)
        outputTargetPlug = cmds.connectionInfo(oldPlug, sfd=True)
        if cmds.objExists(outputTargetPlug):
            cmds.disconnectAttr(outputTargetPlug, oldPlug)
            cmds.removeMultiInstance(inputTargetItemPlug, b=True)

# ==============================================================================
#     if attributeLib.isMultiIndexExists(newPlug):
#         if not isBlendShapeInputTargetItemConnected(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, newInputTargetItemIndex):
#             regenerateBlendShapeTarget(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, newInputTargetItemIndex)
#
#         otherTarget = getBlendShapeInputTargetItem(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, newInputTargetItemIndex)
#         removeBlendShapeTarget(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, newInputTargetItemIndex)
#         addBlendShapeTargets(blendShapeNode, inputTargetIndex, target, inputTargetGroupIndex, inbetween=True, inbetweenWeight=newWeight, topologyCheck=True)
#         addBlendShapeTargets(blendShapeNode, inputTargetIndex, otherTarget, inputTargetGroupIndex, inbetween=True, inbetweenWeight=oldWeight, topologyCheck=True)
#     else:
#         removeBlendShapeTarget(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, currentInputTargetItemIndex)
#         addBlendShapeTargets(blendShapeNode, inputTargetIndex, target, inputTargetGroupIndex, inbetween=True, inbetweenWeight=newWeight, topologyCheck=True)
# ==============================================================================


def setBlendShapeTargetWeights(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, weights, progressBar=None):
    '''
    Set the blendShape weights
    '''
    if cmds.objExists(blendShapeNode) and isinstance(weights, list):
        if cmds.objectType(blendShapeNode, isAType='blendShape'):
            geometry = cmds.blendShape(blendShapeNode, query=True, geometry=True)
            geometryIndices = cmds.blendShape(blendShapeNode, query=True, geometryIndices=True)
            if inputTargetIndex in geometryIndices:
                deformObject = geometry[inputTargetIndex]
                # Retreive the controlPoints count
                #
                controlPoints = cmds.ls('{0}.controlPoints[*]'.format(deformObject), fl=True)
                cpCount = len(controlPoints)
                if len(weights) < cpCount:
                    weights.extend([w - w for w in xrange(cpCount - len(weights))])

                inputTargetGroupIndexes = cmds.getAttr('{0}.inputTarget[{1}].inputTargetGroup'.format(blendShapeNode, inputTargetIndex), multiIndices=True)
                if inputTargetGroupIndex in inputTargetGroupIndexes:
                    if isinstance(progressBar, QProgressBar):
                        progressBar.setMinimum(0)
                        progressBar.setMaximum(cpCount)
                        progressBar.setVisible(True)
                    count = 0

                    for i in xrange(cpCount):
                        weightsPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].targetWeights[{3}]'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, i)
                        cmds.setAttr(weightsPlug, weights[i])
                        count += 1
                        if isinstance(progressBar, QProgressBar):
                            progressBar.setValue(count)

                    if isinstance(progressBar, QProgressBar):
                        progressBar.reset()
                        progressBar.setVisible(False)

                else:
                    raise RuntimeError('[setBlendShapeTargetWeights] Invalid value for "inputTargetGroupIndexes": {0}'.format(inputTargetGroupIndex))
            else:
                raise RuntimeError('[setBlendShapeTargetWeights] Invalid value for "inputTargetIndex": {0}'.format(inputTargetIndex))
        else:
            raise ValueError('[setBlendShapeTargetWeights] The node {0} is not a blendShape'.format(blendShapeNode))
    else:
        raise ValueError('[setBlendShapeTargetWeights] At least one of the supplied objects does not exist or the supplied parameter for weights is invalid')


def pruneBlendShapeTargetWeights(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, pruneBelow=0.01, progressBar=None):
    '''
    Prune the blendShape weights
    '''
    prunedComponents = []
    if cmds.objExists(blendShapeNode):
        if cmds.objectType(blendShapeNode, isAType='blendShape'):
            geometry = cmds.blendShape(blendShapeNode, query=True, geometry=True)
            geometryIndices = cmds.blendShape(blendShapeNode, query=True, geometryIndices=True)
            if inputTargetIndex in geometryIndices:
                deformObject = geometry[inputTargetIndex]
                # Retreive the controlPoints count
                #
                controlPoints = cmds.ls('{0}.controlPoints[*]'.format(deformObject), fl=True)
                cpCount = len(controlPoints)
                inputTargetGroupIndexes = cmds.getAttr('{0}.inputTarget[{1}].inputTargetGroup'.format(blendShapeNode, inputTargetIndex), multiIndices=True)
                if inputTargetGroupIndex in inputTargetGroupIndexes:
                    if isinstance(progressBar, QProgressBar):
                        progressBar.setMinimum(0)
                        progressBar.setMaximum(cpCount)
                        progressBar.setVisible(True)
                    count = 0

                    for i in xrange(cpCount):
                        weightsPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].targetWeights[{3}]'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, i)
                        weight = cmds.getAttr(weightsPlug)
                        if weight <= pruneBelow:
                            weight = .0
                            cmds.setAttr(weightsPlug, weight)
                            prunedComponents.append(controlPoints[i])

                        count += 1
                        if isinstance(progressBar, QProgressBar):
                            progressBar.setValue(count)

                    if isinstance(progressBar, QProgressBar):
                        progressBar.reset()
                        progressBar.setVisible(False)

                else:
                    raise RuntimeError('[getBlendShapeTargetWeights] Invalid value for "inputTargetGroupIndexes": {0}'.format(inputTargetGroupIndex))
            else:
                raise RuntimeError('[getBlendShapeTargetWeights] Invalid value for "inputTargetIndex": {0}'.format(inputTargetIndex))
        else:
            raise ValueError('[getBlendShapeTargetWeights] The node {0} is not a blendShape'.format(blendShapeNode))
    else:
        raise ValueError('[getBlendShapeTargetWeights] At least one of the supplied objects does not exist or the supplied parameter for weights is invalid')

    return prunedComponents


def getBlendShapeTargetWeights(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, progressBar=None):
    '''
    Get the blendShape weights
    '''
    weights = []
    if cmds.objExists(blendShapeNode) and isinstance(weights, list):
        if cmds.objectType(blendShapeNode, isAType='blendShape'):
            geometry = cmds.blendShape(blendShapeNode, query=True, geometry=True)
            geometryIndices = cmds.blendShape(blendShapeNode, query=True, geometryIndices=True)
            if inputTargetIndex in geometryIndices:
                deformObject = geometry[inputTargetIndex]
                # Retreive the controlPoints count
                #
                controlPoints = cmds.ls('{0}.controlPoints[*]'.format(deformObject), fl=True)
                cpCount = len(controlPoints)
                inputTargetGroupIndexes = cmds.getAttr('{0}.inputTarget[{1}].inputTargetGroup'.format(blendShapeNode, inputTargetIndex), multiIndices=True)
                if inputTargetGroupIndex in inputTargetGroupIndexes:
                    if isinstance(progressBar, QProgressBar):
                        progressBar.setMinimum(0)
                        progressBar.setMaximum(cpCount)
                        progressBar.setVisible(True)
                    count = 0

                    for i in xrange(cpCount):
                        weightsPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].targetWeights[{3}]'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, i)
                        weight = cmds.getAttr(weightsPlug)
                        weights.append(weight)

                        count += 1
                        if isinstance(progressBar, QProgressBar):
                            progressBar.setValue(count)

                    if isinstance(progressBar, QProgressBar):
                        progressBar.reset()
                        progressBar.setVisible(False)
                else:
                    raise RuntimeError('[getBlendShapeTargetWeights] Invalid value for "inputTargetGroupIndexes": {0}'.format(inputTargetGroupIndex))
            else:
                raise RuntimeError('[getBlendShapeTargetWeights] Invalid value for "inputTargetIndex": {0}'.format(inputTargetIndex))
        else:
            raise ValueError('[getBlendShapeTargetWeights] The node {0} is not a blendShape'.format(blendShapeNode))
    else:
        raise ValueError('[getBlendShapeTargetWeights] At least one of the supplied objects does not exist or the supplied parameter for weights is invalid')

    return weights


def copyBlendShapeTargetWeights(blendShapeNodeSource, inputTargetIndexSource, inputTargetGroupIndexSource, blendShapeNodeDestination, inputTargetIndexDestination, inputTargetGroupIndexDestination, axe='+x', mirror=False, flip=False, tolerance=0.001, progressBar=None):
    '''
    Copy the weigths between two targets
    '''
    weights = getBlendShapeTargetWeights(blendShapeNodeSource, inputTargetIndexSource, inputTargetGroupIndexSource, progressBar=progressBar)
    setBlendShapeTargetWeights(blendShapeNodeDestination, inputTargetIndexDestination, inputTargetGroupIndexDestination, weights, progressBar=progressBar)
    if mirror:
        mirrorBlendShapeTargetWeights(blendShapeNodeDestination, inputTargetIndexDestination, inputTargetGroupIndexDestination, axe=axe, flip=flip, tolerance=tolerance, mirrorMap=None, progressBar=progressBar)


def reverseBlendShapeTargetWeights(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, reRangeBefore=True, progressBar=None):
    '''
    Reverse the blendShape weights
    '''
    reversedWeights = []
    if cmds.objExists(blendShapeNode):
        if cmds.objectType(blendShapeNode, isAType='blendShape'):
            geometry = cmds.blendShape(blendShapeNode, query=True, geometry=True)
            geometryIndices = cmds.blendShape(blendShapeNode, query=True, geometryIndices=True)
            if inputTargetIndex in geometryIndices:
                deformObject = geometry[inputTargetIndex]
                # Retreive the controlPoints count
                #
                controlPoints = cmds.ls('{0}.controlPoints[*]'.format(deformObject), fl=True)
                cpCount = len(controlPoints)
                inputTargetGroupIndexes = cmds.getAttr('{0}.inputTarget[{1}].inputTargetGroup'.format(blendShapeNode, inputTargetIndex), multiIndices=True)
                if inputTargetGroupIndex in inputTargetGroupIndexes:
                    oldMin = 0.0
                    oldMax = 1.0
                    newMin = .0
                    newMax = 1.0
                    if reRangeBefore:
                        for i in xrange(cpCount):
                            weightsPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].targetWeights[{3}]'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, i)
                            weight = cmds.getAttr(weightsPlug)
                            if weight > oldMax:
                                oldMax = weight
                            elif weight < oldMin:
                                oldMin = weight

                    if isinstance(progressBar, QProgressBar):
                        progressBar.setMinimum(0)
                        progressBar.setMaximum(cpCount)
                        progressBar.setVisible(True)
                    count = 0

                    for i in xrange(cpCount):
                        weightsPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].targetWeights[{3}]'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, i)
                        weight = cmds.getAttr(weightsPlug)
                        if reRangeBefore:
                            newWeight = newMin + (((weight - oldMin) / (oldMax - oldMin)) * (newMax - newMin))
                            if newWeight != weight:
                                # print('Weight before and after: {0}/{1}'.format(weight, newWeight))
                                weight = newWeight

                        weight = 1.0 - weight
                        cmds.setAttr(weightsPlug, weight)
                        reversedWeights.append(weight)

                        count += 1
                        if isinstance(progressBar, QProgressBar):
                            progressBar.setValue(count)

                    if isinstance(progressBar, QProgressBar):
                        progressBar.reset()
                        progressBar.setVisible(False)
                else:
                    raise RuntimeError('[setBlendShapeTargetWeights] Invalid value for "inputTargetGroupIndexes": {0}'.format(inputTargetGroupIndex))
            else:
                raise RuntimeError('[setBlendShapeTargetWeights] Invalid value for "inputTargetIndex": {0}'.format(inputTargetIndex))
        else:
            raise ValueError('[setBlendShapeTargetWeights] The node {0} is not a blendShape'.format(blendShapeNode))
    else:
        raise ValueError('[setBlendShapeTargetWeights] At least one of the supplied objects does not exist or the supplied parameter for weights is invalid')

    return reversedWeights


def mirrorBlendShapeTargetWeights(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, axe='+x', flip=False, tolerance=0.001, mirrorMap=None, progressBar=None):
    '''
    '''
    validAxes = {'-x': [-1, 1, 1], '+x': [-1, 1, 1], '-y': [1, -1, 1], '+y': [1, -1, 1], '-z': [1, 1, -1], '+z': [1, 1, -1]}
    if axe not in validAxes:
        raise ValueError('[mirrorBlendShapeWeights] The supplied axe {0} is invalide, valid axes: {1}'.format(axe, validAxes.keys()))
        return False

    if cmds.objExists(blendShapeNode):
        if cmds.objectType(blendShapeNode, isAType='blendShape'):
            geometry = cmds.blendShape(blendShapeNode, query=True, geometry=True)
            geometryIndices = cmds.blendShape(blendShapeNode, query=True, geometryIndices=True)
            if inputTargetIndex in geometryIndices:
                shape = geometry[inputTargetIndex]
                inputTargetGroupIndexes = cmds.getAttr('{0}.inputTarget[{1}].inputTargetGroup'.format(blendShapeNode, inputTargetIndex), multiIndices=True)
                if inputTargetGroupIndex in inputTargetGroupIndexes:
                    if mirrorMap is None or not isinstance(mirrorMap, dict):
                        dgLib.setDeformersChainEnvelop(shape, .0, excludeList=None)
                        mirrorMap = meshLib.buildMirrorMap(shape, axe=axe, tolerance=tolerance, progressBar=progressBar)
                        dgLib.setDeformersChainEnvelop(shape, 1.0, excludeList=None)
                    elif isinstance(mirrorMap, dict) and not len(mirrorMap):
                        dgLib.setDeformersChainEnvelop(shape, .0, excludeList=None)
                        mirrorMap = meshLib.buildMirrorMap(shape, axe=axe, tolerance=tolerance, progressBar=progressBar)
                        dgLib.setDeformersChainEnvelop(shape, 1.0, excludeList=None)

                    if isinstance(progressBar, QProgressBar):
                        progressBar.setMinimum(0)
                        progressBar.setMaximum(len(mirrorMap))
                        progressBar.setVisible(True)
                    count = 0
                    for index in mirrorMap:
                        sourceWeightsPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].targetWeights[{3}]'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, index)
                        destWeightsPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].targetWeights[{3}]'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, mirrorMap[index])
                        if not flip:
                            weight = cmds.getAttr(sourceWeightsPlug)
                            cmds.setAttr(destWeightsPlug, weight)
                        else:
                            weightSource = cmds.getAttr(sourceWeightsPlug)
                            weightDest = cmds.getAttr(destWeightsPlug)
                            cmds.setAttr(destWeightsPlug, weightSource)
                            cmds.setAttr(sourceWeightsPlug, weightDest)

                        count += 1
                        if isinstance(progressBar, QProgressBar):
                            progressBar.setValue(count)

                    if isinstance(progressBar, QProgressBar):
                        progressBar.reset()
                        progressBar.setVisible(False)
                else:
                    raise RuntimeError('[mirrorBlendShapeWeights] Invalid value for "inputTargetGroupIndexes": {0}'.format(inputTargetGroupIndex))
            else:
                raise RuntimeError('[mirrorBlendShapeWeights] Invalid value for "inputTargetIndex": {0}'.format(inputTargetIndex))
        else:
            raise ValueError('[mirrorBlendShapeWeights] The node {0} is not a blendShape'.format(blendShapeNode))
    else:
        raise ValueError('[mirrorBlendShapeWeights] At least one of the supplied objects does not exist or the supplied parameter for weights is invalid')

    return True

# Use examples
# ===============================================================================
# import blendShapeLib
# # Normalization of the eyebrows's blendShape
# #
# blendShapeNodes = ['blend_eyebrow_Int_L', 'blend_eyebrow_Mid_L', 'blend_eyebrow_Ext_L', 'blend_eyebrow_Int_R', 'blend_eyebrow_Mid_R', 'blend_eyebrow_Ext_R']
# inputTargetIndexes = [0, 0, 0, 0, 0, 0]
# inputTargetGroupIndexes = [0, 0, 0, 0, 0, 0]
# norm = 1.0
# normBelow = True
# normAbove = True
# blendShapeLib.normalizeBlendShapesTargetWeights(blendShapeNodes, inputTargetIndexes, inputTargetGroupIndexes, norm, normBelow, normAbove)
#
# # Normalization of the head L/R blendShape
# #
# blendShapeNodes = ['blend_mouth_R', 'blend_mouth_L']
# inputTargetIndexes = [0, 0]
# inputTargetGroupIndexes = [0, 0]
# norm = 1.0
# normBelow = True
# normAbove = True
# blendShapeLib.normalizeBlendShapesTargetWeights(blendShapeNodes, inputTargetIndexes, inputTargetGroupIndexes, norm, normBelow, normAbove)
# ===============================================================================


def normalizeBlendShapesTargetWeights(blendShapeNodes, inputTargetIndexes, inputTargetGroupIndexes, norm=1.0, normBelow=False, normAbove=True, progressBar=None):
    '''
    Normalize blendShapes weights
    '''
    normalizedVertices = []
    if isinstance(blendShapeNodes, (list, tuple)) and isinstance(inputTargetIndexes, (list, tuple)) and isinstance(inputTargetGroupIndexes, (list, tuple))\
       and (len(blendShapeNodes) == len(inputTargetIndexes) and len(blendShapeNodes) == len(inputTargetGroupIndexes)):
        blendShapeWeights = []
        cpCount = 0

        if isinstance(progressBar, QProgressBar):
            progressBar.setMinimum(0)
            progressBar.setMaximum(len(blendShapeNodes))
            progressBar.setVisible(True)
            progressBar.setFormat('Retreiving the weights %p%')

        for i, blendShapeNode in enumerate(blendShapeNodes):
            if cmds.objExists(blendShapeNode):
                if cmds.objectType(blendShapeNode, isAType='blendShape'):
                    geometry = cmds.blendShape(blendShapeNode, query=True, geometry=True)
                    geometryIndices = cmds.blendShape(blendShapeNode, query=True, geometryIndices=True)
                    if inputTargetIndexes[i] in geometryIndices:
                        shape = geometry[inputTargetIndexes[i]]
                        # Retreive the controlPoints count
                        #
                        controlPoints = cmds.ls('{0}.controlPoints[*]'.format(shape), fl=True)
                        if i == 0:
                            cpCount = len(controlPoints)
                        elif len(controlPoints) != cpCount:
                            cmds.warning('[normalizeBlendShapeTargetWeights] the blendShape {0} deform a shape {1} with a different number of controlPoint than the first one, ignored')
                            continue

                        existingInputTargetGroupIndexes = cmds.getAttr('{0}.inputTarget[{1}].inputTargetGroup'.format(blendShapeNode, inputTargetIndexes[i]), multiIndices=True)
                        if inputTargetGroupIndexes[i] in existingInputTargetGroupIndexes:
                            weights = []
                            for j in xrange(cpCount):
                                weightsPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].targetWeights[{3}]'.format(blendShapeNode, inputTargetIndexes[i], inputTargetGroupIndexes[i], j)
                                weight = cmds.getAttr(weightsPlug)
                                weights.append(weight)
                            blendShapeWeights.append([blendShapeNode, inputTargetIndexes[i], inputTargetGroupIndexes[i], weights])
                        else:
                            raise RuntimeError('[normalizeBlendShapeTargetWeights] Invalid value for "inputTargetGroupIndexes": {0}'.format(inputTargetGroupIndexes[i]))
                    else:
                        raise RuntimeError('[normalizeBlendShapeTargetWeights] Invalid value for "inputTargetIndex": {0}'.format(inputTargetIndexes[i]))
                else:
                    raise ValueError('[normalizeBlendShapeTargetWeights] The node {0} is not a blendShape'.format(blendShapeNode))
            else:
                raise ValueError('[normalizeBlendShapeTargetWeights] At least one of the supplied objects {0} does not exist'.format(blendShapeNode))

            if isinstance(progressBar, QProgressBar):
                progressBar.setValue(i)

        if isinstance(progressBar, QProgressBar):
            progressBar.reset()
            progressBar.setVisible(False)

        # Now normalization of the collected weights
        #
        if isinstance(progressBar, QProgressBar):
            progressBar.setMinimum(0)
            progressBar.setMaximum(cpCount)
            progressBar.setVisible(True)
            progressBar.setFormat('Normalizing %p%')

        for i in xrange(cpCount):
            weightSum = 0
            for blendShapeWeight in blendShapeWeights:
                blendShapeNode = blendShapeWeight[0]
                inputTargetIndex = blendShapeWeight[1]
                inputTargetGroupIndex = blendShapeWeight[2]
                weight = blendShapeWeight[3][i]
                weightSum += weight
            normalized = []
            weightSum = round(weightSum, 4)
            if weightSum > 0:
                for blendShapeWeight in blendShapeWeights:
                    blendShapeNode = blendShapeWeight[0]
                    geometry = cmds.blendShape(blendShapeNode, query=True, geometry=True)
                    geom = geometry[inputTargetIndex]
                    inputTargetIndex = blendShapeWeight[1]
                    inputTargetGroupIndex = blendShapeWeight[2]
                    weight = blendShapeWeight[3][i]
                    normalizedWeight = weight
                    if weightSum > norm and normAbove:
                        normalizedWeight = weight * (norm / weightSum)
                        normalized.append('{0}.vtx[{1}]'.format(geom, i))
                    if weightSum < norm and normBelow:
                        normalizedWeight = weight * (norm / weightSum)
                        normalized.append('{0}.vtx[{1}]'.format(geom, i))

                    weightsPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].targetWeights[{3}]'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, i)
                    cmds.setAttr(weightsPlug, normalizedWeight)

            if normalized:
                normalizedVertices.append(normalized)

            if isinstance(progressBar, QProgressBar):
                progressBar.setValue(i)

        if isinstance(progressBar, QProgressBar):
            progressBar.reset()
            progressBar.setVisible(False)
    else:
        raise ValueError('[normalizeBlendShapeTargetWeights] At least one of the supplied objects does not exist or the supplied parameter for weights is invalid')

    return normalizedVertices


def selectBlendShapeTargetWeightedVertices(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, threshold=.0, reverse=False):
    '''
    Select the vertices with a weight >= threshold
    '''
    vertices = []
    if cmds.objExists(blendShapeNode):
        if cmds.objectType(blendShapeNode, isAType='blendShape'):
            geometry = cmds.blendShape(blendShapeNode, query=True, geometry=True)
            geometryIndices = cmds.blendShape(blendShapeNode, query=True, geometryIndices=True)
            if inputTargetIndex in geometryIndices:
                deformObject = geometry[inputTargetIndex]
                # Retreive the controlPoints count
                #
                controlPoints = cmds.ls('{0}.controlPoints[*]'.format(deformObject), fl=True)
                cpCount = len(controlPoints)
                inputTargetGroupIndexes = cmds.getAttr('{0}.inputTarget[{1}].inputTargetGroup'.format(blendShapeNode, inputTargetIndex), multiIndices=True)
                if inputTargetGroupIndex in inputTargetGroupIndexes:
                    for i in xrange(cpCount):
                        weightsPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].targetWeights[{3}]'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, i)
                        weight = cmds.getAttr(weightsPlug)
                        if not reverse:
                            if weight >= threshold:
                                vertices.append('{0}.vtx[{1}]'.format(deformObject, i))
                        else:
                            if weight <= threshold:
                                vertices.append('{0}.vtx[{1}]'.format(deformObject, i))
                else:
                    raise RuntimeError('[selectBlendShapeTargetWeightedVertices] Invalid value for "inputTargetGroupIndexes": {0}'.format(inputTargetGroupIndex))
            else:
                raise RuntimeError('[selectBlendShapeTargetWeightedVertices] Invalid value for "inputTargetIndex": {0}'.format(inputTargetIndex))
        else:
            raise ValueError('[selectBlendShapeTargetWeightedVertices] The node {0} is not a blendShape'.format(blendShapeNode))
    else:
        raise ValueError('[selectBlendShapeTargetWeightedVertices] At least one of the supplied objects does not exist or the supplied parameter for weights is invalid')

    if vertices:
        cmds.selectType(ocm=True, vertex=True)
        cmds.hilite(deformObject)
        cmds.select(vertices)
    return vertices


def cleanUpBlendShape(blendShapeNode, verbose=False):
    '''
    Not fully working, problem removing indexes from multi attributes
    '''
    if cmds.objectType(blendShapeNode, isAType='blendShape'):
        currentSelection = cmds.ls(sl=True)
        cmds.select(cl=True)
        # geometries = cmds.blendShape(blendShapeNode, query=True, geometry=True) or []
        geometryIndices = cmds.blendShape(blendShapeNode, query=True, geometryIndices=True) or []
        if not geometryIndices:
            inputTargetPlug = '{0}.inputTarget'.format(blendShapeNode)
            geometryIndices = cmds.getAttr(inputTargetPlug, multiIndices=True) or []
        if geometryIndices:
            # clean the inputTarget
            #
            inputTargetPlug = '{0}.inputTarget'.format(blendShapeNode)
            inputTargetIndexes = cmds.getAttr(inputTargetPlug, multiIndices=True) or []
            for inputTargetIndex in inputTargetIndexes:
                if inputTargetIndex not in geometryIndices:
                    inputTargetPlug = '{0}.inputTarget[{1}]'.format(blendShapeNode, inputTargetIndex)
                    cmds.removeMultiInstance(inputTargetPlug, b=True)
                    if verbose:
                        print('{0}: Removing inputTarget[{1}]'.format(blendShapeNode, inputTargetIndex))

            # clean the input
            #
            inputPlug = '{0}.input'.format(blendShapeNode)
            inputIndexes = cmds.getAttr(inputPlug, multiIndices=True) or []
            for inputIndex in inputIndexes:
                groupIdPlug = '{0}.input[{1}].groupId'.format(blendShapeNode, inputIndex)
                groupId = cmds.connectionInfo(groupIdPlug, sfd=True)
                if not cmds.objExists(groupId):  # This shape is not deformed by the blendShape
                    inputPlug = '{0}.input[{1}]'.format(blendShapeNode, inputIndex)
                    outputPlug = '{0}.outputGeometry[{1}]'.format(blendShapeNode, inputIndex)
                    deformedShapes = cmds.ls(
                        dgLib.getPrunedTypedConnected('mesh', outputPlug, False, False, True, '', -1, False), ni=True) or []
                    if deformedShapes:
                        deformedShape = deformedShapes[0]
                        # Tip to remove a deformer from the channelBox history if this one doesnt deform the shape anymore
                        # Use reorderDeformer, if the deformer does not deform the shape, it will be automatically clean-up from the history by Maya
                        #
                        history = cmds.listHistory(deformedShape)
                        allDeformers = filter(dgLib.isDeformer, history)
                        beforeDeformer = allDeformers[(allDeformers.index(blendShapeNode)) - 1]
                        if verbose:
                            print('{0}: Removing shape {1}'.format(blendShapeNode, deformedShape))
                        try:
                            cmds.reorderDeformers(blendShapeNode, beforeDeformer, deformedShape)
                        except:
                            continue

                        cmds.removeMultiInstance(inputPlug, b=True)
                        cmds.removeMultiInstance(outputPlug, b=True)

            # Now clean the weight attribute
            #
            # Retreive the valid item from the inputTargetGroup
            #
            inputTargetGroupValidIndexes = []
            inputTargetPlug = '{0}.inputTarget'.format(blendShapeNode)
            inputTargetIndexes = cmds.getAttr(inputTargetPlug, multiIndices=True) or []
            for inputTargetIndex in inputTargetIndexes:
                inputTargetGroupPlug = '{0}.inputTarget[{1}].inputTargetGroup'.format(blendShapeNode, inputTargetIndex)
                inputTargetGroupIndexes = cmds.getAttr(inputTargetGroupPlug, multiIndices=True) or []
                for inputTargetGroupIndex in inputTargetGroupIndexes:
                    # inputTargetGroupPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}]'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex)
                    if inputTargetGroupIndex not in inputTargetGroupValidIndexes:
                        inputTargetGroupValidIndexes.append(inputTargetGroupIndex)
            if verbose:
                print('{0}: valid inputTargetGroup indexes {1}'.format(blendShapeNode, inputTargetGroupValidIndexes))

            weightPlug = '{0}.weight'.format(blendShapeNode)
            weightIndexes = cmds.getAttr(weightPlug, multiIndices=True) or []
            for weightIndex in weightIndexes:
                weightPlug = '{0}.weight[{1}]'.format(blendShapeNode, weightIndex)
                if weightIndex not in inputTargetGroupValidIndexes:
                    cmds.removeMultiInstance(weightPlug, b=True)
                    if verbose:
                        print('{0}: Removing weight[{1}]'.format(blendShapeNode, weightIndex))

        if currentSelection:
            cmds.select(currentSelection)


def getBlendShapeInputTargetItems(blendShapeNode, returnTransform=False):
    '''
    Get all the shapes connected to the blendShape
    '''
    targets = []
    if cmds.objExists(blendShapeNode) and cmds.nodeType(blendShapeNode) == 'blendShape':
        inputTargetPlug = '{0}.inputTarget'.format(blendShapeNode)
        inputTargetIndexes = cmds.getAttr(inputTargetPlug, multiIndices=True) or []
        for inputTargetIndex in inputTargetIndexes:
            inputTargetGroupPlug = '{0}.inputTarget[{1}].inputTargetGroup'.format(blendShapeNode, inputTargetIndex)
            inputTargetGroupIndexes = cmds.getAttr(inputTargetGroupPlug, multiIndices=True) or []
            for inputTargetGroupIndex in inputTargetGroupIndexes:
                inputTargetItemPlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].inputTargetItem'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex)
                inputTargetItemIndexes = cmds.getAttr(inputTargetItemPlug, multiIndices=True) or []
                for inputTargetItemIndex in inputTargetItemIndexes:
                    inputGeomTargetplug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].inputTargetItem[{3}].inputGeomTarget'.format(blendShapeNode, inputTargetIndex, inputTargetGroupIndex, inputTargetItemIndex)
                    inputGeomTarget = cmds.connectionInfo(inputGeomTargetplug, sfd=True)
                    if cmds.objExists(inputGeomTarget):
                        if returnTransform:
                            targets.append(dagLib.getFirstTransform(
                                attributeLib.nodeFromPlug(inputGeomTarget)))
                        else:
                            targets.append(
                                attributeLib.nodeFromPlug(inputGeomTarget))

    else:
        raise ValueError('[getBlendShapeInputTargetItems] Invalid node supplied {0}'.format(blendShapeNode))

    return targets


def bakeTopology(node):
    """
    Bake modeling operation above and below the deformers chain
    :param str shape: the shape to bake
    """
    if cmds.objExists(node):
        shape = dagLib.getFirstShape(node)
        try:
            cmds.bakePartialHistory(shape, prePostDeformers=True)  # Specifies baking of all modeling operations in the history whether they are before or after the deformers in the history
        except:
            raise
    else:
        raise ValueError('[bakeTopology] Node {0} does not exist'.format(node))


def connectBlendShapes(sourceBlendShapeNode, destBlendShapeNode, force=False):
    """
    Connect all the common target from source to dest
    :param sourceBlendShapeNode: Source blendShape node
    :param destBlendShapeNode: Destination blendShape node
    :param force: If the destination alias is locked, force the connection
    """
    success = True
    if not cmds.objExists(sourceBlendShapeNode):
        raise ValueError('[connectBlendShapes] Source blendShape {0} does not exist'.format(sourceBlendShapeNode))

    if not cmds.objectType(sourceBlendShapeNode, isType='blendShape'):
        raise ValueError('[connectBlendShapes] Source node {0} is not a blendShape deformer'.format(sourceBlendShapeNode))

    if not cmds.objExists(destBlendShapeNode):
        raise ValueError('[connectBlendShapes] Destination blendShape {0} does not exist'.format(destBlendShapeNode))

    if not cmds.objectType(destBlendShapeNode, isType='blendShape'):
        raise ValueError('[connectBlendShapes] Destination node {0} is not a blendShape deformer'.format(destBlendShapeNode))

    aliasesSource = getBlendShapeAliasAttrs(sourceBlendShapeNode)
    aliasesDest = getBlendShapeAliasAttrs(destBlendShapeNode)
    for aliasSource in aliasesSource:
        if aliasSource in aliasesDest:
            try:
                success = connectAlias(sourceBlendShapeNode, destBlendShapeNode, aliasSource, [aliasSource], force=force)
            except:
                success *= False
                pass

    if not success:
        cmds.warning('[connectBlendShapes] Error(s) occured during the connection of {0} to {1}'.format(sourceBlendShapeNode, destBlendShapeNode))
    return success


def disconnectBlendShapes(blendShapeNode, force=False):
    """
    Connect all the common target from source to dest
    :param sourceBlendShapeNode: Source blendShape node
    :param destBlendShapeNode: Destination blendShape node
    :param force: If the destination alias is locked, force the connection
    """
    success = True
    if not cmds.objExists(blendShapeNode):
        raise ValueError('[disconnectBlendShapes] Source blendShape {0} does not exist'.format(blendShapeNode))

    if not cmds.objectType(blendShapeNode, isType='blendShape'):
        raise ValueError('[disconnectBlendShapes] Source node {0} is not a blendShape deformer'.format(blendShapeNode))

    aliases = getBlendShapeAliasAttrs(blendShapeNode)
    try:
        success = disconnectAlias(blendShapeNode, aliases, source=True, destination=False, force=force)
    except:
        success *= False
        pass

    if not success:
        cmds.warning('[disconnectBlendShapes] Error(s) occured during the diconnection of {0}'.format(blendShapeNode))

    return success


def connectAlias(sourceBlendShapeNode, destBlendShapeNode, sourceAlias, destAliases, force=False):
    """
    Connect the target from source to dest
    :param sourceBlendShapeNode: Source blendShape node
    :param destBlendShapeNode: Destination blendShape node
    :param alias: The alias to connect
    :param force: If the destination alias is locked, force the connection
    """
    success = True
    if not cmds.objExists(sourceBlendShapeNode):
        raise ValueError('[connectAlias] Source blendShape {0} does not exist'.format(sourceBlendShapeNode))

    if not cmds.objectType(sourceBlendShapeNode, isType='blendShape'):
        raise ValueError('[connectAlias] Source node {0} is not a blendShape deformer'.format(sourceBlendShapeNode))

    if not cmds.objExists(destBlendShapeNode):
        raise ValueError('[connectAlias] Destination blendShape {0} does not exist'.format(destBlendShapeNode))

    if not cmds.objectType(destBlendShapeNode, isType='blendShape'):
        raise ValueError('[connectAlias] Destination node {0} is not a blendShape deformer'.format(destBlendShapeNode))

    if not cmds.attributeQuery(sourceAlias, node=sourceBlendShapeNode, exists=True):
        raise ValueError('[connectAlias] Alias {0} does not exist on source blendShape deformer {1}'.format(sourceAlias, sourceBlendShapeNode))

    if not isinstance(destAliases, (tuple, list)):
        raise ValueError('[connectAlias] Destination aliases list is invalid')

    sourcePlug = '{0}.{1}'.format(sourceBlendShapeNode, sourceAlias)

    for destAlias in destAliases:
        if cmds.attributeQuery(destAlias, node=destBlendShapeNode, exists=True):
            destPlug = '{0}.{1}'.format(destBlendShapeNode, destAlias)
            try:
                if cmds.getAttr(destPlug, lock=True) and not cmds.referenceQuery(destBlendShapeNode, isNodeReferenced=True) and not cmds.lockNode(destBlendShapeNode, query=True)[0]:
                    if force:
                        success = attributeLib.safeConnectAttr(sourcePlug, destPlug, lockState=True)
                    else:
                        success *= False
                else:
                    if force:  # will kill previous connections
                        success = attributeLib.safeConnectAttr(sourcePlug, destPlug, lockState=False)
                    else:
                        exactDestination = cmds.connectionInfo(destPlug, getExactDestination=True)
                        if not exactDestination:
                            cmds.connectAttr(sourcePlug, destPlug)
                        else:
                            upStreamPlug = cmds.connectionInfo(exactDestination, sfd=True)
                            cmds.warning('[connectAlias] Destination plug {0} is already a destination of a connection ({1})'.format(exactDestination, upStreamPlug))
            except:
                raise RuntimeError('[connectAlias] An error occured during the connection of {0} to {1}'.format(sourcePlug, destPlug))
        else:
            cmds.warning('[connectAlias] Alias {0} does not exist on destination blendShape deformer {1}'.format(destAlias, destBlendShapeNode))
            success *= False

    return success


def disconnectAlias(blendShapeNode, aliases, source, destination, force=False):
    """
    Connect the target from source to dest
    :param blendShapeNode: BlendShape node
    :param aliases: The aliases to disconnect
    :param force: If the alias is locked, force the disconnection
    """
    success = True
    if not cmds.objExists(blendShapeNode):
        raise ValueError('[disconnectAlias] BlendShape {0} does not exist'.format(blendShapeNode))

    if not cmds.objectType(blendShapeNode, isType='blendShape'):
        raise ValueError('[disconnectAlias] Node {0} is not a blendShape deformer'.format(blendShapeNode))

    if not isinstance(aliases, (tuple, list)):
        raise ValueError('[disconnectAlias] Aliases list is invalid')

    for alias in aliases:
        if cmds.attributeQuery(alias, node=blendShapeNode, exists=True):
            plug = '{0}.{1}'.format(blendShapeNode, alias)
            if source and not destination:
                side = 0
            elif destination and not source:
                side = 1
            elif source and destination:
                side = 2
            else:
                return success

            try:
                if cmds.getAttr(plug, lock=True) and not cmds.referenceQuery(blendShapeNode, isNodeReferenced=True) and not cmds.lockNode(blendShapeNode, query=True)[0]:
                    if force:
                        attributeLib.savePlugConnections(plug, side, force)
                    else:
                        success *= False
                else:
                    attributeLib.savePlugConnections(plug, side, force)
            except:
                raise RuntimeError('[disconnectAlias] An error occured during the disconnection of {0}'.format(plug))
        else:
            cmds.warning('[disconnectAlias] Alias {0} does not exist on blendShape deformer {1}'.format(alias))
            success *= False

    return success


@time_usage
def saveBlendShapeWeights(deformer, shape, filename, componentList=None, targetIndex=-1, production='LLC3', version='0.1b', progressBar=None):
    """
    Export the weight of a blendShape, the base weights or specific target weights can be exported
    :param deformer: The blendShape deformer
    :param shape: The deformed shape
    :param filename: The filename
    :param componentList: A selection of controlPoints
    :param targetIndex: The target index, if targetIndex == -1, the base weights will be exported
    :param production: the current production
    :param version: the current version of the exporter
    :param progressBar: the QProgressBar
    """
    if '' == filename:
        om.MGlobal.displayError('[saveBlendShapeWeights] The filename {0} is invalid'.format(filename))
        return

    result = 'Yes'
    if os.path.exists(filename):
        result = cmds.confirmDialog(title='Save blendShape weights', icon='critical', messageAlign='center', message=('The file {0} already exist,\noverwrite Yes/No'.format(filename)), button=('Yes', 'No'), defaultButton='No', cancelButton='No', dismissString='No')

    if result != 'Yes':
        return False

    if not cmds.objExists(deformer) or not cmds.objectType(deformer, isAType='blendShape'):
        om.MGlobal.displayError('[saveBlendShapeWeights] The supplied source deformer {0} is not a blendShape deformer'.format(deformer))
        return

    if not cmds.objExists(shape):
        om.MGlobal.displayError('[saveBlendShapeWeights] The supplied shape {0} does not exist'.format(shape))
        return False

    shape = dagLib.getFirstShape(shape)
    if not dagLib.isDeformable(shape):
        om.MGlobal.displayError('[saveBlendShapeWeights] The supplied shape {0} is not a deformable shape'.format(shape))
        return False

    deformedBy = cmds.deformer(deformer, query=True, geometry=True) or []
    if shape not in deformedBy:
        om.MGlobal.displayError('[saveBlendShapeWeights] The supplied shape {0} is not deformed by deformer {1}'.format(shape, deformer))
        return False

    deformerSets = cmds.listConnections(deformer, s=False, d=True, type='objectSet')
    objectSet = ''
    if deformerSets:
        objectSet = deformerSets[0]
    else:
        om.MGlobal.displayError('[saveBlendShapeWeights] Unable to find the objectSet for deformer {0}'.format(deformer))
        return False

    deformedIndexes = cmds.blendShape(deformer, query=True, geometryIndices=True)
    deformIndex = deformedIndexes[deformedBy.index(shape)]
    basePlug = '{0}.inputTarget[{1}].baseWeights'.format(deformer, deformIndex)
    if targetIndex != -1:
        basePlug = '{0}.inputTarget[{1}].inputTargetGroup'.format(deformer, deformIndex)
        multiIndexes = cmds.getAttr(basePlug, multiIndices=True) or []
        if multiIndexes:
            if targetIndex in multiIndexes:
                basePlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].targetWeights'.format(deformer, deformIndex, targetIndex)
            else:
                om.MGlobal.displayError('[saveBlendShapeWeights] Unable to find multiIndices of plug {0}'.format(basePlug))
                return False
        else:
            om.MGlobal.displayError('[saveBlendShapeWeights] Unable to find multiIndices of plug {0}'.format(basePlug))
            return False

    members = cmds.sets(objectSet, query=True) or []
    if not members:
        om.MGlobal.displayWarning('[saveBlendShapeWeights] The objectSet {0} is empty'.format(objectSet))
        return

    # ensure that no deformer influence the geometry so local and world positions are those of the shapeOrig
    #
    dgLib.setDeformersChainEnvelop(shape, .0, excludeList=None)

    members = cmds.ls(members, fl=True) or []
    controlPoints = cmds.ls(shape + '.controlPoints[*]', fl=True) or []
    positions = cmds.xform('{0}.controlPoints[*]'.format(shape), q=True, ws=True, t=True) or []
    positions = zip(positions[::3], positions[1::3], positions[2::3])

    if isinstance(progressBar, QProgressBar):
        progressBar.setMinimum(0)
        progressBar.setMaximum(len(members))
        progressBar.setVisible(True)

    count = 0

    weights = OrderedDict()
    weights['__class__'] = 'blendShape'
    weights['__production__'] = production
    weights['__version__'] = version
    weights['deformerType'] = cmds.nodeType(deformer)
    weights['shapeType'] = cmds.nodeType(shape)
    components = {}
    for idx, controlPoint in enumerate(controlPoints):
        if isinstance(componentList, (tuple, list)) and controlPoint not in componentList:
            count += 1
            if isinstance(progressBar, QProgressBar):
                progressBar.setValue(count)
            continue

        if not cmds.sets(controlPoint, isMember=objectSet):
            count += 1
            if isinstance(progressBar, QProgressBar):
                progressBar.setValue(count)
            continue

        cp = attributeLib.attributeFromPlug(controlPoint)
        component = OrderedDict()
        component['cpId'] = cp
        component['worldPos'] = positions[idx]

        attributeBase = attributeLib.baseAttributeName(controlPoint)
        idx = attributeLib.attributeIndexFromPlug(controlPoint, attributeBase)

        weightPlug = '{0}[{1}]'.format(basePlug, idx)
        value = cmds.getAttr(weightPlug)

        component['weight'] = value

        components[idx] = component

        count += 1
        if isinstance(progressBar, QProgressBar):
            progressBar.setValue(count)

    weights['components'] = components

    if isinstance(progressBar, QProgressBar):
        progressBar.reset()
        progressBar.setVisible(False)

    if cmds.objectType(shape, isType='mesh'):
        weights['meshData'] = meshLib.MeshData(shape).getMeshData()

    with open(filename, 'w') as jsonFile:
        json.dump(weights, jsonFile, indent=4)

    # restore the deformers env
    #
    dgLib.setDeformersChainEnvelop(shape, 1.0, excludeList=None)

    return True


@time_usage
def loadBlendShapeWeights(deformer, shape, filename, componentList=None, targetIndex=-1, roundTo=5, method='Point order', tolerance=.001, verbose=False, progressBar=None):
    """
    Load the painted weigth of a blendShape deformer
    :param deformer: the deformer where the weights are loaded
    :param shape: The deformed shape
    :param filename: the weight file
    :param componentList: A selection of controlPoints
    :param targetIndex: -1 base weights, != -1 the target of index targetIndex
    :param roundTo: round the weights to rounTo decimal
    :param method: 'Point order', 'Closest component', 'Barycentric coords', 'Generalized barycentric coords'. The 'Barycentric coords' and 'Generalized barycentric coords' methods works only on mesh shape
    :param tolerance: used by 'Closest component' method
    :param verbose: debug infos
    :param progressBar: QT progressBar
    :rtyp boolean
    """
    if not cmds.objExists(deformer) or not cmds.objectType(deformer, isAType='blendShape'):
        om.MGlobal.displayError('[loadBlendShapeWeights] The supplied source loadDeformerWeights {0} is not a blendShape deformer'.format(deformer))
        return False

    if not cmds.objExists(shape):
        om.MGlobal.displayError('[loadBlendShapeWeights] The supplied shape {0} does not exist'.format(shape))
        return False

    shape = dagLib.getFirstShape(shape)
    if not dagLib.isDeformable(shape):
        om.MGlobal.displayError('[loadBlendShapeWeights] The supplied shape {0} is not a deformable shape'.format(shape))
        return False

    shapeType = cmds.nodeType(shape)

    deformedBy = cmds.deformer(deformer, query=True, geometry=True) or []
    if shape not in deformedBy:
        om.MGlobal.displayError('[saveBlendShapeWeights] The supplied shape {0} is not deformed by deformer {1}'.format(shape, deformer))
        return False

    if not os.path.exists(filename):
        om.MGlobal.displayError('[loadBlendShapeWeights] The filename {0} does not exist'.format(filename))
        return False

    with open(filename, 'r') as jsonFile:
        deformerWeights = json.load(jsonFile)
        if '__class__' not in deformerWeights or (deformerWeights['__class__'] != 'blendShape' and deformerWeights['__class__'] != 'weightGeometryFilter'):
            om.MGlobal.displayError('[loadBlendShapeWeights] Unable to determine the file type')
            return False

        if 'deformerType' in deformerWeights:
            fileDeformerType = deformerWeights['deformerType']
            deformerType = cmds.nodeType(deformer)
            if fileDeformerType != deformerType:
                if cmds.objectType(deformer, isAType='weightGeometryFilter') or cmds.objectType(deformer, isType='blendShape'):
                    om.MGlobal.displayWarning('[loadBlendShapeWeights] A "{0}" deformer is going to be loaded on a "{1}" deformer, both the types are compatible and derivated from "weightGeometryFilter" or "blendShape"'.format(deformerType, fileDeformerType))
                else:
                    om.MGlobal.displayError('[loadBlendShapeWeights] A "{0}" deformer is going to be loaded on a "{1}" deformer, the types are not compatible, loading operation aborted'.format(deformerType, fileDeformerType))
                    return False

        if 'shapeType' not in deformerWeights:
            om.MGlobal.displayError('[loadBlendShapeWeights] Unable to determine the shape type registered in the weight file')
            return
        else:
            if shapeType != deformerWeights['shapeType']:
                om.MGlobal.displayError('[loadBlendShapeWeights] The shape type registered in the weight file and the supplied shape {0} are not compatible'.format(shape))
                return False

        if 'components' not in deformerWeights:
            om.MGlobal.displayError('[loadBlendShapeWeights] Unable to load components')
            return False

        components = deformerWeights['components']

        deformerSets = cmds.listConnections(deformer, s=False, d=True, type='objectSet')
        objectSet = None
        if deformerSets:
            objectSet = deformerSets[0]
        else:
            om.MGlobal.displayError('[loadBlendShapeWeights] Unable to find the object set')
            return False

        deformedIndexes = cmds.blendShape(deformer, query=True, geometryIndices=True)
        deformIndex = deformedIndexes[deformedBy.index(shape)]
        basePlug = '{0}.inputTarget[{1}].baseWeights'.format(deformer, deformIndex)
        if targetIndex != -1:
            basePlug = '{0}.inputTarget[{1}].inputTargetGroup'.format(deformer, deformIndex)
            multiIndexes = cmds.getAttr(basePlug, multiIndices=True) or []
            if multiIndexes:
                if targetIndex in multiIndexes:
                    basePlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].targetWeights'.format(deformer, deformIndex, targetIndex)
                else:
                    om.MGlobal.displayError('[saveBlendShapeWeights] Unable to find multiIndices of plug {0}'.format(basePlug))
                    return False
            else:
                om.MGlobal.displayError('[saveBlendShapeWeights] Unable to find multiIndices of plug {0}'.format(basePlug))
                return False

        if method == 'Barycentric coords' or method == 'Generalized barycentric coords':
            if 'meshData' in deformerWeights:
                meshData = meshLib.MeshData()
                meshData.setMeshData(deformerWeights['meshData'])
                sourceShape = meshData.createMesh()
                interpolationMap = meshLib.buildBarycentricInterpolationMap(sourceShape, shape, method=method, progressBar=progressBar)
                cmds.delete(dagLib.getFirstTransform(sourceShape))
            else:
                om.MGlobal.displayError('[loadDeformerWeights] MeshData have not been recorded in the file, unable to build the interpolation map')
                return False

        # ensure that no deformer influence the geometry
        #
        dgLib.setDeformersChainEnvelop(shape, .0, excludeList=None)

        controlPoints = cmds.ls(shape + '.controlPoints[*]', fl=True) or []
        positions = []
        if method == 'Closest component':
            positions = cmds.xform('{0}.controlPoints[*]'.format(shape), q=True, ws=True, t=True) or []
            positions = zip(positions[::3], positions[1::3], positions[2::3])

        if isinstance(progressBar, QProgressBar):
            progressBar.setMinimum(0)
            progressBar.setMaximum(len(components))
            progressBar.setVisible(True)
            progressBar.setFormat('Loading weights %p%')
        count = 0
        for index, cp in enumerate(controlPoints):
            if isinstance(componentList, (tuple, list)) and cp not in componentList:
                count += 1
                if isinstance(progressBar, QProgressBar):
                    progressBar.setValue(count)
                continue

            sIndex = str(index)
            if method == 'Point order':
                if sIndex not in components:
                    count += 1
                    if isinstance(progressBar, QProgressBar):
                        progressBar.setValue(count)
                    continue
                weight = components[sIndex]['weight']
                weightPlug = '{0}[{1}]'.format(basePlug, sIndex)
                if not cmds.sets(controlPoints[sIndex], isMember=objectSet):
                    cmds.sets(controlPoints[sIndex], edit=True, forceElement=objectSet)
            elif method == 'Closest component':
                pos = om.MPoint(positions[index])

                idxClosest = None
                closestDist = -1.0

                for sIdx in components:
                    position = components[sIdx]['worldPos']
                    length = (om.MPoint(position) - pos).length()

                    # Now if we are closer, or if first round, store...
                    if length < closestDist or not idxClosest:
                        sIdxClosest = sIdx
                        closestDist = length

                #  Now we have a closest point..but make sure it is within threshold
                #
                if closestDist > tolerance and tolerance >= 0.0:  # The closest match was not close enough....neg tol means ignore tolerance
                    if verbose:
                        om.MGlobal.displayWarning('[loadSkinClusterWeights] ControlPoint {0} distance {1} is out of tolerance {2} for closest component INDEX {3} in the file'.format(cp, closestDist, tolerance, sIdxClosest))

                    count += 1
                    if isinstance(progressBar, QProgressBar):
                        progressBar.setValue(count)
                    continue

                if verbose:
                    om.MGlobal.displayWarning('[loadSkinClusterWeights] ControlPoint {0} matches {1} (Internal Index {2})'.format(cp, components[sIdxClosest]['cpId'], sIdxClosest))

                weight = components[sIdxClosest]['weight']
                weightPlug = '{0}[{1}]'.format(basePlug, sIdxClosest)
                if not cmds.sets(controlPoints[sIdxClosest], isMember=objectSet):
                    cmds.sets(controlPoints[sIdxClosest], edit=True, forceElement=objectSet)

                weightPlug = '{0}[{1}]'.format(basePlug, idxClosest)
                cmds.setAttr(weightPlug, weight)
            elif method == 'Barycentric coords' and method == 'Generalized barycentric coords':
                sumBcWeights = .0
                weightsForId = .0
                for sourceId, w, d in interpolationMap[index]:  # @UnusedVariable
                    # search the weight for index sourceId
                    #
                    sSourceId = str(sourceId)
                    if sSourceId in components:
                        value = components[sSourceId]['weight']
                    else:
                        value = .0

                    value *= w
                    weightsForId += value
                    sumBcWeights += w

                if sumBcWeights:
                    weight = weightsForId / sumBcWeights
                else:
                    weight = .0

                weightPlug = '{0}[{1}]'.format(basePlug, sIndex)
                if not cmds.sets(controlPoints[sIndex], isMember=objectSet):
                    cmds.sets(controlPoints[sIndex], edit=True, forceElement=objectSet)

            weight = round(weight, roundTo)
            cmds.setAttr(weightPlug, weight)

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


@time_usage
def smoothBlendShapeWeights(blendShape, deformableDag, componentList=None, targetIndex=-1, distanceWeighted=False, iterations=1, threshold=mathLib.kFloatEpsilon, verbose=False, progressBar=None):
    """
    Smooth the weight of the controlPoints of a shape deformed by a blendShape
    :param blendShape: the blendShape to work on
    :param deformableDag: The skinned dag
    :param componentList: A selection of controlPoints
    :param targetIndex: -1 base weights, != -1 the target of index targetIndex
    :param distanceWeighted: weight the values based on the distance between connected points
    :param iterations: How many times the algo is applied
    :param threshold: Under this value, the weight is considered .0
    :param verbose: Debug info
    """
    iterations = max(1, iterations)  # ensure that there is at least one iteration
    success = True
    if not cmds.objExists(blendShape) or not cmds.objectType(blendShape, isAType='blendShape'):
        om.MGlobal.displayError('[smoothBlendShapeWeights] The supplied source blendShape {0} is not a blendShape deformer'.format(blendShape))
        return False

    if not cmds.objExists(deformableDag):
        om.MGlobal.displayError('[smoothBlendShapeWeights] The supplied shape {0} does not exist'.format(deformableDag))
        return False

    shape = dagLib.getFirstShape(deformableDag)
    if not dagLib.isDeformable(shape):
        om.MGlobal.displayError('[smoothBlendShapeWeights] The supplied shape {0} is not a deformable shape'.format(shape))
        return False

    deformedBy = cmds.deformer(blendShape, query=True, geometry=True) or []
    if shape not in deformedBy:
        om.MGlobal.displayError('[smoothBlendShapeWeights] The supplied shape {0} is not deformed by deformer {1}'.format(shape, blendShape))
        return False

    deformIndices = cmds.deformer(blendShape, query=True, geometryIndices=True) or []
    deformIndex = deformIndices[deformedBy.index(shape)]

    deformerSets = cmds.listConnections(blendShape, s=False, d=True, type='objectSet')
    objectSet = ''
    if deformerSets:
        objectSet = deformerSets[0]
    else:
        om.MGlobal.displayError('[smoothBlendShapeWeights] Unable to find the objectSet for deformer {0}'.format(blendShape))
        return False

    members = cmds.sets(objectSet, query=True) or []
    if not members:
        om.MGlobal.displayWarning('[smoothBlendShapeWeights] The objectSet {0} is empty'.format(objectSet))
        return False

    # ensure that no deformer influence the geometry, usefull for the distance weighted method
    #
    dgLib.setDeformersChainEnvelop(shape, .0, excludeList=None)

    members = cmds.ls(members, fl=True) or []
    controlPoints = cmds.ls(shape + '.controlPoints[*]', fl=True) or []
    cpCount = len(controlPoints)
    if not cpCount:
        raise RuntimeError('[smoothBlendShapeWeights] Unable to retreive the controlPoints')
    positions = cmds.xform(shape + '.controlPoints[*]', query=True, ws=True, t=True) or []
    positions = zip(positions[::3], positions[1::3], positions[2::3])

    basePlug = '{0}.inputTarget[{1}].baseWeights'.format(blendShape, deformIndex)
    if targetIndex != -1:
        basePlug = '{0}.inputTarget[{1}].inputTargetGroup'.format(blendShape, deformIndex)
        multiIndexes = cmds.getAttr(basePlug, multiIndices=True) or []
        if multiIndexes:
            if targetIndex in multiIndexes:
                basePlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].targetWeights'.format(blendShape, deformIndex, targetIndex)
            else:
                om.MGlobal.displayError('[smoothBlendShapeWeights] Unable to find multiIndices of plug {0}'.format(basePlug))
                return False
        else:
            om.MGlobal.displayError('[smoothBlendShapeWeights] Unable to find multiIndices of plug {0}'.format(basePlug))
            return False

    # Store the connectivity
    #
    neighborhoodConnectivity = dagLib.getNeighborhoodConnectivity(shape, verbose=False, progressBar=progressBar)

    if isinstance(progressBar, QProgressBar):
        progressBar.setVisible(True)
        progressBar.setFormat('Storing initial weighting and distances %p%')

    weighting = []
    neighborhoodDistances = []
    for i in xrange(cpCount):
        value = .0
        if cmds.sets(controlPoints[i], isMember=objectSet):
            value = cmds.getAttr('{0}[{1}]'.format(basePlug, i))
        weighting.append(value)
        if distanceWeighted:
            connectedCpIndexes = neighborhoodConnectivity[i]
            connectedCpIndexes.append(i)  # Add the current index
            distances = []
            currentPos = om.MPoint(positions[i])
            for connectedCpIndex in connectedCpIndexes:
                connectedPos = om.MPoint(positions[connectedCpIndex])
                distances.append((connectedPos - currentPos).length())
            minDistance = .0
            maxDistance = max(distances)
            if verbose:
                print 'ControlPoint index:', i
                print '\tConnectedCpIndexes:', connectedCpIndexes, 'distances:', distances
                print '\t\tMin distance:', minDistance
                print '\t\tMax distance:', maxDistance

            for i, d in enumerate(distances):
                if maxDistance - minDistance > 0:
                    distances[i] = 1 - mathLib.reRange(d, minimum=0, maximum=1, oldMinimum=minDistance, oldMaximum=maxDistance)
                else:
                    distances[i] = 1

            if verbose:
                print 'Re-ranged distances:', distances

            neighborhoodDistances.append(distances)

        if isinstance(progressBar, QProgressBar):
            progressBar.setValue(i)

    if isinstance(progressBar, QProgressBar):
        progressBar.reset()

    # Copy the list
    #
    weightingCopy = weighting[:]

    it = 0
    while it < iterations:
        if isinstance(progressBar, QProgressBar):
            progressBar.setMaximum(cpCount)
            progressBar.setFormat('Smoothing weights iteration {0} %p%'.format(it + 1))
        for index in xrange(cpCount):  # first and last cv won't be smoothed
            if isinstance(componentList, (tuple, list)) and controlPoints[index] not in componentList:
                if isinstance(progressBar, QProgressBar):
                    progressBar.setValue(index)
                continue

            if not cmds.sets(controlPoints[index], isMember=objectSet):
                if isinstance(progressBar, QProgressBar):
                    progressBar.setValue(index)
                continue
            connectedCpIndexes = neighborhoodConnectivity[index]
            connectedCpIndexes.append(index)  # Add the current index
            distances = []
            if distanceWeighted:
                distances = neighborhoodDistances[index]

            # Collect the weights and influences of the neightborhood
            #

            # Compute the average weight for each cp
            #
            weights = []
            for connectedCpIndex in connectedCpIndexes:
                w = weighting[connectedCpIndex]
                weights.append(w)

            # Set the average weight for all the connected cp for this transform
            #
            value = sum(weights) / len(weights)
            if value < threshold:
                value = .0

            weightingCopy[index] = value

            if verbose:
                print 'Smoothed Transforms/values:', weightingCopy[index]

            if isinstance(progressBar, QProgressBar):
                progressBar.setValue(index)

        if isinstance(progressBar, QProgressBar):
            progressBar.reset()

        weighting = weightingCopy[:]

        it += 1

    del weightingCopy[:]
    if isinstance(progressBar, QProgressBar):
        progressBar.reset()
        progressBar.setVisible(False)

    # Now re-applying the weights
    #
    cmds.setAttr('{0}[0:{1}]'.format(basePlug, (len(weighting) - 1)), *weighting)

    # restore the deformers env
    #
    dgLib.setDeformersChainEnvelop(shape, 1.0, excludeList=None)

    return success


@time_usage
def copyBlendShapeWeights(sourceObject, sourceBlendShape, destinationObject, destinationBlendShape, componentList=None,
                          sourceTargetIndex=-1, destinationTargetIndex=-1,
                          method='Generalized barycentric coords', smooth=False, tolerance=.001,
                          noMirror=True, mirrorMode='YZ', mirrorInverse=False,
                          verbose=False, progressBar=None):
    """
    Copy the weights of blendShape source to blendShape dest
    :param sourceObject: The source deformable object
    :param sourceBlendShape: The source deformer
    :param destinationObject: The destination deformable object
    :param destinationBlendShape: The destination deformer
    :param method: 'Point order', 'Closest component', 'Barycentric coords', 'Generalized barycentric coords'. The 'Barycentric coords' and 'Generalized barycentric coords' methods works only on mesh shape
    :param smooth: Apply a laplacian smooth after the copy
    """
    success = True
    if not cmds.objExists(sourceBlendShape) or not cmds.objectType(sourceBlendShape, isAType='blendShape'):
        om.MGlobal.displayError('[copyBlendShapeWeights] The supplied source deformer {0} is not a blendShape deformer'.format(sourceBlendShape))
        return False

    if not cmds.objExists(destinationBlendShape) or not cmds.objectType(destinationBlendShape, isAType='blendShape'):
        om.MGlobal.displayError('[copyBlendShapeWeights] The supplied destination deformer {0} is not a blendShape deformer'.format(destinationBlendShape))
        return False

    sourceShape = dagLib.getFirstShape(sourceObject)
    if not dagLib.isDeformable(sourceShape):
        om.MGlobal.displayError('[copyBlendShapeWeights] The supplied shape {0} is not a deformable shape'.format(sourceShape))
        return False

    destinationShape = dagLib.getFirstShape(destinationObject)
    if not dagLib.isDeformable(destinationShape):
        om.MGlobal.displayError('[copyBlendShapeWeights] The supplied shape {0} is not a deformable shape'.format(destinationShape))
        return False

    sourceNodeType = cmds.nodeType(sourceShape)
    if not cmds.objectType(destinationShape, isAType=sourceNodeType):
        om.MGlobal.displayError('[copyBlendShapeWeights] The destination shape {0} must have the same type as the source shape, or a derivated type')
        return False

    if (method == 'Barycentric coords' or method == 'Generalized barycentric coords') and sourceNodeType != 'mesh':
        om.MGlobal.displayError('[copyBlendShapeWeights] The source and detination shape must be of type mesh in order to use method {0}, use closest point method in place'.format(method))
        return False

    deformedBy = cmds.deformer(sourceBlendShape, query=True, geometry=True) or []
    if sourceShape not in deformedBy:
        om.MGlobal.displayError('[copyBlendShapeWeights] The supplied shape {0} is not deformed by deformer {1}'.format(sourceShape, sourceBlendShape))
        return False

    deformIndices = cmds.deformer(sourceBlendShape, query=True, geometryIndices=True) or []
    sourceDeformIndex = deformIndices[deformedBy.index(sourceShape)]  # @UnusedVariable

    deformedBy = cmds.deformer(destinationBlendShape, query=True, geometry=True) or []
    if destinationShape not in deformedBy:
        om.MGlobal.displayWarning('[copyBlendShapeWeights] The supplied shape {0} is not yet deformed by deformer {1}'.format(destinationShape, destinationBlendShape))
        cmds.deformer(destinationBlendShape, edit=True, geometry=destinationShape)

    deformedBy = cmds.deformer(destinationBlendShape, query=True, geometry=True) or []
    deformIndices = cmds.deformer(destinationBlendShape, query=True, geometryIndices=True) or []
    destinationDeformIndex = deformIndices[deformedBy.index(destinationShape)]

    deformerSets = cmds.listConnections(sourceBlendShape, s=False, d=True, type='objectSet')
    sourceObjectSet = ''
    if deformerSets:
        sourceObjectSet = deformerSets[0]
    else:
        om.MGlobal.displayError('[copyBlendShapeWeights] Unable to find the objectSet for deformer {0}'.format(sourceBlendShape))
        return False

    sourceControlPoints = cmds.ls(sourceShape + '.controlPoints[*]', fl=True) or []
    sourceCpCount = len(sourceControlPoints)
    if not sourceCpCount:
        raise RuntimeError('[copyBlendShapeWeights] Unable to retreive the source controlPoints')

    sourceMembers = cmds.sets(sourceObjectSet, query=True) or []
    if not sourceMembers:
        om.MGlobal.displayWarning('[copyBlendShapeWeights] The objectSet {0} is empty'.format(sourceObjectSet))
        return False

    deformerSets = cmds.listConnections(destinationBlendShape, s=False, d=True, type='objectSet')
    destinationObjectSet = ''
    if deformerSets:
        destinationObjectSet = deformerSets[0]
    else:
        om.MGlobal.displayError('[copyBlendShapeWeights] Unable to find the objectSet for deformer {0}'.format(destinationBlendShape))
        return False

    destControlPoints = cmds.ls(destinationShape + '.controlPoints[*]', fl=True) or []
    destCpCount = len(destControlPoints)
    if not destCpCount:
        raise RuntimeError('[copyBlendShapeWeights] Unable to retreive the destination controlPoints')

    sourceBasePlug = '{0}.inputTarget[{1}].baseWeights'.format(sourceBlendShape, sourceDeformIndex)
    if sourceTargetIndex != -1:
        sourceBasePlug = '{0}.inputTarget[{1}].inputTargetGroup'.format(sourceBlendShape, sourceDeformIndex)
        multiIndexes = cmds.getAttr(sourceBasePlug, multiIndices=True) or []
        if multiIndexes:
            if sourceTargetIndex in multiIndexes:
                sourceBasePlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].targetWeights'.format(sourceBlendShape, sourceDeformIndex, sourceTargetIndex)
            else:
                om.MGlobal.displayError('[copyBlendShapeWeights] Unable to find multiIndices of plug {0}'.format(sourceBasePlug))
                return False
        else:
            om.MGlobal.displayError('[copyBlendShapeWeights] Unable to find multiIndices of plug {0}'.format(sourceBasePlug))
            return False

    destinationBasePlug = '{0}.inputTarget[{1}].baseWeights'.format(destinationBlendShape, destinationDeformIndex)
    if destinationTargetIndex != -1:
        destinationBasePlug = '{0}.inputTarget[{1}].inputTargetGroup'.format(destinationBlendShape, destinationDeformIndex)
        multiIndexes = cmds.getAttr(destinationBasePlug, multiIndices=True) or []
        if multiIndexes:
            if destinationTargetIndex in multiIndexes:
                destinationBasePlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].targetWeights'.format(destinationBlendShape, destinationDeformIndex, destinationTargetIndex)
            else:
                om.MGlobal.displayError('[copyBlendShapeWeights] Unable to find multiIndices of plug {0}'.format(destinationBasePlug))
                return False
        else:
            om.MGlobal.displayError('[copyBlendShapeWeights] Unable to find multiIndices of plug {0}'.format(destinationBasePlug))
            return False

    # ensure that no deformer influence the geometry
    #
    dgLib.setDeformersChainEnvelop(sourceShape, .0, excludeList=None)
    dgLib.setDeformersChainEnvelop(destinationShape, .0, excludeList=None)

    if method == 'Closest component' or (not noMirror):
        sourcePositions = cmds.xform('{0}.controlPoints[*]'.format(sourceShape), q=True, ws=True, t=True) or []
        sourcePositions = zip(sourcePositions[::3], sourcePositions[1::3], sourcePositions[2::3])

        destPositions = cmds.xform('{0}.controlPoints[*]'.format(destinationShape), q=True, ws=True, t=True) or []
        destPositions = zip(destPositions[::3], destPositions[1::3], destPositions[2::3])

    if method == 'Barycentric coords' or 'Generalized barycentric coords' or (not noMirror):
        interpolationMap = meshLib.buildBarycentricInterpolationMap(sourceShape, destinationShape, method=method, noMirror=noMirror, mirrorMode=mirrorMode, progressBar=progressBar)

    if isinstance(progressBar, QProgressBar):
            progressBar.setMinimum(0)
            progressBar.setMaximum(destCpCount)
            progressBar.setVisible(True)
            progressBar.setFormat('Copying weights %p%')

    weights = []
    count = 0
    for destCpId, destCp in enumerate(destControlPoints):
        weight = .0
        if isinstance(componentList, (tuple, list)) and destCp not in componentList:
            weights.append(weight)  # in order to fill the complete multi even if some controlPoints are not in the objectSet
            count += 1
            if isinstance(progressBar, QProgressBar):
                progressBar.setValue(count)
            continue

        if not cmds.sets(destCp, isMember=destinationObjectSet):  # MODIF TEST to work only on the controlSet's members
            count += 1
            if isinstance(progressBar, QProgressBar):
                progressBar.setValue(count)
            continue

        if not cmds.sets(destCp, isMember=destinationObjectSet):
            cmds.sets(destCp, edit=True, forceElement=destinationObjectSet)

        # Test the position of the control Point based on the mirror mode
        #
        if not noMirror:
            destPosition = destPositions[destCpId]
            coord = .0
            if mirrorMode == 'XY':
                coord = destPosition[2]
            elif mirrorMode == 'YZ':
                coord = destPosition[0]
            elif mirrorMode == 'XZ':
                coord = destPosition[1]
            else:
                raise RuntimeError('[copyBlendShapeWeights] Invalid mirror mode {0}'.format(mirrorMode))

            if not mirrorInverse:
                if not (coord < mathLib.kDoubleEpsilon):  # We test negative coordinates because the barycentric map has been built mirrored
                    continue
            else:
                if not (coord > -mathLib.kDoubleEpsilon):
                    continue

        destinationWeightPlug = '{0}[{1}]'.format(destinationBasePlug, destCpId)

        if method == 'Point order':
            sourceWeightPlug = '{0}[{1}]'.format(sourceBasePlug, destCpId)
            weight = cmds.getAttr(sourceWeightPlug)
        elif method == 'Closest component':
            pos = om.MPoint(destPositions[destCpId])
            if not noMirror:
                mirrorVector = om.MVector.kOneVector
                mirrorAxis = {'XY': om.MVector.kZnegAxisVector, 'YZ': om.MVector.kXnegAxisVector, 'XZ': om.MVector.kYnegAxisVector}
                if mirrorMode not in mirrorAxis:
                    raise ValueError('[copyDeformerWeights] Invalid mirror mode {0}'.format(mirrorMode))

                if mirrorMode == 'XY':
                    mirrorVector = om.MVector(mirrorVector.x, mirrorVector.y, mirrorAxis[mirrorMode].z)
                elif mirrorMode == 'YZ':
                    mirrorVector = om.MVector(mirrorAxis[mirrorMode].x, mirrorVector.y, mirrorVector.z)
                elif mirrorMode == 'XZ':
                    mirrorVector = om.MVector(mirrorVector.x, mirrorAxis[mirrorMode].y, mirrorVector.z)

                pos = om.MPoint((mirrorVector.x * pos.x), (mirrorVector.y * pos.y), (mirrorVector.z * pos.z))

            idxClosest = -1
            closestDist = -1.0

            for idx, position in enumerate(sourcePositions):
                length = (om.MPoint(position) - pos).length()

                # Now if we are closer, or if first round, store...
                #
                if length < closestDist or idxClosest == -1:
                    idxClosest = idx
                    closestDist = length

            #  Now we have a closest point..but make sure it is within threshold
            #
            if closestDist > tolerance and tolerance >= 0.0:  # The closest match was not close enough....neg tol means ignore tolerance
                if verbose:
                    om.MGlobal.displayWarning('[copyBlendShapeWeights] component {0} distance {1} is out of tolerance {2} for closest point INDEX {3}'.format(sourceControlPoints[idxClosest], closestDist, tolerance, idxClosest))

                count += 1
                if isinstance(progressBar, QProgressBar):
                    progressBar.setValue(count)

                weight = cmds.getAttr(destinationWeightPlug)  # we keep the current weight
                continue

            if verbose:
                om.MGlobal.displayWarning('[copyBlendShapeWeights] ControlPoint {0} matches {1} (Internal Index {2})'.format(sourceControlPoints[idxClosest], destCp, idxClosest))

            if cmds.sets(sourceControlPoints[idxClosest], isMember=sourceObjectSet):
                sourceWeightPlug = '{0}[{1}]'.format(sourceBasePlug, idxClosest)
                weight = cmds.getAttr(sourceWeightPlug)
        elif method == 'Barycentric coords' or method == 'Generalized barycentric coords':
            if destCpId in interpolationMap:
                sumBcWeights = .0
                weightsForId = .0
                for sourceId, w, d in interpolationMap[destCpId]:  # @UnusedVariable
                    sourceCp = '{0}.vtx[{1}]'.format(sourceObject, sourceId)
                    value = .0
                    if cmds.sets(sourceCp, isMember=sourceObjectSet):
                        sourceWeightPlug = '{0}[{1}]'.format(sourceBasePlug, sourceId)
                        value = cmds.getAttr(sourceWeightPlug)

                    value *= w
                    weightsForId += value
                    sumBcWeights += w

                if sumBcWeights:
                    weight = weightsForId / sumBcWeights

        weights.append(weight)

        # modif to set the weight during the loop
        #
        cmds.setAttr(destinationWeightPlug, weight)

        count += 1
        if isinstance(progressBar, QProgressBar):
            progressBar.setValue(count)

    if isinstance(progressBar, QProgressBar):
        progressBar.reset()
        progressBar.setVisible(False)

    # restore the deformers env
    #
    dgLib.setDeformersChainEnvelop(sourceShape, 1.0, excludeList=None)
    dgLib.setDeformersChainEnvelop(destinationShape, 1.0, excludeList=None)

    if smooth:
        smoothBlendShapeWeights(destinationBlendShape, destinationObject, componentList=componentList, targetIndex=destinationTargetIndex, distanceWeighted=False, iterations=1, threshold=mathLib.kFloatEpsilon, verbose=False, progressBar=progressBar)

    return success


#  Global var to store weights
weightClipBoard = []


def copyComponentWeight(sourceObject, sourceDeformer, componentList=None, sourceTargetIndex=-1, progressBar=None):
    """
    Copy the selected component weights to a buffer, if more than one component is selected, the average is copied
    :param sourceObject: The source object
    :param sourceDeformer: The deformer to copy the weights from
    :param componentList: the component
    :param sourceTargetIndex: If the deformer is a blendShape, this attribute specify the targetWeights index or -1 to use the baseWeights
    """
    global weightClipBoard

    success = True

    if not cmds.objExists(sourceObject):
        om.MGlobal.displayError('[copyComponentWeight] The supplied object {0} does not exist'.format(sourceObject))
        return False

    sourceShape = dagLib.getFirstShape(sourceObject)
    if not dagLib.isDeformable(sourceShape):
        om.MGlobal.displayError('[copyComponentWeight] The supplied shape {0} is not a deformable shape'.format(sourceShape))
        return False

    if not cmds.objExists(sourceDeformer):
        om.MGlobal.displayError('[copyComponentWeight] The supplied source deformer {0} is not a blendShape or a weightGeometryFilter deformer'.format(sourceDeformer))
        return False

    if not cmds.objectType(sourceDeformer, isAType='weightGeometryFilter') and not cmds.objectType(sourceDeformer, isType='blendShape'):
        om.MGlobal.displayError('[copyComponentWeight] The supplied source deformer {0} is not a supported deformer type'.format(sourceDeformer))
        return False

    deformedBy = cmds.deformer(sourceDeformer, query=True, geometry=True) or []
    if sourceShape not in deformedBy:
        om.MGlobal.displayError('[copyComponentWeight] The supplied shape {0} is not deformed by deformer {1}'.format(sourceShape, sourceDeformer))
        return False

    deformIndices = cmds.deformer(sourceDeformer, query=True, geometryIndices=True) or []
    sourceDeformIndex = deformIndices[deformedBy.index(sourceShape)]  # @UnusedVariable

    deformerSets = cmds.listConnections(sourceDeformer, s=False, d=True, type='objectSet')
    sourceObjectSet = ''
    if deformerSets:
        sourceObjectSet = deformerSets[0]
    else:
        om.MGlobal.displayError('[copyComponentWeight] Unable to find the objectSet for deformer {0}'.format(sourceDeformer))
        return False

    sourceControlPoints = cmds.ls(sourceShape + '.controlPoints[*]', fl=True) or []
    sourceCpCount = len(sourceControlPoints)
    if not sourceCpCount:
        raise RuntimeError('[copyComponentWeight] Unable to retreive the source controlPoints')

    sourceMembers = cmds.sets(sourceObjectSet, query=True) or []
    if not sourceMembers:
        om.MGlobal.displayWarning('[copyComponentWeight] The objectSet {0} is empty'.format(sourceObjectSet))
        return False

    if cmds.objectType(sourceDeformer, isAType='weightGeometryFilter'):
        sourceBasePlug = '{0}.weightList[{1}].weights'.format(sourceDeformer, sourceDeformIndex)
    elif cmds.objectType(sourceDeformer, isType='blendShape'):
        sourceBasePlug = '{0}.inputTarget[{1}].baseWeights'.format(sourceDeformer, sourceDeformIndex)
        if sourceTargetIndex != -1:
            sourceBasePlug = '{0}.inputTarget[{1}].inputTargetGroup'.format(sourceDeformer, sourceDeformIndex)
            multiIndexes = cmds.getAttr(sourceBasePlug, multiIndices=True) or []
            if multiIndexes:
                if sourceTargetIndex in multiIndexes:
                    sourceBasePlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].targetWeights'.format(sourceDeformer, sourceDeformIndex, sourceTargetIndex)
                else:
                    om.MGlobal.displayError('[copyBlendShapeWeights] Unable to find multiIndices of plug {0}'.format(sourceBasePlug))
                    return False
            else:
                om.MGlobal.displayError('[copyBlendShapeWeights] Unable to find multiIndices of plug {0}'.format(sourceBasePlug))
                return False
    else:
        om.MGlobal.displayError('[copyComponentWeight] Unsupported deformer {0}'.format(sourceDeformer))

    if not componentList or not isinstance(componentList, (list, tuple)):
        om.MGlobal.displayError('[copyComponentWeight] Invalid component list supplied')
        return False

    del weightClipBoard[:]
    if isinstance(progressBar, QProgressBar):
        progressBar.setMinimum(0)
        progressBar.setMaximum(len(componentList))
        progressBar.setVisible(True)
        progressBar.setFormat('Copying the weights %p%')
    for i, component in enumerate(componentList):
        if isinstance(progressBar, QProgressBar):
            progressBar.setValue(i)
        if not cmds.sets(component, isMember=sourceObjectSet):
            continue

        if dagLib.isAMesh(sourceShape):
            cpId = attributeLib.attributeIndexFromPlug(component, 'vtx')
        elif dagLib.isANurbsCurve(sourceShape) or dagLib.isABezierCurve(sourceShape):
            cpId = attributeLib.attributeIndexFromPlug(component, 'cv')
        elif dagLib.isANurbsSurface(sourceShape):
            cpId = dagLib.cvToCpIndex(component)
        elif dagLib.isALattice(sourceShape):
            cpId = dagLib.ptToIndex(component)
        else:
            om.MGlobal.displayError('[copyComponentWeight] Invalid component type')
            return False

        sourceWeightPlug = '{0}[{1}]'.format(sourceBasePlug, cpId)
        weight = cmds.getAttr(sourceWeightPlug)
        weightClipBoard.append(weight)

    if isinstance(progressBar, QProgressBar):
        progressBar.reset()
        progressBar.setVisible(False)

    return success


def pasteComponentWeight(destObject, destDeformer, componentList=None, destTargetIndex=-1, progressBar=None):
    """
    Paste the weights from the clipboard to the component list supplied, if the length of componentList is 1, the average of the weights from the clipboard is pasted,
    if the length is equal, the clipboard is pasted, if the length of the componentList is greater, only the n weights from the clipboard are pasted, if the length of the
    componentList is smaller, only the 0 to len(componentList) - 1 weights are pasted.
    :param destObject: The destination object
    :param destDeformer: The deformer to copy the weights from
    :param componentList: the component
    :param destTargetIndex: If the deformer is a blendShape, this attribute specify the targetWeights index or -1 to use the baseWeights
    """
    global weightClipBoard

    success = True

    if not len(weightClipBoard):
        return False

    if not cmds.objExists(destObject):
        om.MGlobal.displayError('[pasteComponentWeight] The supplied object {0} does not exist'.format(destObject))
        return False

    destShape = dagLib.getFirstShape(destObject)
    if not dagLib.isDeformable(destShape):
        om.MGlobal.displayError('[pasteComponentWeight] The supplied shape {0} is not a deformable shape'.format(destShape))
        return False

    if not cmds.objExists(destDeformer):
        om.MGlobal.displayError('[pasteComponentWeight] The supplied destination deformer {0} is not a blendShape or a weightGeometryFilter deformer'.format(destDeformer))
        return False

    if not cmds.objectType(destDeformer, isAType='weightGeometryFilter') and not cmds.objectType(destDeformer, isType='blendShape'):
        om.MGlobal.displayError('[pasteComponentWeight] The supplied destination deformer {0} is not a supported deformer type'.format(destDeformer))
        return False

    deformedBy = cmds.deformer(destDeformer, query=True, geometry=True) or []
    if destShape not in deformedBy:
        om.MGlobal.displayError('[pasteComponentWeight] The supplied shape {0} is not deformed by deformer {1}'.format(destShape, destDeformer))
        return False

    deformIndices = cmds.deformer(destDeformer, query=True, geometryIndices=True) or []
    destDeformIndex = deformIndices[deformedBy.index(destShape)]  # @UnusedVariable

    deformerSets = cmds.listConnections(destDeformer, s=False, d=True, type='objectSet')
    destObjectSet = ''
    if deformerSets:
        destObjectSet = deformerSets[0]
    else:
        om.MGlobal.displayError('[pasteComponentWeight] Unable to find the objectSet for deformer {0}'.format(destDeformer))
        return False

    destControlPoints = cmds.ls(destShape + '.controlPoints[*]', fl=True) or []
    destCpCount = len(destControlPoints)
    if not destCpCount:
        raise RuntimeError('[pasteComponentWeight] Unable to retreive the destination controlPoints')

    destMembers = cmds.sets(destObjectSet, query=True) or []
    if not destMembers:
        om.MGlobal.displayWarning('[pasteComponentWeight] The objectSet {0} is empty'.format(destObjectSet))
        return False

    if cmds.objectType(destDeformer, isAType='weightGeometryFilter'):
        destBasePlug = '{0}.weightList[{1}].weights'.format(destDeformer, destDeformIndex)
    elif cmds.objectType(destDeformer, isType='blendShape'):
        destBasePlug = '{0}.inputTarget[{1}].baseWeights'.format(destDeformer, destDeformIndex)
        if destTargetIndex != -1:
            destBasePlug = '{0}.inputTarget[{1}].inputTargetGroup'.format(destDeformer, destDeformIndex)
            multiIndexes = cmds.getAttr(destBasePlug, multiIndices=True) or []
            if multiIndexes:
                if destTargetIndex in multiIndexes:
                    destBasePlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].targetWeights'.format(destDeformer, destDeformIndex, destTargetIndex)
                else:
                    om.MGlobal.displayError('[pasteComponentWeight] Unable to find multiIndices of plug {0}'.format(destBasePlug))
                    return False
            else:
                om.MGlobal.displayError('[pasteComponentWeight] Unable to find multiIndices of plug {0}'.format(destBasePlug))
                return False
    else:
        om.MGlobal.displayError('[pasteComponentWeight] Unsupported deformer {0}'.format(destDeformer))

    if not componentList or not isinstance(componentList, (list, tuple)):
        om.MGlobal.displayError('[pasteComponentWeight] Invalid component list supplied')
        return False

    localClipBoard = weightClipBoard[:]
    if len(componentList) == 1:
        average = sum(localClipBoard) / float(len(localClipBoard))
        if dagLib.isAMesh(destShape):
            cpId = attributeLib.attributeIndexFromPlug(componentList[0], 'vtx')
        elif dagLib.isANurbsCurve(destShape) or dagLib.isABezierCurve(destShape):
            cpId = attributeLib.attributeIndexFromPlug(componentList[0], 'cv')
        elif dagLib.isANurbsSurface(destShape):
            cpId = dagLib.cvToCpIndex(componentList[0])
        elif dagLib.isALattice(destShape):
            cpId = dagLib.ptToIndex(componentList[0])
        else:
            om.MGlobal.displayError('[pasteComponentWeight] Invalid component type')
            return False

        destWeightPlug = '{0}[{1}]'.format(destBasePlug, cpId)
        cmds.setAttr(destWeightPlug, average)

    if len(localClipBoard) == 1:
        w = localClipBoard[0]
        localClipBoard = [w for i in xrange(len(componentList))]

    end = min(len(localClipBoard), len(componentList))

    if isinstance(progressBar, QProgressBar):
        progressBar.setMinimum(0)
        progressBar.setMaximum(end)
        progressBar.setVisible(True)
        progressBar.setFormat('Pasting the weights %p%')
    for i in xrange(0, end):
        if isinstance(progressBar, QProgressBar):
            progressBar.setValue(i)
        component = componentList[i]
        if not cmds.sets(component, isMember=destObjectSet):
            continue

        if dagLib.isAMesh(destShape):
            cpId = attributeLib.attributeIndexFromPlug(component, 'vtx')
        elif dagLib.isANurbsCurve(destShape) or dagLib.isABezierCurve(destShape):
            cpId = attributeLib.attributeIndexFromPlug(component, 'cv')
        elif dagLib.isANurbsSurface(destShape):
            cpId = dagLib.cvToCpIndex(component)
        elif dagLib.isALattice(destShape):
            cpId = dagLib.ptToIndex(component)
        else:
            om.MGlobal.displayError('[copyComponentWeight] Invalid component type')
            return False

        destWeightPlug = '{0}[{1}]'.format(destBasePlug, cpId)
        cmds.setAttr(destWeightPlug, localClipBoard[i])

    if isinstance(progressBar, QProgressBar):
        progressBar.reset()
        progressBar.setVisible(False)

    return success


def copyEdgeLoopWeights(sourceObject, sourceComponentList, destObject, destComponentList, sourceDeformer, destDeformer, sourceTargetIndex=-1, destTargetIndex=-1, tol=mathLib.kFloatEpsilon, verbose=False, progressBar=None):
    """
    Copy the weights from a loop to another loop, work only for polygonal objects
    :param sourceObject: The source detination polygonalobject
    :param sourceEdgeLoop: The source edge loop
    :param destObject: The destination polygonal object
    :param destEdgeLoop: The destination edge loop
    :param sourceDeformer: The source deformer
    :param destDeformer: The destination deformer
    :param sourceTargetIndex: If the source deformer is a blendShape, represent the index of the target
    :param destTargetIndex: If the destination deformer is a blendShape, represent the index of the target
    :param progressBar: The Qt progress bar from an UI
    """
    global weightClipBoard

    success = True

    if not cmds.objExists(sourceObject) or not cmds.objExists(destObject):
        om.MGlobal.displayError('[copyEdgeLoopWeights] The supplied source {0} or destination object {1} does not exist'.format(sourceObject, destObject))
        return False

    sourceShape = dagLib.getFirstShape(sourceObject)
    destShape = dagLib.getFirstShape(destObject)
    if not dagLib.isDeformable(sourceShape) or not dagLib.isDeformable(destShape):
        om.MGlobal.displayError('[copyEdgeLoopWeights] At leat one of the supplied objects is not a deformable shape')
        return False

    sourceComponentList = cmds.filterExpand(sourceComponentList, ex=True, sm=[31, 32, 34]) or []
    if not sourceComponentList:
        om.MGlobal.displayError('[copyEdgeLoopWeights] Invalid source component list supplied')
        return False

    sourceVertices = cmds.polyListComponentConversion(sourceComponentList, toVertex=True)
    if sourceVertices:
        sourceVertices = cmds.filterExpand(sourceVertices, ex=True, sm=31)

    destComponentList = cmds.filterExpand(destComponentList, ex=True, sm=[31, 32, 34]) or []
    if not destComponentList:
        om.MGlobal.displayError('[copyEdgeLoopWeights] Invalid destination component list supplied')
        return False

    destVertices = cmds.polyListComponentConversion(destComponentList, toVertex=True)
    if destVertices:
        destVertices = cmds.filterExpand(destVertices, ex=True, sm=31)

    if not cmds.objExists(sourceDeformer) or not cmds.objExists(destDeformer):
        om.MGlobal.displayError('[copyEdgeLoopWeights] At least one of the supplied deformers is not a blendShape or a weightGeometryFilter deformer'.format(destDeformer))
        return False

    if (not cmds.objectType(sourceDeformer, isAType='weightGeometryFilter') and not cmds.objectType(sourceDeformer, isType='blendShape')) or (not cmds.objectType(destDeformer, isAType='weightGeometryFilter') and not cmds.objectType(destDeformer, isType='blendShape')):
        om.MGlobal.displayError('[copyEdgeLoopWeights] The supplied source and/or deformer are not a supported deformer type')
        return False
    # test source
    deformedBy = cmds.deformer(sourceDeformer, query=True, geometry=True) or []
    if sourceShape not in deformedBy:
        om.MGlobal.displayError('[copyEdgeLoopWeights] The supplied shape {0} is not deformed by deformer {1}'.format(sourceShape, sourceDeformer))
        return False

    deformIndices = cmds.deformer(sourceDeformer, query=True, geometryIndices=True) or []
    sourceDeformIndex = deformIndices[deformedBy.index(sourceShape)]  # @UnusedVariable

    deformerSets = cmds.listConnections(destDeformer, s=False, d=True, type='objectSet')
    sourceObjectSet = ''
    if deformerSets:
        sourceObjectSet = deformerSets[0]
    else:
        om.MGlobal.displayError('[copyEdgeLoopWeights] Unable to find the objectSet for deformer {0}'.format(sourceDeformer))
        return False

    sourceControlPoints = cmds.ls(sourceShape + '.controlPoints[*]', fl=True) or []
    sourceCpCount = len(sourceControlPoints)
    if not sourceCpCount:
        raise RuntimeError('[copyEdgeLoopWeights] Unable to retreive the destination controlPoints')

    sourcePositions = cmds.xform(sourceVertices, q=True, ws=True, t=True) or []
    sourcePositions = zip(sourcePositions[::3], sourcePositions[1::3], sourcePositions[2::3])

    sourceMembers = cmds.sets(sourceObjectSet, query=True) or []
    if not sourceMembers:
        om.MGlobal.displayWarning('[copyEdgeLoopWeights] The objectSet {0} is empty'.format(sourceObjectSet))
        return False

    if cmds.objectType(sourceDeformer, isAType='weightGeometryFilter'):
        sourceBasePlug = '{0}.weightList[{1}].weights'.format(sourceDeformer, sourceDeformIndex)
    elif cmds.objectType(sourceDeformer, isType='blendShape'):
        sourceBasePlug = '{0}.inputTarget[{1}].baseWeights'.format(sourceDeformer, sourceDeformIndex)
        if sourceTargetIndex != -1:
            sourceBasePlug = '{0}.inputTarget[{1}].inputTargetGroup'.format(sourceDeformer, sourceDeformIndex)
            multiIndexes = cmds.getAttr(sourceBasePlug, multiIndices=True) or []
            if multiIndexes:
                if sourceTargetIndex in multiIndexes:
                    sourceBasePlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].targetWeights'.format(destDeformer, sourceDeformIndex, sourceTargetIndex)
                else:
                    om.MGlobal.displayError('[copyEdgeLoopWeights] Unable to find multiIndices of plug {0}'.format(sourceBasePlug))
                    return False
            else:
                om.MGlobal.displayError('[copyEdgeLoopWeights] Unable to find multiIndices of plug {0}'.format(sourceBasePlug))
                return False
    else:
        om.MGlobal.displayError('[copyEdgeLoopWeights] Unsupported deformer {0}'.format(sourceDeformer))

    # test destination
    deformedBy = cmds.deformer(destDeformer, query=True, geometry=True) or []
    if destShape not in deformedBy:
        om.MGlobal.displayError('[copyEdgeLoopWeights] The supplied shape {0} is not deformed by deformer {1}'.format(destShape, destDeformer))
        return False

    deformIndices = cmds.deformer(destDeformer, query=True, geometryIndices=True) or []
    destDeformIndex = deformIndices[deformedBy.index(destShape)]  # @UnusedVariable

    deformerSets = cmds.listConnections(destDeformer, s=False, d=True, type='objectSet')
    destObjectSet = ''
    if deformerSets:
        destObjectSet = deformerSets[0]
    else:
        om.MGlobal.displayError('[copyEdgeLoopWeights] Unable to find the objectSet for deformer {0}'.format(destDeformer))
        return False

    destControlPoints = cmds.ls(destShape + '.controlPoints[*]', fl=True) or []
    destCpCount = len(destControlPoints)
    if not destCpCount:
        raise RuntimeError('[copyEdgeLoopWeights] Unable to retreive the destination controlPoints')

    destPositions = cmds.xform(destVertices, q=True, ws=True, t=True) or []
    destPositions = zip(destPositions[::3], destPositions[1::3], destPositions[2::3])

    destMembers = cmds.sets(destObjectSet, query=True) or []
    if not destMembers:
        om.MGlobal.displayWarning('[copyEdgeLoopWeights] The objectSet {0} is empty'.format(destObjectSet))
        return False

    if cmds.objectType(destDeformer, isAType='weightGeometryFilter'):
        destBasePlug = '{0}.weightList[{1}].weights'.format(destDeformer, destDeformIndex)
    elif cmds.objectType(destDeformer, isType='blendShape'):
        destBasePlug = '{0}.inputTarget[{1}].baseWeights'.format(destDeformer, destDeformIndex)
        if destTargetIndex != -1:
            destBasePlug = '{0}.inputTarget[{1}].inputTargetGroup'.format(destDeformer, destDeformIndex)
            multiIndexes = cmds.getAttr(destBasePlug, multiIndices=True) or []
            if multiIndexes:
                if destTargetIndex in multiIndexes:
                    destBasePlug = '{0}.inputTarget[{1}].inputTargetGroup[{2}].targetWeights'.format(destDeformer, destDeformIndex, destTargetIndex)
                else:
                    om.MGlobal.displayError('[copyEdgeLoopWeights] Unable to find multiIndices of plug {0}'.format(destBasePlug))
                    return False
            else:
                om.MGlobal.displayError('[copyEdgeLoopWeights] Unable to find multiIndices of plug {0}'.format(destBasePlug))
                return False
    else:
        om.MGlobal.displayError('[copyEdgeLoopWeights] Unsupported deformer {0}'.format(destDeformer))

    if len(sourceVertices) == 1 or len(destVertices) == 1:
        copyComponentWeight(sourceObject, sourceDeformer, componentList=sourceVertices, sourceTargetIndex=sourceTargetIndex, progressBar=None)
        pasteComponentWeight(destObject, destDeformer, componentList=destVertices, destTargetIndex=destTargetIndex, progressBar=None)
    elif len(sourceVertices) > 1 and len(destVertices) > 1:
        end = min(len(sourceVertices), len(destVertices))
        for i in xrange(end):
            sourceVertice = sourceVertices[i]
            if verbose:
                cmds.select(sourceVertice)
                cmds.refresh()
            if isinstance(progressBar, QProgressBar):
                progressBar.setValue(i)
            pos = om.MPoint(sourcePositions[i])
            closest = None
            closestDist = -1.0

            for j, destVertice in enumerate(destVertices):
                position = destPositions[j]
                length = (om.MPoint(position) - pos).length()

                # Now if we are closer, or if first round, store...
                if length < closestDist or not closest:
                    closest = destVertice
                    closestDist = length

                    if verbose:
                        cmds.select(closest, destVertice)
                        cmds.refresh()

            #  Now we have a closest point..but make sure it is within threshold
            #
            if closestDist > tol and tol >= 0.0:  # The closest match was not close enough....neg tol means ignore tolerance
                continue

            copyComponentWeight(sourceObject, sourceDeformer, componentList=[sourceVertice], sourceTargetIndex=sourceTargetIndex, progressBar=None)
            pasteComponentWeight(destObject, destDeformer, componentList=[closest], destTargetIndex=destTargetIndex, progressBar=None)

    return success














