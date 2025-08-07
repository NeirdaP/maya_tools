# -*- coding: utf-8 -*-
'''
Created on 8 oct. 2014

@author: ogeorges
'''
import maya.cmds as cmds
import dgLib, attributeLib, dagLib
from series.llc.maya.setup.rig_S3.rigFacial import genericTools


__author__ = 'Olivier Georges'
__copyright__ = 'Copyright (C) 2014 - UBISOFT MOTION PICTURES'
__maintainer__ = 'Olivier Georges'
__email__ = 'olivier.georges@ubisoft.com'
__status__ = 'Alpha 0.1'
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


# Constraints functions
#
def getConstraints(nodeOrPlug):
    '''Procedure getConstraints return all the constraints connected to the supplied node.
    @type nodeOrPlug: string
    @param nodeOrPlug: The node or plug to test
    @rtype: list
    @return: The constraints connected upstream the supplied node or plug
    '''
    constraints = []
    if cmds.objExists(nodeOrPlug):
        node = attributeLib.nodeFromPlug(nodeOrPlug)
        attribute = attributeLib.attributeFromPlug(nodeOrPlug)
        constraintList = []
        if node == nodeOrPlug:
            constraintList = cmds.listConnections(node, source=True, destination=False, type='constraint')
            # perhaps there is a pairBlend node between the constraint and the constrained
            #
            pairBlends = []
            pairBlends = getPairBlends(node, True, False)  # Empty list if no pairBlends
            if pairBlends:
                for i in range(len(pairBlends)):
                    pairBlend = pairBlends[i]
                    cnst = []
                    cnst = getConstraints(pairBlend)  # Empty list if no constraints
                    if(cnst):
                        if constraintList is not None:
                            constraintList.extend(cnst)
                        else:
                            constraintList = cnst

            if constraintList is not None:
                constraintList = list(set(constraintList))  # Removes duplicates with a set

        if not constraintList:  # A plug has been supplied
            attrList = []
            if attribute != '':
                if(attributeLib.checkNodeAttribute(node, attribute)):
                    attrList = attributeLib.expandAttribute(node, attribute, True)
                else:
                    cmds.error('[getConstraints] There is no attribute named %s on node %s' % (attribute, node))
                    return constraints

                for attribute in attrList:
                    plug = node + '.' + attribute
                    constraintList = cmds.listConnections(plug, source=True, destination=False, type='constraint')
                    # perhaps there is a pairBlend node between the constraint and the constrained
                    pairBlends = getPairBlends(plug, True, False)
                    if(pairBlends):
                        for i in range(len(pairBlends)):
                            pairBlend = pairBlends[i]
                            cnst = getConstraints(pairBlend)
                            if(cnst):
                                if(constraintList is not None):
                                    constraintList.extend(cnst)
                                else:
                                    constraintList = cnst
        result = list(set(constraintList))
    else:
        cmds.error('[getConstraints] Node or plug %s does not exist' % nodeOrPlug)

    return result


def getPairBlends(nodeOrPlug, upstream=True, downstream=False):
    '''Procedure getPairBlends return all the pairBlend connected to the supplied node.
    @type nodeOrPlug: string
    @param nodeOrPlug: The node or plug to test
    @type upstream: boolean
    @param upstream: Only the upstream pairBlens will be returned (default=True)
    @type downstream: boolean
    @param downstream: Only the downstream pairBlens will be returned (default=False)
    @rtype: list
    @return: The pairBlends connected upstream and/or downstream
    '''
    result = []
    if(cmds.objExists(nodeOrPlug)):
        node = attributeLib.nodeFromPlug(nodeOrPlug)
        attr = attributeLib.attributeFromPlug(nodeOrPlug)
        pairBlendList = []
        if(node == nodeOrPlug):  # A node has been supplied
            pairBlendList = cmds.listConnections(nodeOrPlug, source=upstream, destination=downstream, type='pairBlend')
            if(pairBlendList is not None):
                result.extend(pairBlendList)

        if(not len(result)):
            attrList = []
            if(attr != ''):
                if(attributeLib.checkNodeAttribute(node, attr)):
                    attrList = attributeLib.expandAttribute(node, attr, True, False)  # If a double3 has been passed, look for the double3's leaves
                else:
                    cmds.error('[getPairBlends] There is no attribute named %s on node %s' % (attr, node))
                    return result

                for attr in attrList:
                    plug = node + '.' + attr
                    pairBlendList = cmds.listConnections(plug, source=upstream, destination=downstream, type='pairBlend')
                    if pairBlendList is not None:
                        result.extend(pairBlendList)

        result = list(set(result))

    else:
        cmds.error('[getPairBlends] Node or plug %s does not exist' % nodeOrPlug)

    return result


def isConstraint(node):
    '''Procedure isConstraint return True if the supplied node is of type constraint or derivated.
    @type node: string
    @param node: The node to test
    @rtype: boolean
    @return: True if node is a constraint or derivated type
    '''
    isConstraint = False
    if not cmds.objExists(node):
        return isConstraint

    isConstraint = cmds.objectType(node, isAType='constraint')
    return isConstraint


def getConstrained(constraint, returnPlug=False):
    '''Procedure getConstrained return the dagNode constrained by this constraint.
    @type constraint: string
    @param constraint: The constraint to test
    @type returnPlug: boolean
    @param returnPlug: If True return the plug (eg: dagNode.translateX .. dagNode.scaleY) or only the node if False
    @rtype: list
    @return: The list of dagNode constrained
    '''
    result = []
    if(isConstraint(constraint)):
        cnstType = cmds.nodeType(constraint)
        cAttr = []  # Known constraints attributes from maya constraints nodes
        if(cnstType == 'parentConstraint'):
            cAttr = ['constraintTranslate', 'constraintRotate']
        elif(cnstType == 'poleVectorConstraint' or cnstType == 'pointConstraint'):
            cAttr = ['constraintTranslate']
        elif(cnstType == 'lookAt' or
             cnstType == 'aimConstraint' or
             cnstType == 'orientConstraint' or
             cnstType == 'tangentConstraint' or
             cnstType == 'normalConstraint'):
            cAttr = ['constraintRotate']
        elif(cnstType == 'scaleConstraint'):
            cAttr = ['constraintScale']
        elif(cnstType == 'geometryConstraint'):
            cAttr = ['constraintGeometry']
        else:
            print('[getConstrained] Unknown constraint type %s' % cnstType)

        attrList = []
        for attr in cAttr:
            attrList.extend(
                attributeLib.expandAttribute(constraint, attr, True))

        for i in range(len(attrList)):
            attr = attrList[i]
            plug = constraint + '.' + attr
            tempResult = dgLib.getPrunedTypedConnected('dagNode', plug, returnPlug, False, True, 'dagNode', -1)
            result.extend(tempResult)

        result = list(set(result))
    else:
        cmds.error('[getConstrained] %s does not exist or is not a constraint' % constraint)

    return result


def getConstraintTargets(constraint, returnType='nodes', verbose=False):
    '''Procedure getConstraintTargets return the dagNodes use as targets by this constraint.
    @type constraint: string
    @param constraint: The constraint to test
    @type returnType: string
    @param returnType: If 'plugs' return the plug (eg: target1W0 .. targetnWi) or if 'nodes' return the targets
    @rtype: list
    @return: The list of targets/plugs
    '''
    results = []

    if cmds.objExists(constraint) and cmds.objectType(constraint, isAType='constraint'):
        cnst = cmds.nodeType(constraint)
        if cnst == 'lookAt':
            cnst = 'aimConstraint'
        targets = []
        targets = getattr(cmds, cnst)(constraint, query=True, targetList=True)
        if returnType == 'nodes':
            return targets
        elif returnType == 'plugs':
            for i in range(len(targets)):
                srcAttr = ''
                if(cnst == 'poleVectorConstraint' or
                   cnst == 'parentConstraint' or
                   cnst == 'aimConstraint' or
                   cnst == 'aimConstraint' or
                   cnst == 'pointConstraint'):
                    srcAttr = 'translate'
                elif cnst == 'orientConstraint':
                    srcAttr = 'rotate'
                elif cnst == 'scaleConstraint':
                    srcAttr = 'scale'
                elif(cnst == 'tangentConstraint' or
                     cnst == 'normalConstraint' or
                     cnst == 'geometryConstraint'):
                    shape = dagLib.getFirstShape(targets[i])
                    geoType = cmds.nodeType(shape)
                    if geoType == 'mesh':
                        srcAttr = 'worldMesh'
                    elif geoType == 'nurbs' or geoType == 'nurbsCurve':
                        srcAttr = 'worldSpace'
                    elif geoType == 'subdiv':
                        srcAttr = 'worldSubdiv'
                else:
                    cmds.error('[getConstraintTargets] Unknown constraint type {0}'.format())
                    return results

                stCxOut = []
                stCxOut = cmds.listConnections((targets[i] + '.' + srcAttr), source=False, destination=True, plugs=True)
                attribute = 'target'
                plug = ''
                aliasPlug = ''
                for plug in stCxOut:
                    node = attributeLib.nodeFromPlug(plug)
                    if node == constraint:
                        index = attributeLib.attributeIndexFromPlug(plug, attribute)
                        aliasCx = cmds.listConnections('{0}.{1}[{2}].targetWeight'.format(constraint, attribute, index), source=True, destination=False, plugs=True) or []
                        if len(aliasCx):
                            aliasPlug = aliasCx[0]
                            break
                if verbose:
                    print('- getConstraintTargets -')
                    print('\tComputed Constraint ' + constraint)
                    print('\tTarget ' + targets[i])
                    print('\tTarget index ' + targets[i])
                    print('\tAlias attribute ' + aliasPlug)
                results.append(aliasPlug)
        else:
            cmds.error('[getConstraintTargets] The flag returnType {0} is not supported, valid flags are: "nodes" or "plugs"'.format(returnType))
            return results
    else:
        cmds.error('[getConstraintTargets] The node {0} does not exist'.format(constraint))

    return results


def getTargetFirstIndex(target, constraint, verbose=False):
    '''Procedure getTargetFirstIndex return the first valid index on the constraint for this target
    @type target: string
    @param target: The target to test
    @type constraint: string
    @param constraint: The constraint to test
    @rtype: int
    @return: The index where the target is connected or -1 if not found
    '''
    result = -1
    if cmds.objExists(target) and cmds.objExists(constraint):
        constraintType = cmds.nodeType(constraint)
        validConstraints = {'poleVectorConstraint': 'translate',
                            'parentConstraint': 'translate',
                            'pointConstraint': 'translate',
                            'scaleConstraint': 'scale',
                            'aimConstraint': 'translate',
                            'orientConstraint': 'rotate'
                            }
        attribute = ''
        if constraintType not in validConstraints:
            cmds.error('[getTargetFirstIndex} {0} is not a recognised type constraint'.format(constraint))
            return result
        else:
            attribute = validConstraints[constraintType]

        connected = []
        if cmds.attributeQuery(attribute, exists=True, node=target):
            if verbose:
                print('[getTargetFirstIndex] target {0} and attribute {1}'.format(target, attribute))
            sourcePlug = cmds.connectionInfo('{0}.{1}X'.format(target, attribute), getExactSource=True)
            if cmds.objExists(sourcePlug):
                connected = cmds.connectionInfo(sourcePlug, destinationFromSource=True)
            for destPlug in connected:
                if attributeLib.nodeFromPlug(destPlug) == constraint:
                    result = attributeLib.attributeIndexFromPlug(destPlug, 'target')
                    break
        else:
            targetAttr = 'target' + attribute.capitalize()
            if verbose:
                print('Trying for {0}'.format(targetAttr))

            possibleTargetAttr = attributeLib.expandAttribute(constraint, targetAttr, True)
            for attr in possibleTargetAttr:
                if verbose:
                    print('Possible attr: {0}'.format(attr))
                attrConnected = cmds.listConnections('{0}.{1}'.format(constraint, attr), skipConversionNodes=True, source=True, destination=False, plugs=True, connections=True)
                connected.extend(attrConnected)

            for i in range(0, len(connected), 2):
                if verbose:
                    print('Connected: {0}'.format(connected[i]))
                contraintPlug = connected[i]
                sourcePlug = connected[i + 1]
                if attributeLib.nodeFromPlug(sourcePlug) == target:
                    result = attributeLib.attributeIndexFromPlug(contraintPlug, 'target')
                    break
    return result


def redirectOnJointOrient(constraint, verbose=False):
    """
    Redirect the connection of an orientation constraint 'lookAt' or 'aimConstraint' or 'orientConstraint' or 'tangentConstraint' or 'normalConstraint'
    :param constaint: The constraint
    """
    orientationConstraints = ['lookAt', 'aimConstraint', 'orientConstraint', 'tangentConstraint', 'normalConstraint']
    if constraint and isConstraint(constraint) and cmds.nodeType(constraint) in orientationConstraints:
        rotatePlugs = getConstrained(constraint, returnPlug=True)
        if len(rotatePlugs):
            constrained = attributeLib.nodeFromPlug(rotatePlugs[0])
            if cmds.objectType(constrained, isType='joint'):
                # disconnection of the destination
                #
                for constrainedPlug in rotatePlugs:
                    constraintPlug = cmds.connectionInfo(constrainedPlug, sfd=True)
                    if cmds.objExists(constraintPlug):
                        attributeLib.safeDisconnectAttr(constraintPlug, constrainedPlug)

                cmds.setAttr('{0}.rotate'.format(constrained), 0, 0, 0, type='double3')

                constraintJointOrientPlug = '{0}.constraintJointOrient'.format(constraint)
                constraintedJointOrientPlug = cmds.connectionInfo(constraintJointOrientPlug, sfd=True)
                if cmds.objExists(constraintedJointOrientPlug):
                    attributeLib.safeDisconnectAttr(constraintedJointOrientPlug, constraintJointOrientPlug)

                cmds.setAttr(constraintJointOrientPlug, 0, 0, 0, type='double3')

                constraintRotateOrderPlug = '{0}.constraintRotateOrder'.format(constraint)
                constrainedRotateOrderPlug = cmds.connectionInfo(constraintRotateOrderPlug, sfd=True)
                if cmds.objExists(constrainedRotateOrderPlug):
                    attributeLib.safeDisconnectAttr(constrainedRotateOrderPlug, constraintRotateOrderPlug)
                    attributeLib
                    cmds.setAttr(constraintRotateOrderPlug, dagLib.rotateOrderInt('xyz'))

                # connect constraint rotate to constrained jointOrient
                #
                constraintRotatePlugs = attributeLib.getPlugLeaves('{0}.constraintRotate'.format(constraint), False)
                constrainedJointOrientPlugs = attributeLib.getPlugLeaves('{0}.jointOrient'.format(constrained), False)
                for i, constraintRotatePlug in enumerate(constraintRotatePlugs):
                    attributeLib.safeConnectAttr(constraintRotatePlug, constrainedJointOrientPlugs[i], lockState=False)


# anim curves functions
#
def setPlugAnimCurveInfinity(plug, side=0, preInfinity='Constant', postInfinity='Constant', verbose=False):
    '''
    Set the infinity of an upstream, downStream or both animCurve connected to a plug
    '''
    try:
        if cmds.objExists(plug):
            if side == 0:
                animCurves = dgLib.getPrunedTypedConnected('animCurve', plug, False, True, False, 'dagNode', -1, verbose)
            elif side == 1:
                animCurves = dgLib.getPrunedTypedConnected('animCurve', plug, False, False, True, 'dagNode', -1, verbose)
            elif side == 2:
                animCurves = dgLib.getPrunedTypedConnected('animCurve', plug, False, True, True, 'dagNode', -1, verbose)

            if animCurves:
                for animCurve in animCurves:
                    setAnimCurveInfinity(animCurve, preInfinity, postInfinity)
    except:
        raise


def curveInfinityToConstant(infinityValue):
    infinityValues = {0: 'Constant', 1: 'Linear', 3: 'Cycle', 4: 'Cycle with Offset', 5: 'Oscillate'}
    return infinityValues.get(infinityValue, infinityValues[0])


def curveInfinityToValue(infinityConstant):
    infinityConstants = {'Constant': 0, 'Linear': 1, 'Cycle': 3, 'Cycle with Offset': 4, 'Oscillate': 5}
    return infinityConstants.get(infinityConstant, infinityConstants['Constant'])


def setAnimCurveInfinity(animCurve, preInfinity='Constant', postInfinity='Constant'):
    '''
    Set the infinity of an animCurve
    '''
    infinity = {'Constant': 0, 'Linear': 1, 'Cycle': 3, 'Cycle with Offset': 4, 'Oscillate': 5}
    try:
        if cmds.objExists(animCurve) and cmds.objectType(animCurve, isAType='animCurve'):
            cmds.setAttr('{0}.preInfinity'.format(animCurve), infinity[preInfinity])
            cmds.setAttr('{0}.postInfinity'.format(animCurve), infinity[postInfinity])
    except:
        raise


class AnimCurve(object):
    '''
    Class to represent animCurves inside Maya
    '''
    infinityConstantNames = {'Constant': 0, 'Linear': 1, 'Cycle': 3, 'Cycle with offset': 4, 'Oscillate': 5}
    infinityConstantValues = {0: 'Constant', 1: 'Linear', 3: 'Cycle', 4: 'Cycle with offset', 5: 'Oscillate'}
    tangentTypeConstantName = {'Fixed': 1, 'Linear': 2, 'Flat': 3, 'Step': 5, 'Slow': 6, 'Fast': 7, 'Spline': 9, 'Clamped': 10, 'Plateau': 16, 'StepNext': 17, 'Auto': 18}
    tangentTypeConstantValues = {1: 'Fixed', 2: 'Linear', 3: 'Flat', 5: 'Step', 6: 'Slow', 7: 'Fast', 9: 'Spline', 10: 'Clamped', 16: 'Plateau', 17: 'StepNext', 18: 'Auto'}
    rotationInterpolationConstantName = {'None': 1, 'Euler': 2, 'Quaternion Tangent Dependent': 3, 'Quaternion Slerp': 4, 'Quaternion Squad': 5}
    rotationInterpolationConstantValues = {1: 'None', 2: 'Euler', 3: 'Quaternion Tangent Dependent', 4: 'Quaternion Slerp', 5: 'Quaternion Squad'}

    def __init__(self, animCurve=None, verbose=False):
        self.animCurve = None
        self.animCurveType = None
        self.keyframeCount = 0
        self.preAndPostInfinity = []
        self.weightedTangents = False
        self.rotationInterpolation = 1
        self.useCurveColor = False
        self.curveColor = [0.0, 0.0, 0.0]
        self.inTangentType = []
        self.outTangentType = []
        self.keyTanLocked = []
        self.keyWeightLocked = []
        self.inAngle = []
        self.outAngle = []
        self.inWeight = []
        self.outWeight = []
        self.keyTanInX = []
        self.keyTanInY = []
        self.keyTanOutX = []
        self.keyTanOutY = []
        self.keyBreakdown = []
        self.keyTime = []
        self.keyValue = []
        self.drivenKey = False
        self.driver = None

        if animCurve and cmds.objectType(animCurve, isAType='animCurve'):
            self.animCurve = animCurve
            self.refreshAnimCurve(verbose=verbose)

    def refreshAnimCurve(self, verbose=False):
        """Fill/refresh the object
        """
        if self.animCurve and cmds.objectType(self.animCurve, isAType='animCurve'):
            self.animCurveType = cmds.nodeType(self.animCurve)
            self.keyframeCount = cmds.keyframe(self.animCurve, query=True, keyframeCount=True)
            if self.keyframeCount:
                self.preAndPostInfinity.append(cmds.getAttr(self.animCurve + '.preInfinity'))
                self.preAndPostInfinity.append(cmds.getAttr(self.animCurve + '.postInfinity'))
                self.weightedTangents = cmds.keyTangent(self.animCurve, query=True, weightedTangents=True)[0]
                self.rotationInterpolation = cmds.getAttr(self.animCurve + '.rotationInterpolation ')
                self.useCurveColor = cmds.getAttr(self.animCurve + '.useCurveColor')
                self.curveColor = cmds.getAttr(self.animCurve + '.curveColor')[0]

                if self.animCurveType == 'animCurveTL' or self.animCurveType == 'animCurveTA' or self.animCurveType == 'animCurveTT' or self.animCurveType == 'animCurveTU':
                    self.keyTime = cmds.keyframe(self.animCurve, query=True, absolute=True, timeChange=True) or []

                elif self.animCurveType == 'animCurveUL' or self.animCurveType == 'animCurveUA' or self.animCurveType == 'animCurveUT' or self.animCurveType == 'animCurveUU':
                    self.keyTime = cmds.keyframe(self.animCurve, query=True, absolute=True, floatChange=True) or []
                    self.drivenKey = True
                    inCx = cmds.listConnections(self.animCurve, source=True, d=False, scn=True) or []
                    if inCx:
                        self.driver = inCx[0]

                self.keyValue = cmds.keyframe(self.animCurve, query=True, absolute=True, valueChange=True) or []

                self.inTangentType = cmds.keyTangent(self.animCurve, query=True, inTangentType=True) or []
                self.outTangentType = cmds.keyTangent(self.animCurve, query=True, outTangentType=True) or []

                self.keyTanLocked = cmds.keyTangent(self.animCurve, query=True, lock=True) or []
                self.keyWeightLocked = cmds.keyTangent(self.animCurve, query=True, weightLock=True) or []

                self.inAngle = cmds.keyTangent(self.animCurve, query=True, inAngle=True) or []
                self.outAngle = cmds.keyTangent(self.animCurve, query=True, outAngle=True) or []

                self.inWeight = cmds.keyTangent(self.animCurve, query=True, inWeight=True) or []
                self.outWeight = cmds.keyTangent(self.animCurve, query=True, outWeight=True) or []

                self.keyTanInX = cmds.keyTangent(self.animCurve, query=True, ix=True) or []
                self.keyTanInY = cmds.keyTangent(self.animCurve, query=True, iy=True) or []
                self.keyTanOutX = cmds.keyTangent(self.animCurve, query=True, ox=True) or []
                self.keyTanOutY = cmds.keyTangent(self.animCurve, query=True, oy=True) or []

            self.keyBreakdown = cmds.keyframe(self.animCurve, query=True, breakdown=True) or []

        if verbose:
            self.__str__()

    def __str__(self):
        """Print the animation curve
        """
        outStr = ''
        outStr += 'AnimCurve ({0}): {1}, {2} keyframe(s)\n'.format(self.animCurve, self.animCurveType, self.keyframeCount)
        if self.preAndPostInfinity:
            outStr += '\tPre-infinity: {0}\n'.format(AnimCurve.infinityConstantValues[self.preAndPostInfinity[0]])
            outStr += '\tPost-infinity: {0}\n'.format(AnimCurve.infinityConstantValues[self.preAndPostInfinity[1]])
        outStr += '\tWeighted Tangents: {0}\n'.format(self.weightedTangents)
        outStr += '\tRotation Interpolation: {0}\n'.format(AnimCurve.rotationInterpolationConstantValues[self.rotationInterpolation])
        outStr += '\tUse Curve Color: {0}\n'.format(self.useCurveColor)
        outStr += '\tCurve Color: {0}\n'.format(self.curveColor)
        outStr += '\tDrivenKeyframe: {0}\n'.format(self.drivenKey)
        outStr += '\tDriver: {0}\n'.format(self.driver)

        for i in range(self.keyframeCount):
            outStr += '\tKeyframe[{0}]\n'.format(i)
            outStr += '\t\tkeyTime: {0}\n'.format(self.keyTime[i])
            if self.drivenKey:
                outStr += '\t\tfloatValue: {0}\n'.format(self.keyValue[i])
            else:
                outStr += '\t\tkeyValue: {0}\n'.format(self.keyValue[i])
            outStr += '\t\t\tkeyTanInType    : {0}\n'.format(self.inTangentType[i])
            outStr += '\t\t\tkeyTanOutType   : {0}\n'.format(self.outTangentType[i])
            outStr += '\t\t\tkeyTanLocked    : {0}\n'.format(self.keyTanLocked[i])
            outStr += '\t\t\tkeyWeightLocked : {0}\n'.format(self.keyWeightLocked[i])
            outStr += '\t\t\tkeyTanInAngle   : {0}\n'.format(self.inAngle[i])
            outStr += '\t\t\tkeyTanOutAngle  : {0}\n'.format(self.outAngle[i])
            outStr += '\t\t\tkeyTanInWeight  : {0}\n'.format(self.inWeight[i])
            outStr += '\t\t\tkeyTanOutWeight : {0}\n'.format(self.outWeight[i])
            outStr += '\t\t\tkeyTanInX       : {0}\n'.format(self.keyTanInX[i])
            outStr += '\t\t\tkeyTanInY       : {0}\n'.format(self.keyTanInY[i])
            outStr += '\t\t\tkeyTanOutX      : {0}\n'.format(self.keyTanOutX[i])
            outStr += '\t\t\tkeyTanOutY      : {0}\n'.format(self.keyTanOutY[i])

        if self.keyBreakdown:
            outStr += '\tBreakdown: {0}\n'.format(self.keyBreakdown)

        return outStr

    def setAnimCurveDescription(self, animCurveDescription):
        """Fill the animCurve with data from a file for example
        :param dict animCurveDict: the animCurve description
        """
        if isinstance(animCurveDescription, dict):
            for key, value in animCurveDescription.iteritems():
                if hasattr(self, key):
                    if key != 'animCurve':  # the name is not really part of a description
                        setattr(self, key, value)

    def getAnimCurveDescription(self):
        """Return the animCurve description dictionnary
        """
        description = {}
        for key, value in self.__dict__.iteritems():
            if key != 'animCurve':  # the name is not really part of a description
                description[key] = value

        return description

    def copy(self, otherAnimCurve, verbose=False):
        """copy the current animCurve to otherAnimCurve, the animCurve types must be the same
        """
        if isinstance(otherAnimCurve, AnimCurve):
            if otherAnimCurve.animCurveType is None:
                otherAnimCurve.animCurveType = self.animCurveType

            if self.animCurveType == otherAnimCurve.animCurveType:
                otherAnimCurve.setAnimCurveDescription(self.getAnimCurveDescription())
                otherAnimCurve.updateAnimCurve(verbose=verbose)
            else:
                raise RuntimeError('[copy] The animCurve types are not the same')
        else:
            raise ValueError('[copy] Invalid animCurve object supplied')

    def clear(self):
        """Clear all the key from an animCurve
        """
        if self.animCurve and cmds.objExists(self.animCurve):
            keyframeCount = cmds.keyframe(self.animCurve, query=True, keyframeCount=True)
            if keyframeCount:
                animCurveType = cmds.nodeType(self.animCurve)
                isDrivenKeyframe = (animCurveType == 'animCurveUL' or animCurveType == 'animCurveUA' or animCurveType == 'animCurveUT' or animCurveType == 'animCurveUU')
                if not isDrivenKeyframe:
                    keyTime = cmds.keyframe(self.animCurve, query=True, absolute=True, timeChange=True) or []
                else:
                    keyTime = cmds.keyframe(self.animCurve, query=True, absolute=True, floatChange=True) or []

                cmds.lockNode(self.animCurve, lock=True)
                for i in range(self.keyframeCount):
                    if not isDrivenKeyframe:
                        cmds.cutKey(self.animCurve, time=(keyTime[i],))
                    else:
                        cmds.cutKey(self.animCurve, float=(keyTime[i],))

                cmds.lockNode(self.animCurve, lock=False)

    def updateAnimCurve(self, verbose=False):
        """Apply the curve description to the Maya node
        """
        if not self.animCurve or not cmds.objExists(self.animCurve):
            return
        # clear the keys if present
        #
        self.clear()
        try:
            cmds.setAttr(self.animCurve + '.rotationInterpolation', self.rotationInterpolation)
        except:
            pass

        isDrivenKeyframe = self.drivenKey

        for i in range(self.keyframeCount):
            breakdown = False
            if self.keyTime[i] in self.keyBreakdown:
                breakdown = True

            if verbose:
                print 'Set keyframe ', i, 'on', self.animCurve, 'time/float:', self.keyTime[i], 'value:', self.keyValue[i], 'breakdown:', breakdown

            if not isDrivenKeyframe:
                cmds.setKeyframe(self.animCurve, time=(self.keyTime[i],), value=self.keyValue[i], breakdown=breakdown)
                cmds.keyTangent(self.animCurve, edit=True, time=(self.keyTime[i],),
                                inTangentType=self.inTangentType[i], outTangentType=self.outTangentType[i],
                                inAngle=self.inAngle[i], outAngle=self.outAngle[i],
                                inWeight=self.inWeight[i], outWeight=self.outWeight[i],
                                lock=self.keyTanLocked[i],
                                )
            else:
                cmds.setKeyframe(self.animCurve, float=(self.keyTime[i],), value=self.keyValue[i], breakdown=breakdown)
                cmds.keyTangent(self.animCurve, edit=True, float=(self.keyTime[i],),
                                inTangentType=self.inTangentType[i], outTangentType=self.outTangentType[i],
                                inAngle=self.inAngle[i], outAngle=self.outAngle[i],
                                inWeight=self.inWeight[i], outWeight=self.outWeight[i],
                                lock=self.keyTanLocked[i],
                                )

        if self.weightedTangents:
            print 'weightedTangents:', self.weightedTangents

            cmds.keyTangent(self.animCurve, edit=True, weightedTangents=self.weightedTangents)
            for i in range(self.keyframeCount):
                print 'time/float:', self.keyTime[i], 'weightLocked:', self.keyWeightLocked[i]
                if not isDrivenKeyframe:
                    cmds.keyTangent(self.animCurve, edit=True, time=(self.keyTime[i],), weightLock=self.keyWeightLocked[i],
                                    ix=self.keyTanInX[i], iy=self.keyTanInY[i], ox=self.keyTanOutX[i], oy=self.keyTanOutY[i],
                                    )
                else:
                    cmds.keyTangent(self.animCurve, edit=True, float=(self.keyTime[i],), weightLock=self.keyWeightLocked[i],
                                    ix=self.keyTanInX[i], iy=self.keyTanInY[i], ox=self.keyTanOutX[i], oy=self.keyTanOutY[i],
                                    )

        cmds.setAttr(self.animCurve + '.preInfinity', self.preAndPostInfinity[0])
        cmds.setAttr(self.animCurve + '.postInfinity', self.preAndPostInfinity[1])

        cmds.setAttr(self.animCurve + '.useCurveColor', self.useCurveColor)
        cmds.setAttr(self.animCurve + '.curveColor', self.curveColor[0], self.curveColor[1], self.curveColor[2], type='double3')

    def duplicate(self, verbose=False):
        """Create a new animCurve based on the current anim curve description
        """
        animCurve = None
        if isinstance(self.animCurveType, basestring) and self.keyframeCount > 0:
            animCurveNode = cmds.createNode(self.animCurveType, ss=True)
            animCurve = AnimCurve(animCurveNode)
            self.copy(animCurve, verbose=verbose)

        return animCurve


def getSdkAnimCurves(plug, side, verbose=False):
    '''
    '''
    sdkAnimCurves = []
    outCx = []
    if not cmds.objExists(plug):
        raise ValueError('[getSdkAnimCurves] Invalid plug {0} supplied'.format(plug))

    if side == 1:  # Destination
        outCx = cmds.listConnections(plug, s=False, d=True, scn=True, type='animCurve') or []
        if outCx:
            sdkAnimCurves = cmds.ls(outCx, exactType=['animCurveUA', 'animCurveUL', 'animCurveUT', 'animCurveUU'])
    elif side == 0:  # Source, quit difficult, because Maya failed to retreive with the command 'setDrivenKeyframe' drivers if other nodes than unitConversion, blendWeighted or animCurve are in the upstream graph
        # Get the type of the plug
        #
        plugType = cmds.getAttr(plug, type=True, silent=True)
        # we use the graph navigation tools from the dgLib module to fing the right curves
        #
        if plugType == 'doubleAngle':
            sdkAnimCurves = dgLib.getPrunedTypedConnected('animCurveUA', plug, returnPlug=False, source=True, destination=False, pruneType='', depth=-1, verbose=verbose)
        elif plugType == 'doubleLinear':
            sdkAnimCurves = dgLib.getPrunedTypedConnected('animCurveUL', plug, returnPlug=False, source=True, destination=False, pruneType='', depth=-1, verbose=verbose)
        elif plugType == 'time':
            sdkAnimCurves = dgLib.getPrunedTypedConnected('animCurveUT', plug, returnPlug=False, source=True, destination=False, pruneType='', depth=-1, verbose=verbose)
        else:
            sdkAnimCurves = dgLib.getPrunedTypedConnected('animCurveUU', plug, returnPlug=False, source=True, destination=False, pruneType='', depth=-1, verbose=verbose)

    return sdkAnimCurves


def getSdkBlendWeighted(plug, side, verbose=False):
    '''
    '''
    blendWeightedNodes = []
    if not cmds.objExists(plug):
        raise('[getSdkBlendWeighted] Invalid plug {0} supplied'.format(plug))

    sdkAnimCurves = getSdkAnimCurves(plug, side)
    if sdkAnimCurves:
        for sdkAnimCurve in sdkAnimCurves:
            plug = (sdkAnimCurve + '.output')
            blendWeighteds = dgLib.getPrunedTypedConnected('blendWeighted', plug, returnPlug=False, source=False, destination=True, pruneType='', depth=-1, verbose=verbose)
            if blendWeighteds:
                for bw in blendWeighteds:
                    if bw not in blendWeightedNodes:
                        blendWeightedNodes.append(bw)

    return blendWeightedNodes


def getDrivenPlugs(driverPlug, verbose=False):
    '''
    '''
    if not cmds.objExists(driverPlug):
        raise('[getDrivenPlugs] Invalid plug {0} supplied'.format(driverPlug))

    drivenPlugs = []
    sdkAnimCurves = getSdkAnimCurves(driverPlug, 1)
    for sdkAnimCurve in sdkAnimCurves:
        p = sdkAnimCurve + '.output'
        outCx = cmds.listConnections(p, s=False, d=True, scn=True, plugs=True) or []
        for c in outCx:
            node = attributeLib.nodeFromPlug(c)
            nodeType = cmds.nodeType(node)
            if nodeType != 'blendWeighted':
                drivenPlugs.append(c)
                break

        blendWeighteds = dgLib.getPrunedTypedConnected('blendWeighted', sdkAnimCurve, returnPlug=False, source=False, destination=True, pruneType='', depth=-1, verbose=verbose)
        # Iterate on the found blendWeighted
        #
        for blendWeighted in blendWeighteds:
            p = blendWeighted + '.output'
            outCx = cmds.listConnections(p, s=False, d=True, scn=True, plugs=True) or []
            if outCx:
                drivenPlugs += outCx

    return drivenPlugs


def getDriverPlugs(drivenPlug):
    '''
    '''
    driverPlugs = []
    if not cmds.objExists(drivenPlug):
        raise('[isPlugDrivenBy] The plug {0} does not exist'.format(drivenPlug))

    sdkAnimCurves = getSdkAnimCurves(drivenPlug, 0)
    if sdkAnimCurves:
        for anm in sdkAnimCurves:
            p = anm + '.input'
            inCx = cmds.listConnections(p, s=True, d=False, scn=True, plugs=True) or []
            if inCx:
                driverPlugs.append(inCx[0])

    return driverPlugs


def isPlugDrivenBy(drivenPlug, driverPlug):
    '''
    '''
    driven = False
    if not cmds.objExists(drivenPlug):
        raise('[isPlugDrivenBy] The plug {0} does not exist'.format(drivenPlug))

    if not cmds.objExists(driverPlug):
        raise('[isPlugDrivenBy] The plug {0} does not exist'.format(driverPlug))

    driverPlugs = getDriverPlugs(drivenPlug)
    if driverPlug in driverPlugs:
        driven = True
    return driven


def isPlugDriver(driverPlug):
    '''
    '''
    driver = False
    if not cmds.objExists(driverPlug):
        raise('[isPlugDriver] The plug {0} does not exist'.format(driverPlug))

    sdkAnimCurves = getSdkAnimCurves(driverPlug, 1)
    if sdkAnimCurves:
        driver = True

    return driver


def getSdkAnimCurvesBetween(driverPlug, drivenPlug):
    '''
    '''
    if not cmds.objExists(drivenPlug):
        raise('[getSdkAnimCurvesBetween] The plug {0} does not exist'.format(drivenPlug))

    if not cmds.objExists(driverPlug):
        raise ValueError('[getSdkAnimCurvesBetween] The plug {0} does not exist'.format(driverPlug))

    inSdkAnimCurves = set(getSdkAnimCurves(drivenPlug, 0))  # Get input sdk curves
    outSdkAnimCurves = set(getSdkAnimCurves(driverPlug, 1))  # Get ouput sdk curves

    return list(inSdkAnimCurves & outSdkAnimCurves)


def setDrivenKey(driverPlug, driverValue, drivenPlug, drivenValue, staticCurves=True, blendWeighted=True, createDefaultKey=True, itt='linear', ott='linear', preInfinity='Constant', postInfinity='Constant', verbose=False):
    """Set a driven key on a channel
    :param unicode driverPlug: The driver plug driverNode.driverAttribute
    :param float driverValue: The driver value
    :param unicode drivenPlug: The driven plug drivenNode.drivenAttribute
    :param float drivenValue: The driven value
    :param boolean blendWeighted: if blendWeighted is False, multi drivers values are multiplied and not a weighted sum
    :param str itt: the input tangent type "spline", "linear", "fast", "slow", "flat", "stepped", "step next", "fixed", "clamped", "plateau", "auto" if None, use linear input tangent type
    :param str ott: the output tangent type "spline", "linear", "fast", "slow", "flat", "stepped", "step next", "fixed", "clamped", "plateau", "auto" if None, use linear output tangent type
    :param str preInfinity: The pre-infinity of the animCurve, can be "Constant", "Linear", "Cycle", "Cycle with Offset", "Oscillate"
    :param str postInfinity: The post-infinity of the animCurve, can be "Constant", "Linear", "Cycle", "Cycle with Offset", "Oscillate"
    :param boolean verbose: print debug infos
    :return The created or modified animCurve
    :rtyp: unicode
    """
    if not attributeLib.checkPlug(driverPlug):
        raise ValueError('[setDrivenKey] Supplied driver plug {0} is invalid'.format(driverPlug))

    if not attributeLib.checkPlug(drivenPlug):
        raise ValueError('[setDrivenKey] Supplied driven plug {0} is invalid'.format(drivenPlug))

    driverNode = attributeLib.nodeFromPlug(driverPlug)
    driverAttr = cmds.attributeName(driverPlug, l=True)
    driverPlug = driverNode + '.' + driverAttr  # a plug with long attribute name is rebuilt, Maya returns always long name, it will be required for attributes comparison
    drivenNode = attributeLib.nodeFromPlug(drivenPlug)
    drivenAttr = attributeLib.attributeFromPlug(drivenPlug)
    driverDefault = cmds.attributeQuery(driverAttr, node=driverNode, listDefault=True)[0]
    drivenDefault = cmds.attributeQuery(drivenAttr, node=drivenNode, listDefault=True)[0]

    if verbose:
        print 'create default key ', driverPlug, driverDefault, '->', drivenPlug, drivenDefault

    if verbose:
        print 'SDK: ', driverPlug, driverValue, '->', drivenPlug, drivenValue, 'blendWeighted:', blendWeighted, itt, ott, preInfinity, postInfinity

    validTangentTypes = ["spline", "linear", "fast", "slow", "flat", "stepped", "step next", "fixed", "clamped", "plateau", "auto"]

    inTanType = 'linear'
    outTanType = 'linear'

    # Search for upstream sdk anim curve
    #
    sdkAnimCurves = getSdkAnimCurves(drivenPlug, 0)
    # An animation curve exists
    #
    if sdkAnimCurves:
        if verbose:
            print 'Input sdk animation curves found on', drivenPlug
        driverPlugs = getDriverPlugs(drivenPlug)  # Is there already a sdk animCurve between driverPlug and drivenPlug
        if driverPlug in driverPlugs:  # The animeCurve is modified
            if verbose:
                print '\tDriver', driverPlug, 'already used'
            sdkAnimCurves = getSdkAnimCurvesBetween(driverPlug, drivenPlug)
            # In the majority of the cases there will only be one curve, but in the case of a more complex rig, more than one curves can be blended, multiplied
            # added, handled by condition nodes etc, so it's hard to take the right decision about how to handle multi input curves to one driven attribute coming from one driver.
            # At this time, I take the decision to handle the first curve found
            #
            animCurve = sdkAnimCurves[0]
            animCurveObject = AnimCurve(animCurve)
            keyTime = animCurveObject.keyTime
            if driverValue not in keyTime:
                if verbose:
                    print '\t\tDriver value', driverValue, 'is not in keyTime, key created for driven value', drivenValue

                if isinstance(itt, basestring) and itt in validTangentTypes:
                    inTanType = itt

                if isinstance(ott, basestring) and ott in validTangentTypes:
                    outTanType = ott

                cmds.setKeyframe(animCurve, float=driverValue, value=drivenValue, itt=inTanType, ott=outTanType)
            else:
                if verbose:
                    print '\t\tDriver value', driverValue, 'is in keyTime, key updated for driven value', drivenValue

                ###############################################################
                # idx = keyTime.index(driverValue)
                #
                # inTanType = animCurveObject.inTangentType[idx]
                # outTanType = animCurveObject.outTangentType[idx]
                # inAngle = animCurveObject.inAngle[idx]
                # outAngle = animCurveObject.outAngle[idx]
                # inWeight = animCurveObject.inWeight[idx]
                # outWeight = animCurveObject.outWeight[idx]
                ###############################################################

                if isinstance(itt, basestring) and itt in validTangentTypes:
                    inTanType = itt

                if isinstance(ott, basestring) and ott in validTangentTypes:
                    outTanType = ott

                cmds.setKeyframe(animCurve, float=driverValue, value=drivenValue, itt=inTanType, ott=outTanType)
                cmds.keyTangent(animCurve, edit=True, float=(driverValue,), itt=inTanType)
                cmds.keyTangent(animCurve, edit=True, float=(driverValue,), ott=outTanType)

                # cmds.keyTangent(animCurve, edit=True, float=(driverValue, ), inAngle=inAngle, inWeight=inWeight)
                # cmds.keyTangent(animCurve, edit=True, float=(driverValue, ), outAngle=outAngle, outWeight=outWeight)

            # Tune the pre and post infinity
            #
            setAnimCurveInfinity(animCurve, preInfinity, postInfinity)
        else:
            if verbose:
                print 'Driver', driverPlug, 'never used'
            # There are effectively sdk animCurves connected to this driven plug, but the current driver is a new one, here there are two case
            # n°1: channels like translate or rotate, even shear can be handled automatically by the setDrivenKeyframe command, and a blendWeighted node will be add
            # n°2: scale or poseScale channels for example must be handled differently,the scalability of an object is a multiplicative process, multDoubleLinear  nodes will be added in place of blendWeighted nodes
            # and a linear animCurve will be add to emulate a passive connection
            #
            if not staticCurves and drivenValue == drivenDefault:
                if verbose:
                    cmds.warning('[setDrivenKey] No static curves allowed, skip value {0} for driven {1}'.format(drivenValue, drivenNode))
                return

            if blendWeighted:  # Case n°1
                if cmds.getAttr(drivenPlug, se=True):
                    if createDefaultKey:
                        cmds.setDrivenKeyframe(drivenPlug, cd=driverPlug, driverValue=driverDefault, value=drivenDefault, inTangentType='spline', outTangentType='linear')

                    cmds.setDrivenKeyframe(drivenPlug, cd=driverPlug, driverValue=driverValue, value=drivenValue, inTangentType=inTanType, outTangentType=outTanType)
                    # Tune the pre and post infinity
                    #
                    animCurves = getSdkAnimCurvesBetween(driverPlug, drivenPlug)
                    if animCurves:
                        for animCurve in animCurves:
                            setAnimCurveInfinity(animCurve, preInfinity, postInfinity)
                            setAnimCurveInfinity(animCurve, preInfinity, postInfinity)
                else:
                    cmds.warning('[setDrivenKey] Driven plug {0} is not settable'.format(drivenPlug))
            else:  # Case n°2
                # Before doing anything, we try to find the first upstream multDoubleLinear present if more than one driver exists on the driven plug
                #
                multDoubleLinear = dgLib.getFirstTypedConnected('multDoubleLinear', drivenPlug, False, True, False, -1, False)
                linearCurve = ''
                if cmds.objExists(multDoubleLinear):
                    if verbose:
                        print '\tOther driver for', drivenPlug, 'have been found, searching the linear curve that emulate a passive connection'
                    # If a multDoubleLinear has been found, there is usually the linear animCurve dowstream this node to emulate a passive connection
                    #
                    linearCurve = dgLib.getFirstTypedConnected('animCurve', ('{0}.output'.format(multDoubleLinear)), False, False, True, -1, False)
                    if cmds.objExists(linearCurve):
                        drivenPlug = '{0}.input'.format(linearCurve)

                plugInitialCx = attributeLib.savePlugConnections(drivenPlug, side=0, force=True)  # Initial curve output on plugInitialCx[0][0]
                if createDefaultKey:
                    cmds.setDrivenKeyframe(drivenPlug, cd=driverPlug, driverValue=driverDefault, value=drivenDefault, inTangentType='spline', outTangentType='linear')

                cmds.setDrivenKeyframe(drivenPlug, cd=driverPlug, driverValue=driverValue, value=drivenValue, inTangentType=inTanType, outTangentType=outTanType)
                # Tune the pre and post infinity
                #
                animCurves = getSdkAnimCurvesBetween(driverPlug, drivenPlug)
                if animCurves:
                    for animCurve in animCurves:
                        setAnimCurveInfinity(animCurve, preInfinity, postInfinity)
                plugNewCx = attributeLib.savePlugConnections(drivenPlug, side=0, force=True)  # Initial curve output on plugNewCx[0][0]
                newMultDoubleLinear = dgLib.insertMultDoubleLinear(plugInitialCx[0][0], plugNewCx[0][0], drivenPlug, side=None, name='multDoubleLinear#')
                if not cmds.objExists(linearCurve):
                    dgLib.insertLinearCurve('{0}.output'.format(newMultDoubleLinear), drivenPlug, mult=1.0, reuseInput=True)
    # No animation curve
    #
    else:
        if not staticCurves and drivenValue == drivenDefault:
            if verbose:
                cmds.warning('[setDrivenKey] No static curves allowed, skip value {0} for driven {1}'.format(drivenValue, drivenNode))
            return

        if cmds.getAttr(drivenPlug, se=True):
            if verbose:
                print 'No input sdk animation curves on', drivenPlug
            if isinstance(itt, basestring) and itt in validTangentTypes:
                inTanType = itt

            if isinstance(ott, basestring) and ott in validTangentTypes:
                outTanType = ott

            if createDefaultKey:
                cmds.setDrivenKeyframe(drivenPlug, cd=driverPlug, driverValue=driverDefault, value=drivenDefault, inTangentType='spline', outTangentType='linear')

            cmds.setDrivenKeyframe(drivenPlug, cd=driverPlug, driverValue=driverValue, value=drivenValue, inTangentType=inTanType, outTangentType=outTanType)
            # Tune the pre and post infinity
            #
            setPlugAnimCurveInfinity(drivenPlug, side=0, preInfinity=preInfinity, postInfinity=postInfinity, verbose=False)
            animCurve = dgLib.getFirstTypedConnected('animCurve', drivenPlug, False, True, False, -1, False)
        else:
            cmds.warning('[setDrivenKey] Driven plug {0} is not settable'.format(drivenPlug))

    return animCurve


def nextDrivenAdvance(driver, attribute, **kwargs):
    """
    :param driver: the driver node
    :param *attributes: the attributes to start the search from
    :param **kwargs: the keywords arguments, direction = ['next', 'previous', 'first', 'last']
    """
    tolerance = 0.0000005
    if cmds.objExists(driver):
        direction = genericTools.getKWargs(kwargs, 'direction', defaultValue='next')
        verbose = genericTools.getKWargs(kwargs, 'verbose', defaultValue=False)

        animCurves = []
        if cmds.attributeQuery(attribute, node=driver, exists=True):
            driverPlug = driver + '.' + attribute
            attribute = cmds.attributeName(driverPlug, l=True)
            driverPlug = driver + '.' + attribute
            if cmds.objExists(driverPlug):
                animCurves = dgLib.getPrunedTypedConnected('animCurve', driverPlug, returnPlug=False, source=False, destination=True, pruneType='dagNode', depth=-1, verbose=verbose)

        if animCurves:
            animCurves = cmds.ls(animCurves, exactType=('animCurveUL', 'animCurveUA', 'animCurveUT', 'animCurveUU')) or []
            if not animCurves:
                return

            floatRange = list(sorted(set(cmds.keyframe(animCurves, q=True, floatChange=True) or [])))
            currentValue = cmds.getAttr(driverPlug)
            if direction == 'next':
                currentValue += tolerance
                for i in xrange(0, len(floatRange), 1):
                    value = floatRange[i]
                    if value > currentValue:
                        cmds.setAttr(driverPlug, value)
                        return value
                nextDrivenAdvance(driver, attribute, direction='first')
            elif direction == 'previous':
                currentValue -= tolerance
                for i in xrange((len(floatRange) - 1), -1, -1):
                    value = floatRange[i]
                    if value < currentValue:
                        cmds.setAttr(driverPlug, value)
                        return value
                nextDrivenAdvance(driver, attribute, direction='last')
            elif direction == 'first':
                cmds.setAttr(driverPlug, floatRange[0])
                return floatRange[0]
            elif direction == 'last':
                cmds.setAttr(driverPlug, floatRange[len(floatRange) - 1])
                return floatRange[len(floatRange) - 1]
            else:
                raise ValueError('[nextDrivenAdvance] Invalid direction flag "{0}" supplied'.format(direction))

    return None






















