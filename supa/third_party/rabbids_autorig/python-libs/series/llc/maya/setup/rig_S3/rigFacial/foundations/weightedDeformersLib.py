# -*- coding: utf-8 -*-
'''
Created on 5 nov. 2015

@author: ogeorges

Module to handle the sticky cluster creation
:TODO: Object space for the loading/copy/mirror
'''
import json
import re
import os.path
from collections import OrderedDict
from maya.api.OpenMaya import MGlobal, MPoint, MVector
from maya import OpenMaya

from uas.common.ui.qt_abstraction import QProgressBar

import maya.cmds as cmds
import attributeLib, dagLib, dgLib, mathLib, openMayaUtils, meshLib
from decorators import time_usage


__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2014 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


@time_usage
def saveDeformerWeights(deformer, shape, filename, componentList=None, pruneDeformer=False, pruneThreshold=0.01, production='LLC3', version='0.1b', progressBar=None):
    """
    Save the painted weigth of a weightGeometryFilter deformer
    :param deformer: the deformer from where the weights are saved
    :param shape: The deformed shape
    :param filename: the weight file
    :param componentList: A selection of controlPoints
    :param pruneDeformer: If The weihgts under pruneThreshold are considered nul
    :param pruneThreshold: Value below which a weight is is not saved
    :param progressBar: QT progressBar
    :rtyp boolean
    """
    print 'COUCOU'
    print 'progress bar:', progressBar
    if '' == filename:
        MGlobal.displayError('[saveDeformerWeights] The filename {0} is invalid'.format(filename))
        return

    result = 'Yes'
    if os.path.exists(filename):
        result = cmds.confirmDialog(title='Save deformer weights', icon='critical', messageAlign='center', message=('The file {0} already exist,\noverwrite Yes/No'.format(filename)), button=('Yes', 'No'), defaultButton='No', cancelButton='No', dismissString='No')

    if result != 'Yes':
        return False

    if not cmds.objExists(deformer) or not cmds.objectType(deformer, isAType='weightGeometryFilter'):
        MGlobal.displayError('[saveDeformerWeights] The supplied source deformer {0} is not a weightGeometryFilter deformer'.format(deformer))
        return False

    if not cmds.objExists(shape):
        MGlobal.displayError('[saveDeformerWeights] The supplied shape {0} does not exist'.format(shape))
        return False

    shape = dagLib.getFirstShape(shape)
    if not dagLib.isDeformable(shape):
        MGlobal.displayError('[saveDeformerWeights] The supplied shape {0} is not a deformable shape'.format(shape))
        return False

    deformedBy = cmds.deformer(deformer, query=True, geometry=True) or []
    if shape not in deformedBy:
        MGlobal.displayError('[saveDeformerWeights] The supplied shape {0} is not deformed by deformer {1}'.format(shape, deformer))
        return False

    deformerSets = cmds.listConnections(deformer, s=False, d=True, type='objectSet')
    objectSet = ''
    if deformerSets:
        objectSet = deformerSets[0]
    else:
        MGlobal.displayError('[saveDeformerWeights] Unable to find the objectSet for deformer {0}'.format(deformer))
        return False

    members = cmds.sets(objectSet, query=True) or []
    if not members:
        MGlobal.displayWarning('[saveDeformerWeights] The objectSet {0} is empty'.format(objectSet))
        return False

    members = cmds.ls(members, fl=True) or []
    # ensure that no deformer influence the geometry
    #
    dgLib.setDeformersChainEnvelop(shape, .0, excludeList=None)

    controlPoints = cmds.ls(shape + '.controlPoints[*]', fl=True) or []
    positions = cmds.xform('{0}.controlPoints[*]'.format(shape), q=True, ws=True, t=True) or []
    positions = zip(positions[::3], positions[1::3], positions[2::3])

    if isinstance(progressBar, QProgressBar):
        print 'show pgb'
        progressBar.setMinimum(0)
        progressBar.setMaximum(len(members))
        progressBar.setVisible(True)
    count = 0

    weights = OrderedDict()
    weights['__class__'] = 'weightGeometryFilter'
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

        value = .0
        values = cmds.percent(deformer, controlPoint, query=True, value=True) or []
        if values:
            value = values[0]

        if pruneDeformer:
            if value < pruneThreshold:
                continue

        component = OrderedDict()
        component['cpId'] = cp
        component['worldPos'] = positions[idx]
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
def loadDeformerWeights(deformer, shape, filename, componentList=None, cleanMemberShip=True, roundTo=5, method='Point order', tolerance=.001, verbose=False, progressBar=None):
    """
    Load the painted weigth of a wire
    :param deformer: the deformer where the weights are loaded
    :param shape: The deformed shape
    :param filename: the weight file
    :param componentList: A selection of controlPoints
    :param cleanMemberShip: boolean, il the membership of the cluster is clear before applying the new weights
    :param roundTo: round the weights to rounTo decimal
    :param method: 'Point order', 'Closest component', 'Barycentric coords', 'Generalized barycentric coords'. The 'Barycentric coords' and 'Generalized barycentric coords' methods works only on mesh shape
    :param tolerance: used by 'Closest component' method to search the matching components
    :param verbose: debug infos
    :param progressBar: QT progressBar
    :rtyp boolean
    """
    if not cmds.objExists(deformer) or not cmds.objectType(deformer, isAType='weightGeometryFilter'):
        MGlobal.displayError('[loadDeformerWeights] The supplied source loadDeformerWeights {0} is not a weightGeometryFilter deformer'.format(deformer))
        return False

    if not cmds.objExists(shape):
        MGlobal.displayError('[loadDeformerWeights] The supplied shape {0} does not exist'.format(shape))
        return False

    shape = dagLib.getFirstShape(shape)
    if not dagLib.isDeformable(shape):
        MGlobal.displayError('[loadDeformerWeights] The supplied shape {0} is not a deformable shape'.format(shape))
        return False

    shapeType = cmds.nodeType(shape)
    if shapeType != 'mesh' and (method == 'Barycentric coords' or method == 'Generalized barycentric coords'):
        MGlobal.displayError("[loadDeformerWeights] The method {0} can't be used on shape of type {1}".format(method, shapeType))
        return False

    if not os.path.exists(filename):
        MGlobal.displayError('[loadDeformerWeights] The filename {0} does not exist'.format(filename))
        return False

    with open(filename, 'r') as jsonFile:
        deformerWeights = json.load(jsonFile)
        if '__class__' not in deformerWeights or (deformerWeights['__class__'] != 'weightGeometryFilter' and deformerWeights['__class__'] != 'blendShape'):
            MGlobal.displayError('[loadDeformerWeights] Unable to determine the file type')
            return False

        if 'deformerType' in deformerWeights:
            fileDeformerType = deformerWeights['deformerType']
            deformerType = cmds.nodeType(deformer)
            if fileDeformerType != deformerType:
                if cmds.objectType(deformer, isAType='weightGeometryFilter') or cmds.objectType(deformer, isType='blendShape'):
                    MGlobal.displayWarning('[loadDeformerWeights] A "{0}" deformer is going to be loaded on a "{1}" deformer, both the types are compatible and derivated from "weightGeometryFilter" or "blendShape"'.format(deformerType, fileDeformerType))
                else:
                    MGlobal.displayError('[loadDeformerWeights] A "{0}" deformer is going to be loaded on a "{1}" deformer, the types are not compatible, loading operation aborted'.format(deformerType, fileDeformerType))
                    return False

        if 'shapeType' not in deformerWeights:
            MGlobal.displayError('[loadDeformerWeights] Unable to determine the shape type registered in the weight file')
            return
        else:
            if shapeType != deformerWeights['shapeType']:
                MGlobal.displayError('[loadDeformerWeights] The shape type registered in the weight file and the supplied shape {0} are not compatible'.format(shape))
                return False

        if 'components' not in deformerWeights:
            MGlobal.displayError('[loadDeformerWeights] Unable to load components')
            return False

        components = deformerWeights['components']

        deformerSets = cmds.listConnections(deformer, s=False, d=True, type='objectSet')
        objectSet = None
        if deformerSets:
            objectSet = deformerSets[0]
        else:
            MGlobal.displayError('[loadDeformerWeights] Unable to find the object set')
            return False

        if method == 'Barycentric coords' or method == 'Generalized barycentric coords':
            if 'meshData' in deformerWeights:
                meshData = meshLib.MeshData()
                meshData.setMeshData(deformerWeights['meshData'])
                sourceShape = meshData.createMesh()
                interpolationMap = meshLib.buildBarycentricInterpolationMap(sourceShape, shape, method=method, progressBar=progressBar)
                cmds.delete(dagLib.getFirstTransform(sourceShape))
            else:
                MGlobal.displayError('[loadDeformerWeights] MeshData have not been recorded in the file, unable to build the interpolation map')
                return False

        # ensure that no deformer influence the geometry
        #
        dgLib.setDeformersChainEnvelop(shape, .0, excludeList=None)

        controlPoints = cmds.ls(shape + '.controlPoints[*]', fl=True) or []
        positions = []
        if method == 'Closest component':
            positions = cmds.xform('{0}.controlPoints[*]'.format(shape), q=True, ws=True, t=True) or []
            positions = zip(positions[::3], positions[1::3], positions[2::3])

        if cleanMemberShip:
            if not controlPoints:
                controlPoints = cmds.ls(shape + '.controlPoints[*]', fl=True) or []
            try:
                cmds.sets(controlPoints, remove=objectSet)
            except:
                pass

        members = cmds.sets(objectSet, query=True) or []
        if members:
            members = cmds.ls(members, fl=True) or []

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

            if not cleanMemberShip and not cmds.sets(cp, isMember=objectSet):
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
            elif method == 'Closest component':
                pos = MPoint(positions[index])

                sIdxClosest = None
                closestDist = -1.0

                for sIdx in components:
                    position = components[sIdx]['worldPos']
                    length = (MPoint(position) - pos).length()

                    # Now if we are closer, or if first round, store...
                    if length < closestDist or not sIdxClosest:
                        sIdxClosest = sIdx
                        closestDist = length

                #  Now we have a closest point..but make sure it is within threshold
                #
                if closestDist > tolerance and tolerance >= 0.0:  # The closest match was not close enough....neg tol means ignore tolerance
                    if verbose:
                        MGlobal.displayWarning('[loadSkinClusterWeights] ControlPoint {0} distance {1} is out of tolerance {2} for closest component INDEX {3} in the file'.format(cp, closestDist, tolerance, sIdxClosest))

                    count += 1
                    if isinstance(progressBar, QProgressBar):
                        progressBar.setValue(count)
                    continue

                if verbose:
                    MGlobal.displayWarning('[loadSkinClusterWeights] ControlPoint {0} matches {1} (Internal Index {2})'.format(cp, components[sIdxClosest]['cpId'], sIdxClosest))

                weight = components[sIdxClosest]['weight']
            elif method == 'Barycentric coords' or method == 'Generalized barycentric coords':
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

            if not cmds.sets(cp, isMember=objectSet):
                cmds.sets(cp, edit=True, forceElement=objectSet)

            weight = round(weight, roundTo)
            cmds.percent(deformer, cp, value=weight)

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
def smoothDeformerWeights(deformer, deformableDag, componentList=None, distanceWeighted=False, iterations=1, threshold=0.01, verbose=False, progressBar=None):
    """
    Smooth the weight of the controlPoints of a skin deformed shape
    :param deformableDag: The skinned dag
    :param deformer: the deformer to work on
    :param componentList: A selection of controlPoints
    :param distanceWeighted: weight the values based on the distance between connected points
    :param iterations: How many times the algo is applied
    :param threshold: Under this value, the weight is considered .0
    :param verbose: Debug info
    """
    iterations = max(1, iterations)  # ensure that there is at least one iteration
    success = True
    if not cmds.objExists(deformer) or not cmds.objectType(deformer, isAType='weightGeometryFilter'):
        MGlobal.displayError('[smoothDeformerWeights] The supplied source deformer {0} is not a weightGeometryFilter deformer'.format(deformer))
        return False

    if not cmds.objExists(deformableDag):
        MGlobal.displayError('[smoothDeformerWeights] The supplied shape {0} does not exist'.format(deformableDag))
        return False

    shape = dagLib.getFirstShape(deformableDag)
    if not dagLib.isDeformable(shape):
        MGlobal.displayError('[smoothDeformerWeights] The supplied shape {0} is not a deformable shape'.format(shape))
        return False

    deformedBy = cmds.deformer(deformer, query=True, geometry=True) or []
    if shape not in deformedBy:
        MGlobal.displayError('[smoothDeformerWeights] The supplied shape {0} is not deformed by deformer {1}'.format(shape, deformer))
        return False

    deformIndices = cmds.deformer(deformer, query=True, geometryIndices=True) or []
    deformIndex = deformIndices[deformedBy.index(shape)]

    deformerSets = cmds.listConnections(deformer, s=False, d=True, type='objectSet')
    objectSet = ''
    if deformerSets:
        objectSet = deformerSets[0]
    else:
        MGlobal.displayError('[smoothDeformerWeights] Unable to find the objectSet for deformer {0}'.format(deformer))
        return False

    members = cmds.sets(objectSet, query=True) or []
    if not members:
        MGlobal.displayWarning('[smoothDeformerWeights] The objectSet {0} is empty'.format(objectSet))
        return False

    # ensure that no deformer influence the geometry, usefull for the distance weighted method
    #
    dgLib.setDeformersChainEnvelop(shape, .0, excludeList=None)

    members = cmds.ls(members, fl=True) or []
    controlPoints = cmds.ls(shape + '.controlPoints[*]', fl=True) or []
    cpCount = len(controlPoints)
    if not cpCount:
        raise RuntimeError('[smoothDeformerWeights] Unable to retreive the controlPoints')
    positions = cmds.xform(shape + '.controlPoints[*]', query=True, ws=True, t=True) or []
    positions = zip(positions[::3], positions[1::3], positions[2::3])
    values = cmds.percent(deformer, controlPoints, query=True, value=True) or []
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
            value = values[i]
        weighting.append(value)
        if distanceWeighted:
            connectedCpIndexes = neighborhoodConnectivity[i]
            connectedCpIndexes.append(i)  # Add the current index
            distances = []
            currentPos = MPoint(positions[i])
            for connectedCpIndex in connectedCpIndexes:
                connectedPos = MPoint(positions[connectedCpIndex])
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
    cmds.setAttr('{0}.weightList[{1}].weights[0:{2}]'.format(deformer, deformIndex, (len(weighting) - 1)), *weighting)

###############################################################################
#     if isinstance(progressBar, QProgressBar):
#         progressBar.setMaximum(len(weighting))
#         progressBar.setFormat('Re-applying weights %p%')
#     count = 0
#     for index, weight in enumerate(weighting):
#         cmds.percent(deformer, controlPoints[index], v=weight)
#         count += 1
#         if isinstance(progressBar, QProgressBar):
#             progressBar.setValue(count)
#
#     if isinstance(progressBar, QProgressBar):
#         progressBar.reset()
#         progressBar.setVisible(False)
###############################################################################

    # restore the deformers env
    #
    dgLib.setDeformersChainEnvelop(shape, 1.0, excludeList=None)

    return success


@time_usage
def copyDeformerWeights(sourceObject, sourceDeformer, destinationObject, destinationDeformer,
                        componentList=None, method='Generalized barycentric coords', tolerance=.001,
                        noMirror=True, mirrorMode='YZ', mirrorInverse=False,
                        verbose=False, progressBar=None):
    """
    Copy the weights of deformer source to deformer dest
    :param sourceObject: The source deformable object
    :param sourceDeformer: The source deformer
    :param destinationObject: The destination deformable object
    :param destinationDeformer: The destination deformer
    :param method: 'Point order', 'Closest component', 'Barycentric coords', 'Generalized barycentric coords'. The 'Barycentric coords' and 'Generalized barycentric coords' methods works only on mesh shape
    :param smooth: Apply a laplacian smooth after the copy
    """
    success = True
    if not cmds.objExists(sourceDeformer) or not cmds.objectType(sourceDeformer, isAType='weightGeometryFilter'):
        MGlobal.displayError('[copyDeformerWeights] The supplied source deformer {0} is not a weightGeometryFilter deformer'.format(sourceDeformer))
        return False

    if not cmds.objExists(destinationDeformer) or not cmds.objectType(destinationDeformer, isAType='weightGeometryFilter'):
        MGlobal.displayError('[copyDeformerWeights] The supplied destination deformer {0} is not a weightGeometryFilter deformer'.format(destinationDeformer))
        return False

    sourceShape = dagLib.getFirstShape(sourceObject)
    if not dagLib.isDeformable(sourceShape):
        MGlobal.displayError('[copyDeformerWeights] The supplied shape {0} is not a deformable shape'.format(sourceShape))
        return False

    destinationShape = dagLib.getFirstShape(destinationObject)
    if not dagLib.isDeformable(destinationShape):
        MGlobal.displayError('[copyDeformerWeights] The supplied shape {0} is not a deformable shape'.format(destinationShape))
        return False

    sourceNodeType = cmds.nodeType(sourceShape)
    if not cmds.objectType(destinationShape, isAType=sourceNodeType):
        MGlobal.displayError('[copyDeformerWeights] The destination shape {0} must have the same type as the source shape, or a derivated type')
        return False

    if (method == 'Barycentric coords' or method == 'Generalized barycentric coords') and sourceNodeType != 'mesh':
        MGlobal.displayError('[copyDeformerWeights] The source and detination shape must be of type mesh in order to use method {0}, use closest point method in place'.format(method))
        return False

    deformedBy = cmds.deformer(sourceDeformer, query=True, geometry=True) or []
    if sourceShape not in deformedBy:
        MGlobal.displayError('[copyDeformerWeights] The supplied shape {0} is not deformed by deformer {1}'.format(sourceShape, sourceDeformer))
        return False

    deformIndices = cmds.deformer(sourceDeformer, query=True, geometryIndices=True) or []
    sourceDeformIndex = deformIndices[deformedBy.index(sourceShape)]  # @UnusedVariable

    deformedBy = cmds.deformer(destinationDeformer, query=True, geometry=True) or []
    if destinationShape not in deformedBy:
        MGlobal.displayWarning('[copyDeformerWeights] The supplied shape {0} is not yet deformed by deformer {1}'.format(destinationShape, destinationDeformer))
        cmds.deformer(destinationDeformer, edit=True, geometry=destinationShape)

    deformedBy = cmds.deformer(destinationDeformer, query=True, geometry=True) or []
    deformIndices = cmds.deformer(destinationDeformer, query=True, geometryIndices=True) or []
    destinationDeformIndex = deformIndices[deformedBy.index(destinationShape)]

    deformerSets = cmds.listConnections(sourceDeformer, s=False, d=True, type='objectSet')
    sourceObjectSet = ''
    if deformerSets:
        sourceObjectSet = deformerSets[0]
    else:
        MGlobal.displayError('[copyDeformerWeights] Unable to find the objectSet for deformer {0}'.format(sourceDeformer))
        return False

    sourceControlPoints = cmds.ls(sourceShape + '.controlPoints[*]', fl=True) or []
    sourceCpCount = len(sourceControlPoints)
    if not sourceCpCount:
        raise RuntimeError('[copyDeformerWeights] Unable to retreive the source controlPoints')

    sourceMembers = cmds.sets(sourceObjectSet, query=True) or []
    if not sourceMembers:
        MGlobal.displayWarning('[copyDeformerWeights] The objectSet {0} is empty'.format(sourceObjectSet))
        return False

    deformerSets = cmds.listConnections(destinationDeformer, s=False, d=True, type='objectSet')
    destinationObjectSet = ''
    if deformerSets:
        destinationObjectSet = deformerSets[0]
    else:
        MGlobal.displayError('[copyDeformerWeights] Unable to find the objectSet for deformer {0}'.format(destinationDeformer))
        return False

    destControlPoints = cmds.ls(destinationShape + '.controlPoints[*]', fl=True) or []
    destCpCount = len(destControlPoints)
    if not destCpCount:
        raise RuntimeError('[copyDeformerWeights] Unable to retreive the destination controlPoints')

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
                raise RuntimeError('[copyDeformerWeights] Invalid mirror mode {0}'.format(mirrorMode))

            if not mirrorInverse:
                if not (coord < mathLib.kDoubleEpsilon):  # We test negative coordinates because the barycentric map has been built mirrored
                    continue
            else:
                if not (coord > -mathLib.kDoubleEpsilon):
                    continue

        if method == 'Point order':
            sourceAttribute = attributeLib.baseAttributeName(destCp)
            sourceCpId = destCpId
            sourceCp = '{0}.{1}[{2}]'.format(sourceObject, sourceAttribute, sourceCpId)
            if cmds.objExists(sourceCp):
                if cmds.sets(sourceCp, isMember=sourceObjectSet):
                    values = cmds.percent(sourceDeformer, sourceCp, query=True, value=True) or []
                    if values:
                        weight = values[0]
        elif method == 'Closest component':
            pos = MPoint(destPositions[destCpId])
            if not noMirror:
                mirrorVector = MVector.kOneVector
                mirrorAxis = {'XY': MVector.kZnegAxisVector, 'YZ': MVector.kXnegAxisVector, 'XZ': MVector.kYnegAxisVector}
                if mirrorMode not in mirrorAxis:
                    raise ValueError('[copyDeformerWeights] Invalid mirror mode {0}'.format(mirrorMode))

                if mirrorMode == 'XY':
                    mirrorVector = MVector(mirrorVector.x, mirrorVector.y, mirrorAxis[mirrorMode].z)
                elif mirrorMode == 'YZ':
                    mirrorVector = MVector(mirrorAxis[mirrorMode].x, mirrorVector.y, mirrorVector.z)
                elif mirrorMode == 'XZ':
                    mirrorVector = MVector(mirrorVector.x, mirrorAxis[mirrorMode].y, mirrorVector.z)

                pos = MPoint((mirrorVector.x * pos.x), (mirrorVector.y * pos.y), (mirrorVector.z * pos.z))

            idxClosest = -1
            closestDist = -1.0

            for idx, position in enumerate(sourcePositions):
                length = (MPoint(position) - pos).length()

                # Now if we are closer, or if first round, store...
                #
                if length < closestDist or idxClosest == -1:
                    idxClosest = idx
                    closestDist = length

            #  Now we have a closest point..but make sure it is within threshold
            #
            if closestDist > tolerance and tolerance >= 0.0:  # The closest match was not close enough....neg tol means ignore tolerance
                if verbose:
                    MGlobal.displayWarning('[copyDeformerWeights] component {0} distance {1} is out of tolerance {2} for closest point INDEX {3}'.format(sourceControlPoints[idxClosest], closestDist, tolerance, idxClosest))

                count += 1
                if isinstance(progressBar, QProgressBar):
                    progressBar.setValue(count)

                continue

            if verbose:
                MGlobal.displayWarning('[loadDeformerWeights] ControlPoint {0} matches {1} (Internal Index {2})'.format(sourceControlPoints[idxClosest], destCp, idxClosest))

            if cmds.sets(sourceControlPoints[idxClosest], isMember=sourceObjectSet):
                values = cmds.percent(sourceDeformer, sourceControlPoints[idxClosest], query=True, value=True) or []
                if values:
                    weight = values[0]
        elif method == 'Barycentric coords' or method == 'Generalized barycentric coords':
            if destCpId in interpolationMap:
                sumBcWeights = .0
                weightsForId = .0
                for sourceId, w, d in interpolationMap[destCpId]:  # @UnusedVariable
                    sourceCp = '{0}.vtx[{1}]'.format(sourceObject, sourceId)
                    value = .0
                    if cmds.sets(sourceCp, isMember=sourceObjectSet):
                        values = cmds.percent(sourceDeformer, sourceCp, query=True, v=True) or []
                        if values:
                            value = values[0]

                    value *= w
                    weightsForId += value
                    sumBcWeights += w

                if sumBcWeights:
                    weight = weightsForId / sumBcWeights

        weights.append(weight)

        # modif to set the weight during the loop
        #
        cmds.setAttr('{0}.weightList[{1}].weights[{2}]'.format(destinationDeformer, destinationDeformIndex, destCpId), weight)

        count += 1
        if isinstance(progressBar, QProgressBar):
            progressBar.setValue(count)

    if isinstance(progressBar, QProgressBar):
        progressBar.reset()
        progressBar.setVisible(False)

    # Now re-applying the weights
    #
    # cmds.setAttr('{0}.weightList[{1}].weights[0:{2}]'.format(destinationDeformer, destinationDeformIndex, (len(weights) - 1)), *weights)

    # restore the deformers env
    #
    dgLib.setDeformersChainEnvelop(sourceShape, 1.0, excludeList=None)
    dgLib.setDeformersChainEnvelop(destinationShape, 1.0, excludeList=None)

    return success











