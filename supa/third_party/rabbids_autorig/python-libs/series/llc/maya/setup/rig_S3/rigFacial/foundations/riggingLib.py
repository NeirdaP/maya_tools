# -*- coding: utf-8 -*-
'''
Created on 5 ao�t 2014

@author: ogeorges
'''
import maya.api.OpenMaya as om
import maya.cmds as cmds
import matrixLib, attributeLib, curveLib, dagLib, nameLib, skeletonLib, dgLib


__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2014 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


def setJointDrawStyle(joint, drawStyle='Bone'):
    '''
    Set the display of a joint
    :param Maya joint: joint
    :param str: drawStyle
    '''
    success = False
    if cmds.objExists(joint) and cmds.objectType(joint, isAType='joint'):
        validDrawStyle = {'Bone': 0, 'Multi-child as Box': 1, 'None': 2}
        if drawStyle in validDrawStyle:
            try:
                cmds.setAttr('{0}.drawStyle'.format(joint), validDrawStyle.setdefault(drawStyle, 0))
                success = True
            except:
                pass

    return success


def getJointDrawStyle(joint):
    """
    Get the draw style of joint
    :param Maya joint: joint
    :return str: the draw style
    """
    drawStyle = 'Bone'
    if cmds.objExists(joint) and cmds.objectType(joint, isAType='joint'):
        validDrawStyle = {0: 'Bone', 1: 'Multi-child as Box', 2: 'None'}
        drawStyle = validDrawStyle.get(cmds.getAttr('{0}.drawStyle'.format(joint)), 'Bone')
    else:
        return 'None'

    return drawStyle


def getDisplayOverrides(node):
    """
    Gat the display overrides of a dagNode
    :param Maya dagNode: node
    :return: ovverrides
    :rtyp: dict
    """
    displayTypes = {0: 'Normal', 1: 'Template', 2: 'Reference'}
    levelOfDetails = {0: 'Full', 1: 'Bounding Box'}
    overrides = {'overrideEnabled': False, 'overrideDisplayType': 0, 'overrideLevelOfDetail': 0, 'overrideColor': 0}
    if cmds.objExists(node) and cmds.objectType(node, isAType='dagNode'):
        overrides['overrideEnabled'] = cmds.getAttr('{0}.overrideEnabled'.format(node))
        overrides['overrideDisplayType'] = displayTypes[cmds.getAttr('{0}.overrideDisplayType'.format(node))]
        overrides['overrideLevelOfDetail'] = levelOfDetails[cmds.getAttr('{0}.overrideLevelOfDetail'.format(node))]
        overrides['overrideColor'] = cmds.getAttr('{0}.overrideColor'.format(node))

    return overrides


def setDisplayOverrides(node, enable=True, displayType='Normal', levelOfDetail='Full', color=0, overrideShading=True):
    '''
    Set the drawing overrides of a Maya DagNode
    '''
    displayTypes = {'Normal': 0, 'Template': 1, 'Reference': 2}
    levelOfDetails = {'Full': 0, 'Bounding Box': 1}
    color = min(max(color, 0), 31)
    if cmds.objExists(node) and cmds.objectType(node, isAType='dagNode'):
        try:
            # OverrideEnabled
            #
            if attributeLib.isAttributeLocked(node, 'overrideEnabled'):
                if attributeLib.isAttributeUnLockable(node, 'overrideEnabled'):
                    attributeLib.unlockAttributes(node, 'overrideEnabled')
                    if not attributeLib.isPlugConnected('{0}.overrideEnabled'.format(node), 0):
                        cmds.setAttr('{0}.overrideEnabled'.format(node), enable)
                else:
                    cmds.warning('[setDisplayOverrides] Unable to set "overrideEnabled" attribute to {0} on node {1}'.format(enable, node))
            else:
                if not attributeLib.isPlugConnected('{0}.overrideEnabled'.format(node), 0):
                    cmds.setAttr('{0}.overrideEnabled'.format(node), enable)

            # OverrideDisplayType
            #
            if attributeLib.isAttributeLocked(node, 'overrideDisplayType'):
                if attributeLib.isAttributeUnLockable(node, 'overrideDisplayType'):
                    attributeLib.unlockAttributes(node, 'overrideDisplayType')
                    if not attributeLib.isPlugConnected('{0}.overrideDisplayType'.format(node), 0):
                        cmds.setAttr('{0}.overrideDisplayType'.format(node), displayTypes.get(displayType, 0))
                else:
                    cmds.warning('[setDisplayOverrides] Unable to set "overrideDisplayType" attribute to {0} on node {1}'.format(enable, node))
            else:
                if not attributeLib.isPlugConnected('{0}.overrideDisplayType'.format(node), 0):
                    cmds.setAttr('{0}.overrideDisplayType'.format(node), displayTypes.get(displayType, 0))

            # OverrideLevelOfDetail
            #
            if attributeLib.isAttributeLocked(node, 'overrideLevelOfDetail'):
                if attributeLib.isAttributeUnLockable(node, 'overrideLevelOfDetail'):
                    attributeLib.unlockAttributes(node, 'overrideLevelOfDetail')
                    if not attributeLib.isPlugConnected('{0}.overrideLevelOfDetail'.format(node), 0):
                        cmds.setAttr('{0}.overrideLevelOfDetail'.format(node), levelOfDetails.get(levelOfDetail, 0))
                else:
                    cmds.warning('[setDisplayOverrides] Unable to set "overrideLevelOfDetail" attribute to {0} on node {1}'.format(enable, node))
            else:
                if not attributeLib.isPlugConnected('{0}.overrideLevelOfDetail'.format(node), 0):
                    cmds.setAttr('{0}.overrideLevelOfDetail'.format(node), levelOfDetails.get(levelOfDetail, 0))

            # OverrideColor
            #
            if attributeLib.isAttributeLocked(node, 'overrideColor'):
                if attributeLib.isAttributeUnLockable(node, 'overrideColor'):
                    attributeLib.unlockAttributes(node, 'overrideColor')
                    if not attributeLib.isPlugConnected('{0}.overrideColor'.format(node), 0):
                        cmds.setAttr('{0}.overrideColor'.format(node), color)
                else:
                    cmds.warning('[setDisplayOverrides] Unable to set "overrideColor" attribute to {0} on node {1}'.format(enable, node))
            else:
                if not attributeLib.isPlugConnected('{0}.overrideColor'.format(node), 0):
                    cmds.setAttr('{0}.overrideColor'.format(node), color)

            # OverrideShading
            if attributeLib.isAttributeLocked(node, 'overrideShading'):
                if attributeLib.isAttributeUnLockable(node, 'overrideShading'):
                    attributeLib.unlockAttributes(node, 'overrideShading')
                    if not attributeLib.isPlugConnected('{0}.overrideShading'.format(node), 0):
                        cmds.setAttr('{0}.overrideShading'.format(node), overrideShading)
                else:
                    cmds.warning('[setDisplayOverrides] Unable to set "overrideShading" attribute to {0} on node {1}'.format(overrideShading, node))
            else:
                if not attributeLib.isPlugConnected('{0}.overrideShading'.format(node), 0):
                    cmds.setAttr('{0}.overrideShading'.format(node), overrideShading)

        except:
            raise
    else:
        raise ValueError('[setDisplayOverrides] The supplied node does not exist or is not a DagNode')


def addShape(transformOrShape, otherTransform, space='world', symmetry=[1.0, 1.0, 1.0], delSource=False):
    '''
    Duplicate a shape under a transform/joint and place it under a destination transform/joint, the copie can be in local or world space
    '''
    duplicateShape = ''
    if cmds.objExists(otherTransform) and cmds.objectType(otherTransform, isAType='transform'):
        if cmds.objExists(transformOrShape):
            shape = dagLib.getFirstShape(transformOrShape)
            # Unlock potential locked channels on the cvs of the shape
            #
            if cmds.attributeQuery('controlPoints', node=shape, exists=True):
                cvCount = cmds.getAttr(shape + '.controlPoints', size=True)
                if cvCount:
                    channels = ['x', 'y', 'z']
                    for i in xrange(cvCount):
                        for j in xrange(len(channels)):
                            plug = '{0}.controlPoints[{1}].{2}Value'.format(shape, i, channels[j])
                            cmds.setAttr(plug, lock=False)

            firstTransform = dagLib.getFirstTransform(shape)
            # Create a dummy object so the transformations can be frozen as well as reset without the instance connections problems
            #
            emptyGroup = cmds.createNode('transform', parent=firstTransform)
            emptyGroup = cmds.parent(emptyGroup, world=True)
            dummyShape = cmds.parent(shape, emptyGroup, add=True, s=True)[0]
            # Now we can duplicate the dummy en parent it under the destination transform and freeze + reset the transformations
            #
            duplicateTransform = cmds.duplicate(emptyGroup, renameChildren=True, returnRootsOnly=True)[0]
            # we don't need the empty group anymore
            #
            cmds.delete(emptyGroup)

            if dagLib.isAShape(shape):
                if space == 'local':
                    # here we apply the symmetry (scales) in local space
                    #
                    duplicateTransform = cmds.parent(duplicateTransform, otherTransform)[0]
                    cmds.makeIdentity(duplicateTransform, apply=False, t=True, r=True, s=True)
                    duplicateTransform = cmds.parent(duplicateTransform, world=True)[0]
                    cmds.xform(duplicateTransform, r=True, os=True, scale=symmetry)
                    # Removed for the specular, must be tested more deeply
                    #
                    # cmds.makeIdentity(duplicateTransform, apply=True, t=False, r=False, s=True)
                elif space == 'world':
                    # here we apply the symmetry (scales) in world space
                    #
                    scaleGroup = cmds.createNode('transform')
                    duplicateTransform = cmds.parent(duplicateTransform, scaleGroup)[0]
                    cmds.xform(scaleGroup, a=True, ws=True, scale=symmetry)
                    cmds.makeIdentity(scaleGroup, apply=True, t=False, r=False, s=True)
                    duplicateTransform = cmds.parent(duplicateTransform, world=True)[0]
                    cmds.delete(scaleGroup)
                    # Now we transform the node space to the destination node by parenting it and freezing + reseting its coordinnates
                    #
                    duplicateTransform = cmds.parent(duplicateTransform, otherTransform)[0]
                    cmds.makeIdentity(duplicateTransform, apply=True, t=True, r=True, s=True)
                    cmds.makeIdentity(duplicateTransform, apply=False, t=True, r=True, s=True)
                    duplicateTransform = cmds.parent(duplicateTransform, world=True)[0]

                # Eventualy clean the shapeOrig, shouldn't have any of them
                #
                dagLib.cleanShapeOrig(duplicateTransform, fix=True)
                duplicateShape = dagLib.getFirstShape(duplicateTransform)
                duplicateShape = cmds.parent(duplicateShape, otherTransform, add=True, s=True)[0]
                # Format the new shape name
                #
                prefix = nameLib.NameParser(otherTransform).getNamePrefix()
                baseName = nameLib.NameParser(otherTransform).getBaseName()
                index = nameLib.NameParser(otherTransform).getNameIndex()
                suffix = nameLib.NameParser(otherTransform).getNameSuffix()
                separator = nameLib.NameParser.getTokensSeparator()

                newShapeName = baseName
                if index:
                    newShapeName += index + 'Shape'
                else:
                    newShapeName += 'Shape'

                if prefix:
                    newShapeName = prefix + separator + newShapeName

                if suffix:
                    newShapeName += separator + suffix

                duplicateShape = cmds.rename(duplicateShape, newShapeName)
                setDisplayOverrides(duplicateShape, enable=False, displayType='Normal', levelOfDetail='Full', color=0)
                # Delete contruction nodes
                #
                cmds.delete(duplicateTransform)

            else:
                raise ValueError('[addShape] Invalid space "{0}" supplied'.format(space))

            if delSource:
                try:
                    cmds.delete(transformOrShape)
                except:
                    raise
    return duplicateShape


def mirrorLocalPosition(node, mirrorNode, localPosition=om.MPoint.kOrigin, symmetryAxis=om.MVector.kXaxisVector):
    '''
    Take a point node local space, find the same point mirrored
    '''
    mirrorLocalPosition = om.MPoint.kOrigin
    if cmds.objExists(node) and cmds.objectType(node, isAType='transform') and cmds.objExists(mirrorNode) and cmds.objectType(mirrorNode, isAType='transform'):
        symmetryMatrix = matrixLib.symmetryMatrix(symmetryAxis)
        wm = cmds.getAttr('{0}.worldMatrix'.format(node))
        wim = cmds.getAttr('{0}.worldInverseMatrix'.format(mirrorNode))
        worldMatrix = om.MMatrix(wm)
        worldInverseMatrix = om.MMatrix(wim)
        worldPosition = localPosition * worldMatrix
        mirrorWorldPosition = worldPosition * symmetryMatrix
        mirrorLocalPosition = mirrorWorldPosition * worldInverseMatrix

    return mirrorLocalPosition


def createHookOnCurveParam(paramU, curveShape, meshShape, transforms, name, aim=[1, 0, 0], up=[0, 1, 0], worldUpVector=[0, 1, 0], worldUpType='vector'):
    '''
    create a transform sticky on a curve, if a mesh is supplied, the closest normal is used as upVector
    '''
    result = []
    worldUpTypes = {'scene': 0, 'object': 1, 'objectrotation': 2, 'vector': 3, 'none': 4}
    if cmds.objExists(curveShape):
        hook = cmds.createNode('transform', ss=True, name=name)
        result.append(hook)
        cmds.addAttr(hook, ln="paramU", keyable=True, at='double', dv=paramU)
        pointOnCurve = cmds.createNode('pointOnCurveInfo', ss=True)
        cmds.setAttr((pointOnCurve + '.parameter'), paramU)
        cmds.connectAttr(('%s.paramU' % hook), (pointOnCurve + '.parameter'), force=True)
        result.append(pointOnCurve)
        cmds.connectAttr((curveShape + '.worldSpace'), (pointOnCurve + '.inputCurve'), force=True)
        vectorProduct = cmds.createNode('vectorProduct', ss=True)
        result.append(vectorProduct)
        cmds.connectAttr((pointOnCurve + '.position'), (vectorProduct + '.input1'))
        cmds.setAttr((vectorProduct + '.operation'), 4)
        cmds.connectAttr((hook + '.parentInverseMatrix'), (vectorProduct + '.matrix'))
        cmds.connectAttr((vectorProduct + '.outputX'), (hook + '.translateX'))
        cmds.connectAttr((vectorProduct + '.outputY'), (hook + '.translateY'))
        cmds.connectAttr((vectorProduct + '.outputZ'), (hook + '.translateZ'))

        cnstResult = cmds.tangentConstraint(curveShape, hook, aimVector=aim, upVector=up, worldUpVector=worldUpVector, worldUpType=worldUpType)
        tangentConstraint = cnstResult[0]
        result.append(tangentConstraint)

        if cmds.objExists(meshShape) and cmds.objectType(meshShape, isAType='mesh') and not len(transforms):
            nearestPointOnMesh = cmds.createNode('nearestPointOnMesh', ss=True)
            result.append(nearestPointOnMesh)
            '''
            meshTransform = dagLib.getFirstTransform(meshShape)
            inCx = cmds.connectionInfo((meshShape + '.inMesh'), sfd=True)
            if not cmds.objExists(inCx):
                cmds.connectAttr((meshShape+'.worldMesh'), (closestPointOnMesh+'.inMesh'), force=True)
            else:
                cmds.connectAttr(inCx, (closestPointOnMesh+'.inMesh'), force=True)
            '''

            cmds.connectAttr((meshShape + '.worldMesh'), (nearestPointOnMesh + '.inMesh'), force=True)
            cmds.connectAttr((pointOnCurve + '.position'), (nearestPointOnMesh + '.inPosition'))
            faceIndex = cmds.getAttr(nearestPointOnMesh + '.nearestFaceIndex')
            parameterU = cmds.getAttr(nearestPointOnMesh + '.parameterU')
            parameterV = cmds.getAttr(nearestPointOnMesh + '.parameterV')

            pointOnMesh = cmds.createNode('pointOnMeshInfo', ss=True)
            cmds.connectAttr((meshShape + '.worldMesh'), (pointOnMesh + '.inMesh'), force=True)
            cmds.setAttr((pointOnMesh + '.faceIndex'), faceIndex)
            cmds.setAttr((pointOnMesh + '.parameterU'), parameterU)
            cmds.setAttr((pointOnMesh + '.parameterV'), parameterV)

            cmds.delete(nearestPointOnMesh)

            cmds.connectAttr((pointOnMesh + '.normalX'), (('%s.worldUpVectorX') % tangentConstraint))
            cmds.connectAttr((pointOnMesh + '.normalY'), (('%s.worldUpVectorY') % tangentConstraint))
            cmds.connectAttr((pointOnMesh + '.normalZ'), (('%s.worldUpVectorZ') % tangentConstraint))
            cmds.setAttr(('%s.worldUpType' % tangentConstraint), worldUpTypes['vector'])
        elif len(transforms) and isinstance(transforms, list):
            hookPos = cmds.xform(hook, q=True, ws=True, rp=True)
            closestTransform = dagLib.getClosestTransformToPoint(hookPos, transforms)[0]
            cmds.tangentConstraint(tangentConstraint, edit=True, worldUpObject=closestTransform, worldUpType='objectrotation', worldUpVector=worldUpVector, aimVector=aim, upVector=up)

    return result


def createRootsOnCurve(crvShape, meshShape, transforms, count, storeGroup, baseName, suffix, prefix='root', createLabel=True,
                       addHandle=True, handleType='joint', aim=(1, 0, 0), up=(0, 1, 0), worldUpVector=(0, 0, 1), worldUpType='vector'):
    roots = []
    if cmds.objExists(crvShape):
        if not cmds.objExists(storeGroup):
            storeGroup = cmds.createNode('transform', ss=True, name=storeGroup)

        length = cmds.arclen(crvShape, constructionHistory=False)
        partLength = length / float(count)

        for i in range(0, count):
            paramU = curveLib.findParamFromLength(crvShape, (partLength * i))
            if i > 0:
                if len(suffix) and len(prefix):
                    name = prefix + baseName + str(i) + suffix
                elif len(suffix) and not len(prefix):
                    name = baseName + str(i) + suffix
                elif not len(suffix) and len(prefix):
                    name = prefix + baseName + str(i)
            else:
                if len(suffix) and len(prefix):
                    name = prefix + baseName + suffix
                elif len(suffix) and not len(prefix):
                    name = baseName + suffix
                elif not len(suffix) and len(prefix):
                    name = prefix + baseName

            result = createHookOnCurveParam(paramU, crvShape, meshShape, transforms, name, aim, up, worldUpVector, worldUpType)
            root = result[0]
            if cmds.objExists(storeGroup):
                root = cmds.parent(root, storeGroup)[0]
            roots.append(root)
            if addHandle:
                hook = cmds.createNode('transform', ss=True, parent=root, name=name.replace(prefix, 'hook_'))
                if handleType != 'joint':
                    handle = cmds.createNode('transform', ss=True, parent=hook, name=name.replace(prefix, 'c_'))
                else:
                    handle = cmds.createNode('joint', ss=True, parent=hook, name=name.replace(prefix, 'c_'))
                    cmds.setAttr(('%s.radius' % handle), 0, cb=False, lock=True, keyable=False)
                    if createLabel:
                        cmds.setAttr(('%s.type' % handle), 18)  # Other
                        cmds.setAttr(('%s.otherType' % handle), baseName, type='string')  # Other type
                        if '_L' in name:
                            cmds.setAttr(('%s.side' % handle), 1)
                        elif '_R' in name:
                            cmds.setAttr(('%s.side' % handle), 2)
                        else:
                            cmds.setAttr(('%s.side' % handle), 3)

                cmds.addAttr(handle, ln='root', at='message')
                cmds.addAttr(handle, ln='hook', at='message')

                cmds.connectAttr(('%s.message' % root), ('%s.root' % handle))
                cmds.connectAttr(('%s.message' % hook), ('%s.hook' % handle))

                tangentConstraint = cmds.ls(result, type='tangentConstraint')[0]
                skeletonLib.createJointAxisAttributes(handle, keyable=False, aim=aim, up=up)
                cmds.connectAttr(('%s.aim' % handle), ('%s.aimVector' % tangentConstraint), force=True)
                cmds.connectAttr(('%s.up' % handle), ('%s.upVector' % tangentConstraint), force=True)

                if cmds.attributeQuery('paramU', node=root, exists=True):
                    paramU = cmds.getAttr(('%s.paramU' % root))
                    defaultValue = cmds.addAttr(('%s.paramU' % root), q=True, dv=True)
                    cmds.addAttr(handle, ln="paramU", keyable=True, at='double', dv=defaultValue)
                    cmds.setAttr(('%s.paramU' % handle), paramU)
                    cmds.connectAttr(('%s.paramU' % handle), ('%s.paramU' % root), force=True)

                if '_L' in name:
                    cmds.setAttr(('%s.overrideEnabled' % handle), True)
                    cmds.setAttr(('%s.overrideColor' % handle), 12)
                elif '_R' in name:
                    cmds.setAttr(('%s.overrideEnabled' % handle), True)
                    cmds.setAttr(('%s.overrideColor' % handle), 15)

                cmds.setAttr(('%s.displayHandle' % handle), True)

    return roots


def doCurveAttach(maintainOffset=True, aim=(1.0, .0, .0), up=(.0, 1.0, .0), worldUpVector=(.0, 1.0, .0), worldUpType='none', worldUpObject=''):
    '''
    Interactive version of curveAttach
    '''
    results = []
    selection = cmds.ls(sl=True) or []
    if len(selection) >= 2:
        curve = selection[0]
        for i in xrange(1, len(selection)):
            dagNode = selection[i]
            try:
                res = curveAttach(dagNode, curve, maintainOffset, aim, up, worldUpVector, worldUpType, worldUpObject)
                results.append(res)
            except:
                raise
    else:
        cmds.error('[doCurveAttach] Select at least two objects')

    return results


def curveAttach(dagNode, curve, maintainOffset=True, aim=(1.0, .0, .0), up=(.0, 1.0, .0), worldUpVector=(.0, 1.0, .0), worldUpType='none', worldUpObject=''):
    '''
    Attach a transform or a derivate transform type to an input nurbsCurve
    '''
    resultat = []
    if cmds.objExists(dagNode) and cmds.objectType(dagNode, isAType='transform'):
        curveShape = dagLib.getFirstShape(curve)
        if dagLib.isANurbsCurve(curveShape):
            minValue = cmds.getAttr('{0}.minValue'.format(curveShape))
            maxValue = cmds.getAttr('{0}.maxValue'.format(curveShape))
            baseName = nameLib.NameParser(dagNode).getBaseName()
            index = nameLib.NameParser(dagNode).getNameIndex()
            suffix = nameLib.NameParser(dagNode).getNameSuffix()
            separator = nameLib.NameParser.tokensSeparator
            curveAttachGroupName = 'ca' + separator + baseName + index + ((separator + suffix) if suffix != '' else '')
            curveAttachGroup = cmds.createNode('transform', name=curveAttachGroupName, skipSelect=True)
            resultat.append(curveAttachGroup)
            worldPosition = cmds.xform(dagNode, query=True, a=True, ws=True, rp=True)
            result = curveLib.getClosestPointOnCurve(curveShape, worldPosition)
            paramU = result[1]
            pociName = curveAttachGroupName.replace(('ca' + separator), ('poci' + separator))
            poci = cmds.createNode('pointOnCurveInfo', name=pociName, skipSelect=True)
            resultat.append(poci)
            cmds.connectAttr('{0}.worldSpace'.format(curveShape), '{0}.inputCurve'.format(poci))
            cmds.setAttr('{0}.parameter'.format(poci), paramU)
            cmds.addAttr(curveAttachGroup, k=True, ln='parameterU', at='float', minValue=minValue, defaultValue=paramU, maxValue=maxValue)
            cmds.connectAttr('{0}.parameterU'.format(curveAttachGroup), '{0}.parameter'.format(poci), force=True)
            vpName = curveAttachGroupName.replace(('ca' + separator), ('vp' + separator))
            vp = cmds.createNode('vectorProduct', name=vpName, skipSelect=True)
            resultat.append(vp)
            cmds.setAttr('{0}.operation'.format(vp), 4)  # PointMatrixMult
            cmds.connectAttr('{0}.positionX'.format(poci), '{0}.input1X'.format(vp))
            cmds.connectAttr('{0}.positionY'.format(poci), '{0}.input1Y'.format(vp))
            cmds.connectAttr('{0}.positionZ'.format(poci), '{0}.input1Z'.format(vp))

            cmds.connectAttr('{0}.parentInverseMatrix'.format(curveAttachGroup), '{0}.matrix'.format(vp))

            cmds.connectAttr('{0}.outputX'.format(vp), '{0}.translateX'.format(curveAttachGroup))
            cmds.connectAttr('{0}.outputY'.format(vp), '{0}.translateY'.format(curveAttachGroup))
            cmds.connectAttr('{0}.outputZ'.format(vp), '{0}.translateZ'.format(curveAttachGroup))

            tangentConstraint = cmds.tangentConstraint(curve, curveAttachGroup, aimVector=aim, upVector=up, worldUpVector=worldUpVector, worldUpType=worldUpType)[0]
            resultat.append(tangentConstraint)
            skeletonLib.createJointAxisAttributes(curveAttachGroup, False, aim, up)
            cmds.connectAttr('{0}.aim'.format(curveAttachGroup), '{0}.aimVector'.format(tangentConstraint))
            cmds.connectAttr('{0}.up'.format(curveAttachGroup), '{0}.upVector'.format(tangentConstraint))
            if worldUpType in ('object', 'objectrotation') and cmds.objExists(worldUpObject) and cmds.objectType(worldUpObject, isAType='transform'):
                cmds.tangentConstraint(tangentConstraint, edit=True, worldUpObject=worldUpObject)

            firstParent = dagLib.getFirstTransform(dagNode)
            if cmds.objExists(firstParent):
                curveAttachGroup = cmds.parent(curveAttachGroup, firstParent)[0]

            dagNode = cmds.parent(dagNode, curveAttachGroup)[0]
            if not maintainOffset:
                cmds.makeIdentity(dagNode, apply=False, translate=True, rotate=True, scale=True, jointOrient=True)
                if 'joint' == cmds.nodeType(dagNode):
                    cmds.setAttr('{0}.translate'.format(dagNode), .0, .0, .0, type='double3')
                    cmds.setAttr('{0}.jointOrient'.format(dagNode), .0, .0, .0, type='double3')

    return resultat


def cleanUpGeoEyes():
    '''
    Re-prefix the clusters from c_ to adj_
    '''
    renamedNodes = []
    geoEyeRoots = cmds.ls('geo_eyeToon_*', r=True, type='dagNode') or []
    for geoEyeRoot in geoEyeRoots:
        transforms = cmds.listRelatives(geoEyeRoot, pa=True, ad=True, type='transform')
        for transform in transforms:
            if not cmds.reference(transform, isNodeReferenced=True):
                try:
                    shortName = transform.rsplit('|', 1)[-1]  # No path
                    namespace = ':'.join(shortName.split(':')[:-1]) + ':'
                    shortName = shortName.rsplit(':', 1)[-1]  # No namespace
                    if shortName.startswith('c_'):  # This is a controler of the procedural eye
                        newTransformName = namespace + (shortName.replace('c_', 'adj_', 1))
                        transform = cmds.rename(transform, newTransformName)
                        renamedNodes.append(transform)
                except:
                    raise RuntimeError('[cleanUpGeoEyes] Unable to rename node {0}'.format(transform))
            else:
                cmds.warning('[cleanUpGeoEyes] Node {0} is referenced and can not be renamed'.format(transform))

    return renamedNodes


def setSkinClusterInMoveJointsMode(skinClusters, state=True):
    """Set the skinClusters in a mode where the bindPreMatrix are automatically updated
    when the skin joints are moved
    :param list skinClusters: the list of skinClusters
    :param boolean state: the state of moveJointsMode
    """
    if isinstance(skinClusters, (list, tuple)):
        for skinCluster in skinClusters:
            try:
                cmds.skinCluster(skinCluster, edit=True, moveJointsMode=state)
            except:
                continue


def getIkHandleJointList(handle, includeStart=True, includeEnd=False, verbose=False):
    """
    Return the list of joints handled by the ikHandle, can include or not the start joint and the end joint (connected to the effector)
    :param handle: The ikHandle
    :param includeStart: True, return the start joint as well
    :param includeEnd: True, return the end joint as well
    :param verbose: debug infos if True
    :return: The joints list
    """
    jointList = []
    if cmds.objExists(handle):
        jointList = cmds.ikHandle(handle, query=True, jl=True) or []
        if not includeStart:
            startJoint = cmds.ikHandle(handle, q=True, sj=True)
            if cmds.objExists(startJoint):
                jointList.remove(startJoint)
        if includeEnd:
            effector = cmds.ikHandle(handle, q=True, ee=True)
            connected = dgLib.getFirstTypedConnected('joint', effector, returnPlug=False, source=True, destination=False, depth=1, verbose=verbose)
            if cmds.objExists(connected):
                jointList.append(connected)
            elif verbose:
                raise RuntimeWarning('[getIkHandleJointList] Unable to get end joint from effector')

    return jointList


def getCurveFromSplineIkHandle(splineIkHandle):
    """
    Retreive the nurbsCurve connected to a spline ikHandle
    :param splineIkHandle: The spline ik handle
    :return: the nurbsCurve
    """
    curve = ''
    if cmds.objExists(splineIkHandle) and cmds.objectType(splineIkHandle, isType='ikHandle'):
        solver = cmds.ikHandle(splineIkHandle, query=True, sol=True)
        if cmds.objectType(solver, isType='ikSplineSolver'):
            curve = cmds.ikHandle(splineIkHandle, query=True, curve=True)

    return curve


def getSplineIkHandleFromCurve(curve, verbose=False):
    """
    Retreive the curve from the spline ikHandle
    :param curve: The nurbsCurve
    :param verbose: debug infos if True
    :return: The ikHandle
    """
    if cmds.objExists(curve):
        nurbsCurve = dagLib.getFirstShape(curve)
        if not dagLib.isANurbsCurve(nurbsCurve):
            raise ValueError('[getCurveFromSplineIkHandle] The supplied object {0} is not a nurbsCurve'.format(curve))
    else:
        raise ValueError('[getCurveFromSplineIkHandle] The supplied object {0} does not exist'.format(curve))

    outCurvePlug = cmds.listHistory(nurbsCurve, query=True, futureWorldAttr=True)[0]

    ikSplineHandle = dgLib.getFirstTypedConnected('ikHandle', outCurvePlug, returnPlug=False, source=False, destination=True, depth=-1, verbose=verbose)
    if not cmds.objExists(ikSplineHandle):
        outCurvePlug = cmds.listHistory(nurbsCurve, query=True, futureLocalAttr=True)[0]
        ikSplineHandle = dgLib.getFirstTypedConnected('ikHandle', outCurvePlug, returnPlug=False, source=False, destination=True, depth=-1, verbose=verbose)

    return ikSplineHandle


def getIkHandleList(joint, verbose=False):
    """
    Retreive all the ikHandle that manipulate the joint
    :param joint: The joint
    :param verbose: Debug variable
    """

    foundIkHandles = []
    if cmds.objExists(joint):
        branchRoot = skeletonLib.getBranchUpperJoint(joint, False)
        typ = 'joint'
        traverse = True
        hierarchy = dagLib.getHierarchyBranch(branchRoot, typ, traverse)
        if len(hierarchy):
            ikHandles = []
            for i in xrange(len(hierarchy)):
                handles = cmds.listConnections(hierarchy[i], s=False, d=True, scn=True, p=False, type='ikHandle') or []
                effectors = cmds.listConnections(hierarchy[i], s=False, d=True, scn=True, p=False, type='ikEffector') or []
                if len(effectors):
                    for j in xrange(len(effectors)):
                        cxOut = cmds.listConnections(effectors[j], s=False, d=True, scn=True, p=False, type='ikHandle') or []
                        if cxOut:
                            handles += cxOut

                ikHandles += handles

            ikHandles = list(set(ikHandles))
            if verbose:
                print 'List of IkHandles:', ikHandles

            # now for all the ikHandles, found if one or more affect joint
            #
            if len(ikHandles):
                for i in xrange(len(ikHandles)):
                    jointList = getIkHandleJointList(ikHandles[i], includeStart=True, includeEnd=False, verbose=False)
                    if joint in jointList:
                        foundIkHandles.append(ikHandles[i])
            elif verbose:
                print 'No ikHandle found in the branch'

    return foundIkHandles


def doCreateDeformedControlShape():
    """
    Interactive version of createDeformedControlShape
    """
    faces = cmds.filterExpand(ex=True, sm=34) or []
    transforms = cmds.ls(sl=True, tr=True) or []
    if faces and transforms:
        drivenGeometry = attributeLib.nodeFromPlug(faces[0])
        ctrl = transforms[0]
        componentList = faces
        createDeformedControlShape(drivenGeometry, ctrl, componentList, displacement=(.0, .0, .01), material=None, autoColor=True, color=(0.5, 0.5, 0.5), transparency=(0.5, 0.5, 0.5), overrideDriven=False)


def createDeformedControlShape(drivenGeometry, ctrl, componentList, displacement=(.0, .0, .01), material=None, autoColor=True, color=(0.5, 0.5, 0.5), transparency=(0.5, 0.5, 0.5), overrideDriven=False):
    """
    Create a shape for a control that deform a surface, but with the shape also deformed (DreamWorks and Pixar style
    :param drivenGeometry: The geometry deformed
    :param ctrl: The control
    :param componentList: The componentList defining the shape of the control, it's a face selection of the drivenGeometry
    """
    def getNodeOfControl(ctrl, nodeType):
        """
        Get the sk associated with the control
        :param ctrl: The control
        :return: the sk joint
        """
        nodeOfControl = None
        if cmds.objExists(ctrl) and cmds.attributeQuery('nodesId', node=ctrl, exists=True) and isinstance(nodeType, basestring):
            indices = cmds.getAttr('{0}.nodesId'.format(ctrl), multiIndices=True) or []
            for x in indices:
                inCx = cmds.connectionInfo('{0}.nodes[{1}]'.format(ctrl, x), sfd=True)
                if inCx:
                    node = inCx.split('.')[0]
                    identification = cmds.getAttr('{0}.nodesId[{1}]'.format(ctrl, x))
                    if identification == nodeType:
                        nodeOfControl = node
                        break
        return nodeOfControl

    ctrlShape = None
    if cmds.objExists(drivenGeometry) and dagLib.isDagNode(drivenGeometry) and dagLib.isATransform(ctrl) and isinstance(componentList, (list, tuple)) and len(componentList):
        deformedShape = dagLib.getFirstShape(drivenGeometry)
        if dagLib.isAMesh(deformedShape):
            componentList = cmds.filterExpand(componentList, ex=True, sm=34) or []
            if componentList:
                allFaces = cmds.ls('{0}.f[*]'.format(deformedShape), fl=True)
                facesToRemove = [face.split('.')[-1] for face in list(set(allFaces) - set(componentList))]
                if len(facesToRemove):
                    polyDelFacet = cmds.createNode('polyDelFacet')
                    cmds.connectAttr('{0}.worldMesh'.format(deformedShape), '{0}.inputPolymesh'.format(polyDelFacet), force=True)
                    cmds.setAttr('{0}.inputComponents'.format(polyDelFacet), len(facesToRemove), *facesToRemove, type='componentList')
                    shapeName = nameLib.buildNewName(ctrl, nameVariant='Shape', newPrefix=None)
                    ctrlShape = cmds.createNode('mesh', parent=ctrl, name=shapeName)
                    cmds.setAttr('{0}.isHistoricallyInteresting'.format(ctrlShape), False)
                    transformGeometry = cmds.createNode('transformGeometry')
                    cmds.connectAttr('{0}.output'.format(polyDelFacet), '{0}.inputGeometry'.format(transformGeometry))
                    cmds.connectAttr('{0}.worldInverseMatrix'.format(ctrlShape), '{0}.transform'.format(transformGeometry))
                    cmds.connectAttr('{0}.outputGeometry'.format(transformGeometry), '{0}.inMesh'.format(ctrlShape), force=True)

                    if isinstance(displacement, (tuple, list)):
                        allVtx = cmds.ls('{0}.vtx[*]'.format(ctrlShape), fl=True)
                        cmds.polyMoveVertex(allVtx, localTranslate=displacement)

                    shader = None
                    if not material:
                        material = nameLib.buildNewName(drivenGeometry, nameVariant='', newPrefix='mat')
                        suffix = nameLib.NameParser(ctrl).getNameSuffix()
                        if nameLib.isValidSuffixLocation(suffix):
                            material = nameLib.NameParser(material).setNameSuffix(suffix)
                            material = nameLib.NameParser(material).getShortName()

                    if material and nameLib.isValidObjectName(material) and not cmds.objExists(material):
                        material = cmds.shadingNode('lambert', asShader=True, name=material)
                        shader = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name=('{0}SG'.format(material)))
                        cmds.connectAttr('{0}.outColor'.format(material), '{0}.surfaceShader'.format(shader), force=True)
                    elif cmds.objExists(material):
                        shaders = dgLib.getShadingEngineFromMaterial(material)
                        if shaders:
                            shader = shaders[0]

                    if cmds.objExists(shader):
                        cmds.sets(ctrlShape, edit=True, forceElement=shader)

                        if autoColor:
                            suffix = nameLib.NameParser(ctrl).getNameSuffix()
                            if nameLib.isValidSuffixLocation(suffix):
                                location = nameLib.suffixToLocation(suffix)
                                if location == 'left':
                                    color = (1.0, .0, .0)
                                elif location == 'right':
                                    color = (.0, .0, 1.0)
                                elif location == 'middle':
                                    color = (1.0, 1.0, .0)

                        cmds.setAttr('{0}.color'.format(material), type='double3', *color)
                        cmds.setAttr('{0}.transparency'.format(material), type='double3', *transparency)

                    cmds.setAttr('{0}.displayHandle'.format(ctrl), False)
                    sk = getNodeOfControl(ctrl, nodeType='sk')
                    if sk:
                        setJointDrawStyle(sk, drawStyle='None')

                    if overrideDriven:
                        setDisplayOverrides(deformedShape, enable=True, displayType='Reference')

    else:
        raise ValueError('[createDeformedControlShape] Invalid parameter(s)')
















