# -*- coding: utf-8 -*-
'''
Created on 21 juil. 2014

@author: ogeorges
'''

import maya.cmds as cmds
import maya.mel as mel
from series.llc.maya.setup.rig_S3.rigFacial.foundations import attributeLib, nameLib, dgLib
from series.llc.maya.setup.rig_S3.rigFacial import genericTools

__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2015 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Beta 1.0"
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


def doInsertClamp():
    """
    """
    clamps = []
    plugs = mel.eval('selectedChannelBoxPlugs();')
    if plugs:
        for plug in plugs:
            attr = attributeLib.attributeFromPlug(plug)
            clampNodeName = 'clamp' + attr[0:1].upper() + attr[1:].lower()
            clamps.append(insertClamp(plug, .0, 1.0, overShootPercent=50.0, name=clampNodeName))

    return clamps


def insertClamp(plug, minValue, maxValue, overShootPercent=50.0, name='clamp#'):
    """
    Insert a clamp upstream the plug
    :param str plug: the plug to insert a clamp to
    :param float minValue: the min value
    :param float maxValue: the max value
    :param float overShootPercent: how many percent the max en min value can be overshoot
    :rtyp str Maya clamp node
    """
    overShootPercent = min(max(overShootPercent, .0), 100.0)

    minValue -= minValue * (overShootPercent / 100)
    maxValue += maxValue * (overShootPercent / 100)

    clamp = dgLib.insertClamp(minValue, maxValue, 1.0, plug, side=2, name=name)

    return clamp


def insertPose(node, *attributes, **kwargs):
    """
    Support only one level of parent
    """
    poseNode = ''
    attributes = genericTools.convertListArgs(attributes)
    upstream = genericTools.getKWargs(kwargs, 'upstream', defaultValue=False)
    verbose = genericTools.getKWargs(kwargs, 'verbose', defaultValue=False)
    if cmds.objExists(node):
        nodeType = cmds.nodeType(node)
        parent = cmds.listRelatives(node, p=True, pa=True) or []
        nameParser = nameLib.NameParser(node)
        separator = nameLib.NameParser.tokensSeparator
        baseName = nameParser.getBaseName()
        locSuffix = nameParser.getNameSuffix()

        if locSuffix:
            name = 'pose' + baseName.capitalize() + separator + locSuffix
        else:
            name = 'pose' + baseName.capitalize()

        if parent:
            poseNode = cmds.createNode(nodeType, name=name, parent=parent[0])
        else:
            poseNode = cmds.createNode(nodeType, name=name)

        # Add the new pose node to an objectSet
        #
        poseNodesSet = 'poseNodesSet'
        if not cmds.objExists(poseNodesSet):
            poseNodesSet = cmds.createNode('objectSet', name=poseNodesSet)

        dgLib.addToSets(poseNode, poseNodesSet, exclusive=True)

        # creation of the blender
        #
        blenderAttr = 'blender'
        cmds.addAttr(poseNode, ln=blenderAttr, at='double', dv=1.0, min=.0, max=1.0, keyable=True)
        blenderPlug = '{0}.{1}'.format(poseNode, blenderAttr)

        if not attributes:
            attributes = cmds.listAttr(node, v=True, k=True, leaf=True, unlocked=True, scalar=True) or []

        if attributes:
            for attribute in attributes:
                if verbose:
                    print 'attribute:', attribute, ' will be created'
                oldPlug = node + '.' + attribute
                # if the attribute is a more complicated attribute, we a complex path, we pass
                #
                if not cmds.objExists(oldPlug):
                    continue

                createdPlug = poseNode + '.' + attribute
                if not cmds.attributeQuery(attribute, n=poseNode, exists=True):
                    if attributeLib.isDynamicAttribute(node, attribute):
                        parentList = cmds.attributeQuery(attribute, n=node, lp=True)
                        if parentList and len(parentList):
                            parentAttribute = parentList[0]
                            if verbose:
                                print '\tparent attribute:', parentAttribute, ' will be created first'
                            attributeLib.duplicateAttribute(node, poseNode, parentAttribute)
                        else:
                            createdPlug = attributeLib.duplicateAttribute(node, poseNode, attribute)

                side = 1
                if upstream:
                    side = 0

                disconnected = attributeLib.savePlugConnections(oldPlug, side=side, force=True, verbose=False)
                if verbose:
                    print 'Disconnected plugs with upstream=', upstream, ':', disconnected

                disconnectedPlug = None
                if attribute.startswith('scale') or 'Scale' in attribute:
                    # multiplicative for the scale
                    #
                    multDoubleLinear = cmds.createNode('multDoubleLinear')
                    blendTwoAttr = cmds.createNode('blendTwoAttr')
                    cmds.connectAttr(blenderPlug, blendTwoAttr + '.attributesBlender')
                    if upstream:
                        if disconnected:
                            disconnectedPlug = disconnected[0][0]
                            cmds.connectAttr(disconnectedPlug, blendTwoAttr + '.input[0]')
                            cmds.connectAttr(disconnectedPlug, (multDoubleLinear + '.input1'))
                        else:
                            cmds.setAttr(blendTwoAttr + '.input[0]', cmds.getAttr(oldPlug))
                            cmds.setAttr(multDoubleLinear + '.input1', cmds.getAttr(oldPlug))

                        cmds.connectAttr(createdPlug, (multDoubleLinear + '.input2'))
                        cmds.connectAttr(multDoubleLinear + '.output', blendTwoAttr + '.input[1]')
                        cmds.connectAttr(blendTwoAttr + '.output', oldPlug)

                        if verbose:
                            print 'Reconnected plug:', (blendTwoAttr + '.output'), 'to', oldPlug
                    else:
                        if disconnected:
                            disconnectedPlug = disconnected[0][1]
                            cmds.connectAttr(oldPlug, blendTwoAttr + '.input[0]')
                            cmds.connectAttr(oldPlug, multDoubleLinear + '.input1')
                            cmds.connectAttr(createdPlug, multDoubleLinear + '.input2')
                            cmds.connectAttr(multDoubleLinear + '.output', blendTwoAttr + '.input[1]')
                            cmds.connectAttr(blendTwoAttr + '.output', disconnectedPlug)

                            if verbose:
                                print 'Reconnected plug:', (blendTwoAttr + '.output'), 'to', disconnectedPlug
                        else:
                            disconnected = attributeLib.savePlugConnections(oldPlug, side=0, force=True, verbose=False)
                            if disconnected:
                                disconnectedPlug = disconnected[0][0]
                                cmds.connectAttr(disconnectedPlug, blendTwoAttr + '.input[0]')
                                cmds.connectAttr(disconnectedPlug, (multDoubleLinear + '.input1'))
                            else:
                                cmds.setAttr(blendTwoAttr + '.input[0]', cmds.getAttr(oldPlug))
                                cmds.setAttr(multDoubleLinear + '.input1', cmds.getAttr(oldPlug))

                            cmds.connectAttr(createdPlug, (multDoubleLinear + '.input2'))
                            cmds.connectAttr(multDoubleLinear + '.output', blendTwoAttr + '.input[1]')
                            cmds.connectAttr(blendTwoAttr + '.output', oldPlug)

                            if verbose:
                                print 'Reconnected plug:', (blendTwoAttr + '.output'), 'to', oldPlug

                else:
                    # classic additive
                    #
                    multDoubleLinear = cmds.createNode('multDoubleLinear')
                    addDoubleLinear = cmds.createNode('addDoubleLinear')
                    cmds.connectAttr(blenderPlug, (multDoubleLinear + '.input1'))
                    cmds.connectAttr(createdPlug, (multDoubleLinear + '.input2'))
                    cmds.connectAttr((multDoubleLinear + '.output'), (addDoubleLinear + '.input1'))

                    if upstream:
                        if disconnected:
                            disconnectedPlug = disconnected[0][0]
                            cmds.connectAttr(disconnectedPlug, (addDoubleLinear + '.input2'))
                        else:
                            cmds.setAttr((addDoubleLinear + '.input2'), cmds.getAttr(oldPlug))

                        cmds.connectAttr((addDoubleLinear + '.output'), oldPlug)
                        if verbose:
                            print 'Reconnected plug:', (addDoubleLinear + '.output'), 'to', oldPlug
                    else:
                        if disconnected:
                            disconnectedPlug = disconnected[0][1]
                            cmds.connectAttr(oldPlug, (addDoubleLinear + '.input2'))
                            cmds.connectAttr((addDoubleLinear + '.output'), disconnectedPlug)
                            if verbose:
                                print 'Reconnected plug:', (addDoubleLinear + '.output'), 'to', disconnectedPlug
                        else:
                            disconnected = attributeLib.savePlugConnections(oldPlug, side=0, force=True, verbose=False)
                            if disconnected:
                                disconnectedPlug = disconnected[0][0]
                                cmds.connectAttr(disconnectedPlug, (addDoubleLinear + '.input2'))
                            else:
                                cmds.setAttr((addDoubleLinear + '.input2'), cmds.getAttr(oldPlug))

                            cmds.connectAttr((addDoubleLinear + '.output'), oldPlug)
                            if verbose:
                                print 'Reconnected plug:', (addDoubleLinear + '.output'), 'to', oldPlug

    if cmds.objExists(poseNode):
        cmds.select(poseNode)

    return poseNode
