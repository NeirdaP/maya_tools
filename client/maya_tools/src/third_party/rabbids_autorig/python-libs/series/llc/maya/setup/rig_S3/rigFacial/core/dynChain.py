# -*- coding: utf-8 -*-
'''
Created on 17 sept. 2015

@author: ogeorges
'''
import maya.cmds as cmds
import maya.mel as mel
from maya.api.OpenMaya import MGlobal
from ..foundations import typeLib, nameLib, dagLib, skeletonLib, \
    riggingLib, dgLib, attributeLib, curveLib, skinClusterLib, animLib
import control
import math


__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2015 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


def duplicateControlTree(cNode, nameVariant, skipControl=False, skipSk=False, skipPose=False, verbose=False):
    """
    Duplicate a branch of controls, this branch will be stored in the rigGroug of the cg
    :param cNode: The maya transform node representing the control
    :param nameVariant: What is add to the baseNames in order to differenciate the hierarchy from the source one
    :param skipControl: If True the controls will not be duplicate
    :param skipSk: if True the skin joints will not be duplicate
    :param verbose: Debug infos if True
    :return: A dictionnary representing the tree
    :rtype:
    """
    roots = {}
    if cmds.objExists(cNode):
        cObject = control.Control(cNode)
        # the duplicate is alway done on the bindPose position
        #
        cgGroup = cObject.getControlGroup()
        cgGroup.goToBindPoseCg()

        cBranch = cObject.listRelativesControl(ad=True)
        cBranch.insert(0, cObject)

        for i, cSource in enumerate(cBranch):  # @UnusedVariable
            fkNode = {}
            sourceControl = cSource.getControl()
            sourceRoot = cSource.getNode('root')
            sourceSk = cSource.getNode('sk')
            newRootName = nameLib.buildNewName(sourceRoot, nameVariant)
            # get the display from the source
            #
            drawStyle = riggingLib.getJointDrawStyle(sourceRoot)
            if not skipControl:
                radius = cmds.getAttr('{0}.radius'.format(sourceRoot))
            else:
                radius = cmds.getAttr('{0}.radius'.format(sourceSk))

            rotateOrder = cmds.getAttr('{0}.rotateOrder'.format(sourceRoot))
            # create the new root
            #
            newRoot = cmds.createNode('joint', name=newRootName)
            fkNode['root'] = newRoot
            # set the display like the source root
            #
            if not skipControl:
                riggingLib.setJointDrawStyle(newRoot, drawStyle)
            else:
                riggingLib.setJointDrawStyle(newRoot, 'Bone')
            cmds.setAttr('{0}.radius'.format(newRoot), radius)
            cmds.setAttr('{0}.rotateOrder'.format(newRoot), rotateOrder)
            # tag the node
            #
            typeLib.ObjectType(newRoot).setRigNodeType('root', lockIt=True)
            # Retreive the worldSpace xforms
            #
            transformations = dagLib.getTransformations(sourceRoot, space='world')
            if not transformations:
                raise RuntimeError('[duplicateControlTree] Unable to retreive the world transformations for transform {0}'.format(sourceRoot))
            # Set the xforms to the newroot
            #
            dagLib.setTransformations(newRoot, transformations)
            # Write the global direction of the joint
            #
            dagLib.writeNodeAxis(newRoot, verbose=False)

            if not skipControl:
                newControlName = nameLib.buildNewName(sourceControl, nameVariant)

                nodeType = cmds.nodeType(sourceControl)

                if 'transform' == nodeType:
                    newControl = cmds.createNode(nodeType, name=newControlName, p=newRoot)
                elif 'joint' == nodeType:
                    newControl = cmds.createNode('joint', name=newControlName, parent=newRoot)
                    cmds.setAttr('{0}.segmentScaleCompensate'.format(newControl), False, lock=True)
                    riggingLib.setJointDrawStyle(newControl, 'None')
                    cmds.setAttr('{0}.radius'.format(newControl), 0)

                cmds.setAttr('{0}.rotateOrder'.format(newControl), rotateOrder)

                fkNode['control'] = newControl
                # Connect the rotateOrders
                #
                cmds.connectAttr('{0}.rotateOrder'.format(newControl), '{0}.rotateOrder'.format(newRoot))
                # Write the global direction of the joint
                #
                dagLib.writeNodeAxis(newControl, verbose=False)
                # Tune the displayOverrides
                #
                overrides = riggingLib.getDisplayOverrides(sourceControl)
                riggingLib.setDisplayOverrides(newControl, enable=overrides['overrideEnabled'], displayType=overrides['overrideDisplayType'], levelOfDetail=overrides['overrideLevelOfDetail'], color=overrides['overrideColor'])
                # Add the attributes
                #
                control.ControlGroup.createControlAttributes(newControl)
                control.ControlGroup.connectParentScale(newControl, newRoot)
                # And copy the setting
                #
                control.Control.copyControlSettings(sourceControl, newControl)
                # get the control set where the source control is eventualy stored
                #
                controlSets = dgLib.listSets(sourceControl)
                if controlSets:
                    dgLib.addToSets(newControl, controlSets[0])
                    # Add the shape only if the control is in a controlSet
                    #
                    iconType = 'none'
                    if dagLib.isAShape(dagLib.getFirstShape(sourceControl)):
                        iconType = 'shape'
                    elif cmds.getAttr('{0}.displayHandle'.format(sourceControl)):
                        iconType = 'handle'

                    mirrorType = cmds.getAttr('{0}.mirrorType'.format(sourceControl), asString=True)
                    if verbose:
                        print newControl, 'iconType:', iconType, 'mirrorType:', mirrorType
                    control.ControlGroup.addShapeToControl(newControl, sourceControl, iconType, mirrorType, mirror=False)

                # search empty index to connect the root previously created
                #
                control.Control.setNodeIdToMultis(newControl, newRoot, 'root')

                if not skipSk:
                    newSkName = nameLib.buildNewName(sourceSk, nameVariant)

                    newSk = cmds.createNode('joint', name=newSkName, parent=newRoot)
                    cmds.setAttr('{0}.segmentScaleCompensate'.format(newSk), False, lock=True)

                    fkNode['sk'] = newSk
                    # Create the attribute to specified that this node is a skinjoint
                    #
                    typeLib.ObjectType(newSk).setRigNodeType('skin', lockIt=True)
                    control.ControlGroup.connectControlToSkin(newControl, newSk)
                    # get the display from the source
                    #
                    radius = cmds.getAttr('{0}.radius'.format(sourceSk))
                    drawStyle = riggingLib.getJointDrawStyle(sourceSk)
                    # set the display like the source sk
                    #
                    nameLib.setLabelsToJoints([newSk])
                    riggingLib.setJointDrawStyle(newSk, drawStyle)
                    # get the skin set where the source control is eventualy stored
                    #
                    skinSets = dgLib.listSets(sourceSk)
                    if skinSets:
                        dgLib.addToSets(newSk, skinSets[0])
                        cmds.setAttr('{0}.radius'.format(newSk), radius)
                    else:
                        cmds.setAttr('{0}.radius'.format(newSk), .0)

                    # search empty index to connect the root previously created
                    #
                    control.Control.setNodeIdToMultis(newControl, newSk, 'sk')

                # Save the current transformation of the control as bindPose
                #
                cNewControl = control.Control(newControl)
                cNewControl.setBindPose()
                sourcePose = cSource.getNode('pose')
                if not skipPose and cmds.objExists(sourcePose):
                    # Creation of the pose node
                    #
                    newPose = cNewControl.addPoseNode()
                    fkNode['pose'] = newPose

            roots[sourceControl] = fkNode
            cParents = cSource.listRelativesControl(p=True)
            if not cParents:
                ro = cSource.getNode('root')
                parents = cmds.listRelatives(ro, p=True, pa=True) or []
                if parents:
                    transformations = dagLib.getTransformationsInSpace(newRoot, parents[0], space='object')
                    # Now parenting the root
                    #
                    newRoot = cmds.parent(newRoot, parents[0], relative=True)[0]

                    if cmds.objectType(parents[0], isAType='joint'):
                        if not cmds.isConnected('{0}.scale'.format(parents[0]), '{0}.inverseScale'.format(newRoot)):
                            cmds.connectAttr('{0}.scale'.format(parents[0]), '{0}.inverseScale'.format(newRoot), force=True)

                    dagLib.setTransformations(newRoot, transformations)
                    cmds.setAttr('{0}.jointOrient'.format(newRoot), .0, .0, .0, type='double3')
                    # Transfert the rotations to the jointOrient
                    #
                    skeletonLib.rotateToJointOrient(newRoot)
            else:
                sourceParentControl = cParents[0].getControl()
                if sourceParentControl in roots:
                    fkNode = roots[sourceParentControl]
                    parent = fkNode['root']
                    if 'sk' in fkNode:
                        parent = fkNode['sk']

                    transformations = dagLib.getTransformationsInSpace(newRoot, parent, space='object')
                    # Now parenting the root
                    #
                    newRoot = cmds.parent(newRoot, parent, relative=True)[0]

                    if cmds.objectType(parent, isAType='joint'):
                        if not cmds.isConnected('{0}.scale'.format(parent), '{0}.inverseScale'.format(newRoot)):
                            cmds.connectAttr('{0}.scale'.format(parent), '{0}.inverseScale'.format(newRoot), force=True)

                    dagLib.setTransformations(newRoot, transformations)
                    cmds.setAttr('{0}.jointOrient'.format(newRoot), .0, .0, .0, type='double3')
                    # Transfert the rotations to the jointOrient
                    #
                    skeletonLib.rotateToJointOrient(newRoot)
                    # search empty index to connect the root previously created
                    #
                    if not skipControl and 'control' in fkNode:
                        control.Control.setNodeIdToMultis(newControl, fkNode['control'], 'parent')
                else:
                    cBranchRoot = cObject.getControlBranchRoot()
                    ro = cBranchRoot.getNode('root')
                    parents = cmds.listRelatives(ro, p=True, pa=True) or []
                    if parents:
                        transformations = dagLib.getTransformationsInSpace(newRoot, parents[0], space='object')
                        # Now parenting the root
                        #
                        newRoot = cmds.parent(newRoot, parents[0], relative=True)[0]

                        if cmds.objectType(parents[0], isAType='joint'):
                            if not cmds.isConnected('{0}.scale'.format(parents[0]), '{0}.inverseScale'.format(newRoot)):
                                cmds.connectAttr('{0}.scale'.format(parents[0]), '{0}.inverseScale'.format(newRoot), force=True)

                        dagLib.setTransformations(newRoot, transformations)
                        cmds.setAttr('{0}.jointOrient'.format(newRoot), .0, .0, .0, type='double3')
                        # Transfert the rotations to the jointOrient
                        #
                        skeletonLib.rotateToJointOrient(newRoot)

    return roots


def findMatrixPlug(node, space='local'):
    """
    Determine which plug should be used
    :param Maya dagNode: node
    :return: matrix plug
    """
    outMatrixPlug = ''
    if cmds.objExists(node):
        ctrl = control.Control.getControlFromNode(node)
        if cmds.objExists(ctrl):
            c = control.Control(ctrl)
            root = c.getNode('root')
            pose = c.getNode('pose')
            sk = c.getNode('sk')
            multMatrix = cmds.createNode('multMatrix')
            cmds.connectAttr(sk + '.matrix', multMatrix + '.matrixIn[0]', force=True)
            if pose:
                cmds.connectAttr(pose + '.matrix', multMatrix + '.matrixIn[1]', force=True)
                if space == 'local':
                    cmds.connectAttr(root + '.matrix', multMatrix + '.matrixIn[2]', force=True)
                elif space == 'world':
                    cmds.connectAttr(root + '.worldMatrix', multMatrix + '.matrixIn[2]', force=True)
                elif space == 'blendable':
                    wtAddMatrix = cmds.createNode('wtAddMatrix')
                    cmds.connectAttr(root + '.worldMatrix', wtAddMatrix + '.wtMatrix[1].matrixIn', force=True)
                    cmds.connectAttr(root + '.matrix', wtAddMatrix + '.wtMatrix[0].matrixIn', force=True)
                    cmds.connectAttr(wtAddMatrix + '.matrixSum', multMatrix + '.matrixIn[2]', force=True)
            else:
                if space == 'local':
                    cmds.connectAttr(root + '.matrix', multMatrix + '.matrixIn[1]', force=True)
                elif space == 'world':
                    cmds.connectAttr(root + '.worldMatrix', multMatrix + '.matrixIn[1]', force=True)
                elif space == 'blendable':
                    wtAddMatrix = cmds.createNode('wtAddMatrix')
                    cmds.connectAttr(root + '.worldMatrix', wtAddMatrix + '.wtMatrix[0].matrixIn', force=True)
                    cmds.connectAttr(root + '.matrix', wtAddMatrix + '.wtMatrix[1].matrixIn', force=True)
                    cmds.connectAttr(wtAddMatrix + '.matrixSum', multMatrix + '.matrixIn[1]', force=True)

            outMatrixPlug = multMatrix + '.matrixSum'
        else:
            if space == 'local':
                outMatrixPlug = node + '.matrix'
            elif space == 'world':
                outMatrixPlug = node + '.worldMatrix'
            elif space == 'blendable':
                wtAddMatrix = cmds.createNode('wtAddMatrix')
                cmds.connectAttr(node + '.worldMatrix', wtAddMatrix + '.wtMatrix[0].matrixIn', force=True)
                cmds.connectAttr(node + '.matrix', wtAddMatrix + '.wtMatrix[1].matrixIn', force=True)
                outMatrixPlug = wtAddMatrix + '.matrixSum'

        return outMatrixPlug


def isBlenderInstalled(transform):
    """
    Test if a blender between two chains has been installed
    :param: transform, the joint or transform to test
    :return: boolean
    """
    isBlenderInstalled = False
    if cmds.objExists(transform) and cmds.objectType(transform, isAType='transform'):
        pairBlend = dgLib.getPrunedFirstTypedConnected('pairBlend', transform, returnPlug=False, source=True, destination=True, pruneType='transform', depth=-1, verbose=False)
        if cmds.objExists(pairBlend):
            decomposeMatrix = dgLib.getFirstTypedConnected('decomposeMatrix', pairBlend, returnPlug=False, source=True, destination=False, depth=1, verbose=False)
            if cmds.objExists(decomposeMatrix):
                isBlenderInstalled = True

    return isBlenderInstalled


def installBlender(jointA, jointB, jointC, blenderNode='', blenderAttr='blend', localNode='', localAttr='local', space='local', verbose=False):
    """
    Install a blending system between jointA, jointB and output to jointC
    The system can blend in local or world space
    :param jointA: Source jointA
    :param jointB: Source jointB
    :param jointC: Destination jointC
    :param blenderNode: Where the blend attr is created
    :param blenderAttr: the name of the blender attr
    :param localNode: Where the local attr is created
    :param localAttr: the name of the local to world blend attr
    :param space: The space of blend
    :param verbose: print debug info if True
    """
    if cmds.objExists(jointA) and cmds.objExists(jointB) and cmds.objExists(jointC):
        outMatrixPlugA = findMatrixPlug(jointA, space)
        outMatrixPlugB = findMatrixPlug(jointB, space)

        if verbose:
            print '________________________________________________________________________'
            print 'Instal blender between ', jointA, 'and', jointB, 'output to', jointC
            print 'outMatrixPlugA: ', outMatrixPlugA
            print 'outMatrixPlugB: ', outMatrixPlugB

        if space == 'blendable':
            if not cmds.objExists(localNode):
                localNode = jointC

            if not cmds.attributeQuery(localAttr, n=localNode, exists=True):
                cmds.addAttr(localNode, k=True, ln=localAttr, at='double', min=.0, max=1.0, dv=1.0)

            localPlug = localNode + '.' + localAttr
            reverseLocal = cmds.createNode('reverse')
            cmds.connectAttr(localPlug, reverseLocal + '.inputX', force=True)

            if verbose:
                print '\tblendable space:'

            nodeA = attributeLib.nodeFromPlug(outMatrixPlugA)
            if cmds.nodeType(nodeA) == 'wtAddMatrix':
                wtAddMatrixA = nodeA
            else:
                wtAddMatrixA = dgLib.getFirstTypedConnected('wtAddMatrix', nodeA, False, True, False, 1, False)

            if verbose:
                print 'wtAddMatrixA:', wtAddMatrixA

            cmds.connectAttr(reverseLocal + '.outputX', wtAddMatrixA + '.wtMatrix[0].weightIn', force=True)
            cmds.connectAttr(localPlug, wtAddMatrixA + '.wtMatrix[1].weightIn', force=True)

            nodeB = attributeLib.nodeFromPlug(outMatrixPlugB)
            if cmds.nodeType(nodeB) == 'wtAddMatrix':
                wtAddMatrixB = nodeB
            else:
                wtAddMatrixB = dgLib.getFirstTypedConnected('wtAddMatrix', nodeB, False, True, False, 1, False)

            if verbose:
                print 'wtAddMatrixB:', wtAddMatrixB

            cmds.connectAttr(reverseLocal + '.outputX', wtAddMatrixB + '.wtMatrix[0].weightIn', force=True)
            cmds.connectAttr(localPlug, wtAddMatrixB + '.wtMatrix[1].weightIn', force=True)

        rootC = jointC
        ctrlC = control.Control.getControlFromNode(jointC)
        if cmds.objExists(ctrlC):
            rootC = control.Control(ctrlC).getNode('root')

        cpm = cmds.createNode('composeMatrix')
        cmds.connectAttr(rootC + '.jointOrient', cpm + '.inputRotate', force=True)
        joInverseMat = cmds.createNode('inverseMatrix')
        cmds.connectAttr(cpm + '.outputMatrix', joInverseMat + '.inputMatrix', force=True)

        if space == 'world' or space == 'blendable':
            multMatrixToWorldA = cmds.createNode('multMatrix', name='multMatrixToWorldA#')
            cmds.connectAttr(outMatrixPlugA, multMatrixToWorldA + '.matrixIn[0]', force=True)

            multMatrixToWorldB = cmds.createNode('multMatrix', name='multMatrixToWorldB#')
            cmds.connectAttr(outMatrixPlugB, multMatrixToWorldB + '.matrixIn[0]', force=True)

            if space == 'world':
                cmds.connectAttr(rootC + '.parentInverseMatrix', multMatrixToWorldA + '.matrixIn[1]', force=True)
                cmds.connectAttr(rootC + '.parentInverseMatrix', multMatrixToWorldB + '.matrixIn[1]', force=True)
            elif space == 'blendable':
                wtAddMatrix = cmds.createNode('wtAddMatrix')
                identityMatrix = cmds.createNode('composeMatrix')
                cmds.connectAttr(rootC + '.parentInverseMatrix', wtAddMatrix + '.wtMatrix[0].matrixIn', force=True)
                cmds.connectAttr(identityMatrix + '.outputMatrix', wtAddMatrix + '.wtMatrix[1].matrixIn', force=True)
                cmds.connectAttr(reverseLocal + '.outputX', wtAddMatrix + '.wtMatrix[0].weightIn', force=True)
                cmds.connectAttr(localPlug, wtAddMatrix + '.wtMatrix[1].weightIn', force=True)

                cmds.connectAttr(wtAddMatrix + '.matrixSum', multMatrixToWorldA + '.matrixIn[1]', force=True)
                cmds.connectAttr(wtAddMatrix + '.matrixSum', multMatrixToWorldB + '.matrixIn[1]', force=True)

            outMatrixPlugT1 = multMatrixToWorldA + '.matrixSum'
            outMatrixPlugT2 = multMatrixToWorldB + '.matrixSum'

        elif space == 'local' or space == 'blendable':
            outMatrixPlugT1 = outMatrixPlugA
            outMatrixPlugT2 = outMatrixPlugB

        multMatrixJoInverseMatA = cmds.createNode('multMatrix', name='multMatrixJoInverseMatA#')
        cmds.connectAttr(outMatrixPlugT1, multMatrixJoInverseMatA + '.matrixIn[0]', force=True)
        cmds.connectAttr(joInverseMat + '.outputMatrix', multMatrixJoInverseMatA + '.matrixIn[1]', force=True)
        outMatrixPlugR1 = multMatrixJoInverseMatA + '.matrixSum'

        multMatrixJoInverseMatB = cmds.createNode('multMatrix', name='multMatrixJoInverseMatB#')
        cmds.connectAttr(outMatrixPlugT2, multMatrixJoInverseMatB + '.matrixIn[0]', force=True)
        cmds.connectAttr(joInverseMat + '.outputMatrix', multMatrixJoInverseMatB + '.matrixIn[1]', force=True)
        outMatrixPlugR2 = multMatrixJoInverseMatB + '.matrixSum'

        dcpmT1 = cmds.createNode('decomposeMatrix', name='decomposeMatrix#T1')
        cmds.connectAttr(outMatrixPlugT1, dcpmT1 + '.inputMatrix', force=True)

        dcpmR1 = cmds.createNode('decomposeMatrix', name='decomposeMatrix#R1')
        cmds.connectAttr(outMatrixPlugR1, dcpmR1 + '.inputMatrix', force=True)

        dcpmT2 = cmds.createNode('decomposeMatrix', name='decomposeMatrix#T2')
        cmds.connectAttr(outMatrixPlugT2, dcpmT2 + '.inputMatrix', force=True)

        dcpmR2 = cmds.createNode('decomposeMatrix', name='decomposeMatrix#R2')
        cmds.connectAttr(outMatrixPlugR2, dcpmR2 + '.inputMatrix', force=True)

        pairBlend = cmds.createNode('pairBlend')
        cmds.setAttr('{0}.rotInterpolation'.format(pairBlend), 1)
        cmds.connectAttr(dcpmT1 + '.outputTranslate', pairBlend + '.inTranslate1', force=True)
        cmds.connectAttr(dcpmR1 + '.outputRotate', pairBlend + '.inRotate1', force=True)
        cmds.connectAttr(dcpmT2 + '.outputTranslate', pairBlend + '.inTranslate2', force=True)
        cmds.connectAttr(dcpmR2 + '.outputRotate', pairBlend + '.inRotate2', force=True)

        cmds.connectAttr(pairBlend + '.outTranslate', rootC + '.translate', force=True)
        cmds.connectAttr(pairBlend + '.outRotate', rootC + '.rotate', force=True)
        cmds.connectAttr(rootC + '.rotateOrder', pairBlend + '.rotateOrder', force=True)

        blendColors = cmds.createNode('blendColors')
        cmds.connectAttr(dcpmT1 + '.outputScale', blendColors + '.color2', force=True)
        cmds.connectAttr(dcpmT2 + '.outputScale', blendColors + '.color1', force=True)
        cmds.connectAttr(blendColors + '.output', rootC + '.scale', force=True)

        if not cmds.objExists(blenderNode):
            blenderNode = jointC

        if not cmds.attributeQuery(blenderAttr, n=blenderNode, exists=True):
            cmds.addAttr(blenderNode, k=True, ln=blenderAttr, at='double', min=.0, max=1.0, dv=.0)

        blenderPlug = blenderNode + '.' + blenderAttr

        cmds.connectAttr(blenderPlug, pairBlend + '.weight', force=True)
        cmds.connectAttr(blenderPlug, blendColors + '.blender', force=True)


def installChainBlender(rootA, rootB, rootC, blenderNode='', blenderAttr='blend', localNode='', localAttr='local', space='local', verbose=False):
    """
    Install a blender between two chain
    :param blenderNode: Where the blend attr is created
    :param blenderAttr: the name of the blender attr
    :param localNode: Where the local attr is created
    :param localAttr: the name of the local to world blend attr
    :param space: The space of blend
    :param verbose: print debug info if True
    """
    if cmds.objExists(rootA) and cmds.objExists(rootB) and cmds.objExists(rootC):
        chainA = []
        ctrlA = control.Control.getControlFromNode(rootA)
        if cmds.objExists(ctrlA):
            cA = control.Control(ctrlA)
            chainA = cA.listRelativesControl(ad=True)
            chainA.insert(0, cA)
            tmp = []
            for c in chainA:
                tmp.append(c.getControl())
            chainA = tmp
        elif cmds.objectType(rootA, isType='joint'):
            chainA = cmds.listRelatives(rootA, ad=True, pa=True, typ='joint')[::-1]
            chainA.insert(0, rootA)
        else:
            raise RuntimeError('[installChainBlender] Only hierarchy of controls or hierarchy of joints are supported')

        chainB = []
        ctrlB = control.Control.getControlFromNode(rootB)
        if cmds.objExists(ctrlB):
            cB = control.Control(ctrlB)
            chainB = cB.listRelativesControl(ad=True)
            chainB.insert(0, cB)
            tmp = []
            for c in chainB:
                tmp.append(c.getControl())
            chainB = tmp
        elif cmds.objectType(rootB, isType='joint'):
            chainB = cmds.listRelatives(rootB, ad=True, pa=True, typ='joint')[::-1]
            chainB.insert(0, rootB)
        else:
            raise RuntimeError('[installChainBlender] Only hierarchy of controls or hierarchy of joints are supported')

        chainC = []
        ctrlC = control.Control.getControlFromNode(rootC)
        if cmds.objExists(ctrlC):
            cC = control.Control(ctrlC)
            chainC = cC.listRelativesControl(ad=True)
            chainC.insert(0, cC)
            tmp = []
            for c in chainC:
                tmp.append(c.getControl())
            chainC = tmp
        elif cmds.objectType(rootC, isType='joint'):
            chainC = cmds.listRelatives(rootC, ad=True, pa=True, typ='joint')[::-1]
            chainC.insert(0, rootC)
        else:
            raise RuntimeError('[installChainBlender] Only hierarchy of controls or hierarchy of joints are supported')

        if len(chainA) != len(chainB) or len(chainA) != len(chainC):
            raise RuntimeError('[installChainBlender] The three hierarchy must have the same number of elements')

        for i in xrange(len(chainA)):
            jointA = chainA[i]
            jointB = chainB[i]
            jointC = chainC[i]
            if i != 0:
                installBlender(jointA, jointB, jointC, blenderNode=blenderNode, blenderAttr=blenderAttr, localNode=localNode, localAttr=localAttr, space=space, verbose=verbose)
            else:
                installBlender(jointA, jointB, jointC, blenderNode=blenderNode, blenderAttr=blenderAttr, localNode=localNode, localAttr=localAttr, space='world', verbose=verbose)


def smoothWeightedCurveCvs(curve, iterations=1, verbose=False):
    """
    Smooth the weight of the cv between influences
    :param curve: The nurbs curve
    :param iterations: How many times the algo is applied
    :param verbose: Debug info

    array = range(20)
    incCount = 1
    start = 3
    end = len(array) - start
    for idx in xrange(start, end):
        for inc in xrange(incCount):
            previousIdx = (idx % len(array)) - (inc + 1)
            nextIdx = (idx + (inc + 1)) % len(array)
            print array[previousIdx], array[idx], array[nextIdx]
    """
    iterations = max(1, iterations)  # ensure that there is at least one iteration
    success = True
    if not cmds.objExists(curve):
        raise ValueError('[smoothWeightedCurveCvs] Supplied object {0} does not exist'.format(curve))

    nodeType = cmds.nodeType(curve)
    curveShape = ''
    if nodeType == 'transform':
        shapes = cmds.listRelatives(curve, shapes=True, noIntermediate=True, path=True)
        if shapes:
            if cmds.objectType(shapes[0], isAType='nurbsCurve'):
                curveShape = shapes[0]
            else:
                raise ValueError('[smoothWeightedCurveCvs] Supplied node is not a nurbsCurve')
        else:
            raise ValueError('[smoothWeightedCurveCvs] Supplied node is not a nurbsCurve')
    else:
        if cmds.objectType(curve, isAType='nurbsCurve'):
            curveShape = curve
        else:
            raise ValueError('[smoothWeightedCurveCvs] Supplied node is not a nurbsCurve')

    if not curveShape:
        success = False
        return success

    # retreive skinCluster and weighted influences
    #
    skinCluster = dgLib.getFirstTypedConnected('skinCluster', curveShape, returnPlug=False, source=True, destination=False, depth=-1, verbose=False)
    if not cmds.objExists(skinCluster):
        raise ValueError('[smoothWeightedCurveCvs] No skinCluster found in the history of {0}'.format(curve))

    influences = cmds.skinCluster(skinCluster, query=True, influence=True)

    if len(influences) < 2:
        raise RuntimeError('[smoothWeightedCurveCvs] SkinCluster must have at least 2 influences')

    # cvCount = cmds.getAttr((curveShape + '.controlPoints'), size=True)
    cvCount = len(cmds.ls((curveShape + '.cv[*]'), fl=True) or [])
    # Store the initial values
    #
    weighting = []
    for i in xrange(cvCount):
        currentCv = '{0}.controlPoints[{1}]'.format(curveShape, i)
        currentInfForCv = set(cmds.skinPercent(skinCluster, currentCv, query=True, transform=None) or [])
        transforms, values = [], []
        for inf in currentInfForCv:
            weight = cmds.skinPercent(skinCluster, currentCv, transform=inf, query=True)
            if weight > .0:
                transforms.append(inf)
                values.append(weight)

        weighting.append([transforms, values])

    ###########################################################################
    # if verbose:
    #     print 'weighting'
    #     pprint(weighting)
    ###########################################################################

    # Copy the list
    #
    weightingCopy = weighting[:]
    if verbose:
        weightingBefore = weighting[:]

    incCount = 1  # @UnusedVariable
    start = 1
    form = cmds.getAttr((curveShape + '.form'), asString=True)
    if form == 'Open':
        shapeOrig = dagLib.findShapeOrig(curveShape)
        shapeOrigForm = cmds.getAttr((shapeOrig + '.form'), asString=True)
        if shapeOrigForm == 'Closed':
            form = 'Closed'

    if form == 'Periodic' or form == 'Closed':
        start = 0
    end = len(weighting) - start

    it = 0
    while it < iterations:
        for idx in xrange(start, end):  # first and last cv won't be smoothed
            inc = 0
            previousIdx = (idx % len(weighting)) - (inc + 1)
            nextIdx = (idx + (inc + 1)) % len(weighting)

            previousInfForCv = weighting[previousIdx][0]
            currentInfForCv = weighting[idx][0]
            nextInfForCv = weighting[nextIdx][0]

            infForCv = list(set(previousInfForCv) | set(currentInfForCv) | set(nextInfForCv))  # Return a list with elements from the set and all others
            transforms, values = [], []
            for inf in infForCv:
                weights = []
                weightPrev = .0
                if inf in previousInfForCv:
                    index = previousInfForCv.index(inf)
                    weightPrev = weighting[previousIdx][1][index]
                weights.append(weightPrev)

                weightCurrent = .0
                if inf in currentInfForCv:
                    index = currentInfForCv.index(inf)
                    weightCurrent = weighting[idx][1][index]
                weights.append(weightCurrent)

                weightNext = .0
                if inf in nextInfForCv:
                    index = nextInfForCv.index(inf)
                    weightNext = weighting[nextIdx][1][index]
                weights.append(weightNext)

                sumWeights = sum(weights)
                if sumWeights:
                    averageWeight = sumWeights / len(weights)
                    transforms.append(inf)
                    values.append(averageWeight)

            weightSum = sum(values)
            for i, w in enumerate(values):
                values[i] = round((w / weightSum), 3)

            weightingCopy[idx] = [transforms, values]

        # print 'weighting start:', weighting[start], 'weightingCopy start:', weightingCopy[start], 'weighting end:', weighting[end - 1], 'weightingCopy end:', weightingCopy[end - 1]
        weighting = weightingCopy[:]

        it += 1

    # Fix for Closed curve
    # average again the first + 1 and last - 1 cv and set the result on first and last
    #
    if form == 'Closed':
        previousIdx = len(weighting) - 2
        nextIdx = 1

        previousInfForCv = weighting[previousIdx][0]
        currentInfForCv = weighting[0][0]
        nextInfForCv = weighting[nextIdx][0]

        infForCv = list(set(previousInfForCv) | set(currentInfForCv) | set(nextInfForCv))  # Return a list with elements from the set and all others
        transforms, values = [], []
        for inf in infForCv:
            weights = []
            weightPrev = .0
            if inf in previousInfForCv:
                index = previousInfForCv.index(inf)
                weightPrev = weighting[previousIdx][1][index]
            weights.append(weightPrev)

            weightCurrent = .0
            if inf in currentInfForCv:
                index = currentInfForCv.index(inf)
                weightCurrent = weighting[0][1][index]
            weights.append(weightCurrent)

            weightNext = .0
            if inf in nextInfForCv:
                index = nextInfForCv.index(inf)
                weightNext = weighting[nextIdx][1][index]
            weights.append(weightNext)

            sumWeights = sum(weights)
            if sumWeights:
                averageWeight = sumWeights / len(weights)
                transforms.append(inf)
                values.append(averageWeight)

        weightSum = sum(values)
        for i, w in enumerate(values):
            values[i] = round((w / weightSum), 3)

        weighting[0] = [transforms, values]
        weighting[len(weighting) - 1] = [transforms, values]

    # Now re-applying the weights
    #
    cmds.setAttr('{0}.normalizeWeights'.format(skinCluster), 0)  # De-activate the normalization
    for i in xrange(len(weighting)):
        currentCv = '{0}.controlPoints[{1}]'.format(curveShape, i)
        # Zero out the residual weights
        #
        currentInfForCv = cmds.skinPercent(skinCluster, currentCv, query=True, transform=None)
        for inf in currentInfForCv:
            cmds.skinPercent(skinCluster, currentCv, transformValue=[inf, .0])

        # Set the smoothed weights
        #
        if verbose:
            print i, 'before:', weightingBefore[i], 'after:', weighting[i]

        transforms, values = weighting[i]
        for j in xrange(len(transforms)):
            cmds.skinPercent(skinCluster, currentCv, transformValue=(transforms[j], values[j]))

    cmds.setAttr('{0}.normalizeWeights'.format(skinCluster), 1)  # Interactive normalisation
    cmds.skinCluster(skinCluster, edit=True, forceNormalizeWeights=True)

    return success

def weightCurveCvs(curve, method='Quadratic', threshold=0.01, verbose=False):
    """
    Weight curve cv (a skinCluster must be apply first)
    :param curve: The nurbs curve
    :param method: linear or quadratic falloff (linear adapted for degree one curves, quadratic for curve with a higher continuity)
    :param threshold: Weights under this threshold are considered null
    :param verbose: Debug info
    """
    if verbose:
        from pprint import pprint
    success = True
    epsilon = .001
    if not cmds.objExists(curve):
        raise ValueError('[weightCurveCvs] Supplied object {0} does not exist'.format(curve))

    nodeType = cmds.nodeType(curve)
    curveShape = ''
    if nodeType == 'transform':
        shapes = cmds.listRelatives(curve, shapes=True, noIntermediate=True, path=True)
        if shapes:
            if cmds.objectType(shapes[0], isAType='nurbsCurve'):
                curveShape = shapes[0]
            else:
                raise ValueError('[weightCurveCvs] Supplied node is not a nurbsCurve')
        else:
            raise ValueError('[weightCurveCvs] Supplied node is not a nurbsCurve')
    else:
        if cmds.objectType(curve, isAType='nurbsCurve'):
            curveShape = curve
        else:
            raise ValueError('[weightCurveCvs] Supplied node is not a nurbsCurve')

    if not curveShape:
        success = False
        return success

    # retreive skinCluster and weighted influences
    #
    skinCluster = dgLib.getFirstTypedConnected('skinCluster', curveShape, returnPlug=False, source=True, destination=False, depth=-1, verbose=False)
    if not cmds.objExists(skinCluster):
        raise ValueError('[weightCurveCvs] No skinCluster found in the history of {0}'.format(curve))

    influences = cmds.skinCluster(skinCluster, query=True, influence=True)

    if len(influences) < 2:
        cmds.warning('[weightCurveCvs] SkinCluster must have at least 2 influences')
        return

    deformerSets = cmds.listConnections(skinCluster, s=False, d=True, type='objectSet')
    objectSet = ''
    if deformerSets:
        objectSet = deformerSets[0]
    else:
        MGlobal.displayError('[copyDeformerWeights] Unable to find the objectSet for deformer {0}'.format(skinCluster))
        return False

    # members = cmds.sets(objectSet, query=True) or []

    cvCount = cmds.getAttr((curveShape + '.controlPoints'), size=True)
    form = cmds.getAttr((curveShape + '.form'), asString=True)
    if form == 'Open':
        shapeOrig = dagLib.findShapeOrig(curveShape)
        shapeOrigForm = cmds.getAttr((shapeOrig + '.form'), asString=True)
        if shapeOrigForm == 'Closed':
            form = 'Closed'

    degree = cmds.getAttr((curveShape + '.degree'))  # @UnusedVariable

    cmds.setAttr('{0}.normalizeWeights'.format(skinCluster), 0)

    uInfluences = []
    for influence in influences:
        worldPosInf = cmds.xform(influence, q=True, t=True, ws=True)
        result = curveLib.getClosestPointOnCurve(curveShape, worldPosInf)
        uInfluences.append([influence, round(result[1], 6)])  # [influenceName, paramU]

    uInfluences = sorted(uInfluences, key=lambda x: x[1], reverse=False)

    uDistances = []
    for i in xrange(len(uInfluences)):
        if i == 0:
            uDistances.append(abs(uInfluences[i + 1][1] - uInfluences[i][1]))
        else:
            uDistances.append(abs(uInfluences[i][1] - uInfluences[i - 1][1]))

    cvs = []
    for i in range(0, cvCount):
        cv = '{0}.controlPoints[{1}]'.format(curveShape, i)
        worldPosCv = cmds.xform(cv, q=True, t=True, ws=True)
        result = curveLib.getClosestPointOnCurve(curveShape, worldPosCv)
        if result:
            uCv = round(result[1], 6)
            cvs.append([i, uCv])
        else:
            raise RuntimeError('[weightCurveCvs] Unable to retreive uParam for cv {0}'.format(cv))

    if verbose:
        print 'uInfluences:', uInfluences
        print 'uDistances:', uDistances
        print 'cvs:', cvs

    for i, cvInfo in enumerate(cvs):
        index = cvInfo[0]
        cv = '{0}.controlPoints[{1}]'.format(curveShape, index)

        if not cmds.sets(cv, isMember=objectSet):
            cmds.sets(cv, edit=True, forceElement=objectSet)

        uCv = cvInfo[1]
        if verbose:
            print('#{0} index {1}, {2}'.format(i, index, uCv))
        infDistUparam = []
        for j, uInfluence in enumerate(uInfluences):
            influence = uInfluence[0]
            uInf = uInfluence[1]
            dFalloff = uDistances[j]
            if form == 'Open':
                if uCv > uInf:  # for cv greater than uInf the falloff of the next influence is used if this falloff is greather than the current one
                    if j < (len(uInfluences) - 1):
                        if uDistances[j + 1] > dFalloff:
                            dFalloff = uDistances[j + 1]
                    else:
                        infDistUparam.append([influence, .0, uInf])  # for the last influence on an open curve, cv greater than uInf are weighted at 1.0 to the last inf
                elif uCv < uInf:  # for the first influence on an open curve, cv least than uInf are weighted at 1.0 to the first inf
                    if j == 0:
                        infDistUparam.append([influence, .0, uInf])

            elif form == 'Periodic' or form == 'Closed':
                uFirtInf = uInf
                uLastInf = uInfluences[-1][1]
                # We need to compute the falloff of the last influence to check if the current cv is influenced, and in this case, add the last Inluence
                # the case is valid only for cv between these two influences -> (uCv <= uFirtInf or uCv >= uLastInf)
                #
                if j == 0 and (uCv <= uFirtInf or uCv >= uLastInf):
                    if verbose:
                        print '\tFirst and last uParam:', uFirtInf, uLastInf
                    curveValues = curveLib.getNurbsCurveValues(curve)
                    minValue = curveValues[0]
                    maxValue = curveValues[1]
                    if verbose:
                        print '\tmin and max curve values:', minValue, maxValue
                    # Compute the falloff of the last influence, distance U between lastInf and firstInf
                    #
                    dFalloffLast = uFirtInf + ((maxValue - minValue) - uLastInf)
                    if verbose:
                        print '\tinfluence : dFalloff/influence:dFalloffLast for periodic:', influence, ':', dFalloff, '/', uInfluences[-1][0], ':', dFalloffLast

                    if dFalloffLast > dFalloff:
                        dFalloff = dFalloffLast

                    # Calculate if the cv is influenced by the last influence
                    #
                    if uCv >= uLastInf:
                        uDistance = uCv - uLastInf
                    else:
                        uDistance = uCv + ((maxValue - minValue) - uLastInf)

                    if verbose:
                        print '\tdistance influence ', uInfluences[-1][0], '-> cv[', index, ']:', uDistance

                    if uDistance <= dFalloff:
                        infDistUparam.append([uInfluences[-1][0], uDistance, uLastInf])
                        if verbose:
                            print '\tadd influence:', uInfluences[-1][0]
                    # Calculate if the cv is influenced by the first influence
                    #
                    if uCv > uFirtInf:  # uCv >= uFirtInf before fix for Closed
                        uDistance = uFirtInf + ((maxValue - minValue) - uCv)
                    else:
                        uDistance = abs(uCv - uFirtInf)

                    if verbose:
                        print '\tdistance influence ', influence, '-> cv[', index, ']:', uDistance

                    if uDistance <= dFalloff:
                        infDistUparam.append([influence, uDistance, uFirtInf])
                        if verbose:
                            print '\tadd influence:', influence

                    break  # We don't need to compute the weight for the other influences

            uDistance = abs(uCv - uInf)

            if verbose:
                print 'distance influence ', influence, '-> cv[', index, ']:', uDistance
            if uDistance < dFalloff:
                infDistUparam.append([influence, uDistance, uInf])
                if verbose:
                    print 'add influence:', influence

        # sort the list base on the uDistance (smallest to greatest)
        #
        infDistUparamSorted = sorted(infDistUparam, key=lambda x: x[1], reverse=False)[0:2]  # The logical way to weight a cv in the u space is that it can only be influenced by 2 joint at once

        if verbose:
            print 'infDistUparamSorted'
            pprint(infDistUparamSorted)

        infWeights = []
        weightsSum = 0.0
        for infDist in infDistUparamSorted:
            uInfDist = infDist[1]
            if uInfDist <= epsilon:
                weight = 1.0
                del infWeights[:]
                weightsSum = 1.0
                infWeights.append([infDist[0], weight])
                break
            else:
                if method == 'Quadratic':
                    weight = 1.0 / math.pow(uInfDist, 2)
                elif method == 'Linear':
                    weight = 1.0 / uInfDist

            weightsSum += weight
            infWeights.append([infDist[0], weight])

        ###########################################################
        # Normalization
        if verbose:
            print 'assign to cv', cv, 'post normalization'
        for i, infWeight in enumerate(infWeights):
            w = round((infWeight[1] / weightsSum), 3)
            if w < threshold:
                w = .0
                if verbose:
                    print 'zero out weight under threshold!!'
            infWeights[i] = [infWeight[0], w]
            if verbose:
                print '\tInfluence: ', infWeights[i][0], 'weight:', infWeights[i][1]

        # Zero out the residual weights
        #
        currentInfForCv = cmds.skinPercent(skinCluster, cv, query=True, transform=None)
        for inf in currentInfForCv:
            cmds.skinPercent(skinCluster, cv, transformValue=[inf, .0])

        # Setting the computed weights
        #
        cmds.skinPercent(skinCluster, cv, transformValue=infWeights)

    cmds.setAttr('{0}.normalizeWeights'.format(skinCluster), 1)  # Interactive normalisation
    cmds.skinCluster(skinCluster, edit=True, forceNormalizeWeights=True)

    return success


def installStretchyness(ikChain, curve, stretchMethod='Local', boneDirection='X', localSystem=True,
                        stretchAttr='stretch',
                        squash=True, squashAttr='squash', squashPower=.5, squashPowerAttr='squashPower',
                        maxValue=1.0, verbose=False):
    """
    install the strechy system on a bone described by startJoint and endJoint
    :param startJoint: The start of the bone
    :param endjoint: The end of the bone
    :param curve: the curve wher the point on curve info are connected
    :param str stretchMethod: The method of calcul for the stretch, Local by using pointOnCurveInfo nodes, Global by using a curveInfo node
    :param boolean localSystem: if the strechy system is a local system whithout any dependance of the scale of a parent
    :param unicode stretchAttr: The name of the attribute driving the stretch
    :param squash: If the bone can be scaled
    :param unicode squashAttr: The name of the attribute driving the squash
    :param float squashPower: The strength of the squash, the equation to aproximate a squash is 1/sqrt(ratio)
    :param unicode squashPowerAttr: The name of the attribute driving the squash power
    :param float maxValue: The value max at which the stretch and squash are at 100%
    :param verbose: Debug infos if True
    :TODO: verify all the created nodes are returned
    """

    def installLocalStretchyness(startBone, endBone, curve, boneDirection='X', localSystem=False,
                                 stretchAttr='stretch',
                                 squash=True, squashAttr='squash', squashPower=.5, squashPowerAttr='squashPower',
                                 maxValue=1.0, verbose=False):
        """
        install the strechy system on a bone described by startJoint and endJoint
        :param startJoint: The start of the bone
        :param endjoint: The end of the bone
        :param curve: the curve wher the point on curve info are connected
        :param boolean localSystem: if the strechy system is a local system whithout any dependance of the scale of a parent
        :param unicode stretchAttr: The name of the attribute driving the stretch
        :param squash: If the bone can be scaled
        :param unicode squashAttr: The name of the attribute driving the squash
        :param float squashPower: The strength of the squash, the equation to aproximate a squash is 1/sqrt(ratio)
        :param unicode squashPowerAttr: The name of the attribute driving the squash power
        :param float maxValue: The value max at which the stretch and squash are at 100%
        :param verbose: Debug infos if True
        """
        scaleAttributes = {'X': ('Y', 'Z'), 'Y': ('Z', 'X'), 'Z': ('X', 'Y')}
        results = []
        if not cmds.objExists(startBone) or not cmds.objectType(startBone, isAType='joint'):
            raise ValueError('[installStretchyness] Supplied start node {0} does not exist or is not a joint'.format(startBone))

        if not cmds.objExists(endBone) or not cmds.objectType(endBone, isAType='joint'):
            raise ValueError('[installStretchyness] Supplied end node {0} does not exist or is not a joint'.format(endBone))

        if cmds.objExists(curve):
            nurbsCurve = dagLib.getFirstShape(curve)
            if not dagLib.isANurbsCurve(nurbsCurve):
                raise ValueError('[installStretchyness] The supplied object {0} is not a nurbsCurve'.format(curve))
        else:
            raise ValueError('[installStretchyness] The supplied object {0} does not exist'.format(curve))

        boneDirection = boneDirection.upper()
        directionAttr = 'translate{0}'.format(boneDirection)
        if not cmds.attributeQuery(directionAttr, n=endBone, exists=True):
            raise ValueError('[installStretchyness] Supplied bone direction "{0}" is invalid, must be X, Y, or Z'.format(boneDirection))

        scaleAttrs = scaleAttributes[boneDirection]

        length = cmds.getAttr('{0}.{1}'.format(endBone, directionAttr))

        joints = [startBone, endBone]
        nameVariants = ['Start', 'End']
        pointOnCurveInfos = []
        for i, joint in enumerate(joints):
            np = nameLib.NameParser(joint)
            jointBaseName = np.getBaseName()
            jointNameIndex = np.getNameIndex()
            jointBaseName += nameVariants[i]
            jointBaseName += jointNameIndex
            jointNameSuffix = np.getNameSuffix()
            if jointNameSuffix:
                jointNameSuffix = '_' + jointNameSuffix

            pointOnCurveInfoName = 'poci_' + jointBaseName + jointNameSuffix
            pointOnCurveInfo = cmds.createNode('pointOnCurveInfo', name=pointOnCurveInfoName)
            results.append(pointOnCurveInfo)
            pointOnCurveInfos.append(pointOnCurveInfo)
            if not localSystem:
                outCurvePlug = cmds.listHistory(nurbsCurve, query=True, futureWorldAttr=True)[0]
            else:
                outCurvePlug = cmds.listHistory(nurbsCurve, query=True, futureLocalAttr=True)[0]

            inPointOnCurveInfoPlug = pointOnCurveInfo + '.inputCurve'
            cmds.connectAttr(outCurvePlug, inPointOnCurveInfoPlug)
            pointOnCurveParameterPlug = '{0}.parameter'.format(pointOnCurveInfo)
            parameterU = curveLib.getParamUOnCurve(joint, nurbsCurve, normalized=False)
            cmds.setAttr(pointOnCurveParameterPlug, parameterU)

        distanceBetween = cmds.createNode('distanceBetween', name=(startBone + 'DistanceBetween'))
        results.append(distanceBetween)
        cmds.connectAttr('{0}.position'.format(pointOnCurveInfos[0]), '{0}.point1'.format(distanceBetween))
        cmds.connectAttr('{0}.position'.format(pointOnCurveInfos[1]), '{0}.point2'.format(distanceBetween))

        blendStretch = cmds.createNode('blendTwoAttr', name=(startBone + 'BlendStretch'))
        results.append(blendStretch)
        cmds.setAttr('{0}.input[0]'.format(blendStretch), length, lock=True)
        if length < .0:
            mult = cmds.createNode('multDoubleLinear')
            cmds.setAttr('{0}.input1'.format(mult), -1.0)
            cmds.connectAttr('{0}.distance'.format(distanceBetween), '{0}.input2'.format(mult))
            cmds.connectAttr('{0}.output'.format(mult), '{0}.input[1]'.format(blendStretch))
        else:
            cmds.connectAttr('{0}.distance'.format(distanceBetween), '{0}.input[1]'.format(blendStretch))

        if not cmds.attributeQuery(stretchAttr, n=startBone, exists=True):
            cmds.addAttr(startBone, k=True, ln=stretchAttr, at='double', min=.0, max=maxValue, dv=.0)

        blendStretchPlug = startBone + '.' + stretchAttr
        if maxValue != 1.0:
            setRange = cmds.createNode('setRange')
            results.append(setRange)
            cmds.connectAttr(blendStretchPlug, '{0}.valueX'.format(setRange))
            cmds.setAttr('{0}.minX'.format(setRange), .0, lock=True)
            cmds.setAttr('{0}.maxX'.format(setRange), 1.0, lock=True)
            cmds.setAttr('{0}.oldMinX'.format(setRange), .0, lock=True)
            cmds.setAttr('{0}.oldMaxX'.format(setRange), maxValue, lock=True)
            blendStretchPlug = setRange + '.outValueX'

        cmds.connectAttr(blendStretchPlug, '{0}.attributesBlender'.format(blendStretch))
        cmds.connectAttr('{0}.output'.format(blendStretch), '{0}.{1}'.format(endBone, directionAttr))

        if squash:
            if not cmds.attributeQuery(squashAttr, n=startBone, exists=True):
                cmds.addAttr(startBone, k=True, ln=squashAttr, at='double', min=.0, max=maxValue, dv=.0)

            blendSquashPlug = startBone + '.' + squashAttr
            if maxValue != 1.0:
                # here the setRange node already exists
                #
                cmds.connectAttr(blendSquashPlug, '{0}.valueY'.format(setRange))
                cmds.setAttr('{0}.minY'.format(setRange), .0, lock=True)
                cmds.setAttr('{0}.maxY'.format(setRange), 1.0, lock=True)
                cmds.setAttr('{0}.oldMinY'.format(setRange), .0, lock=True)
                cmds.setAttr('{0}.oldMaxY'.format(setRange), maxValue, lock=True)
                blendSquashPlug = setRange + '.outValueY'

            if not cmds.attributeQuery(squashPowerAttr, n=startBone, exists=True):
                cmds.addAttr(startBone, k=True, ln=squashPowerAttr, at='double', min=.01, dv=squashPower)

            squashPowerPlug = startBone + '.' + squashPowerAttr

            # approximation volume preservation: 1/sqrt(ratio)
            #
            ratio = cmds.createNode('multiplyDivide', name='ratio')
            results.append(ratio)
            cmds.setAttr('{0}.operation'.format(ratio), 2, lock=True)  # divide operation
            cmds.connectAttr('{0}.distance'.format(distanceBetween), '{0}.input1X'.format(ratio))
            cmds.setAttr('{0}.input2X'.format(ratio), abs(length), lock=True)

            power = cmds.createNode('multiplyDivide', name='power')
            results.append(power)
            cmds.setAttr('{0}.operation'.format(power), 3, lock=True)  # power operation
            cmds.connectAttr('{0}.outputX'.format(ratio), '{0}.input1X'.format(power))
            cmds.connectAttr(squashPowerPlug, '{0}.input2X'.format(power))

            inverse = cmds.createNode('multiplyDivide', name='inverse')
            results.append(inverse)
            cmds.setAttr('{0}.operation'.format(inverse), 2, lock=True)  # divide operation
            cmds.setAttr('{0}.input1X'.format(inverse), 1.0, lock=True)
            cmds.connectAttr('{0}.outputX'.format(power), '{0}.input2X'.format(inverse))

            blendSquash = cmds.createNode('blendTwoAttr', name=(startBone + 'BlendSquash'))
            results.append(blendSquash)
            cmds.setAttr('{0}.input[0]'.format(blendSquash), 1.0, lock=True)
            cmds.connectAttr('{0}.outputX'.format(inverse), '{0}.input[1]'.format(blendSquash))
            cmds.connectAttr(blendSquashPlug, '{0}.attributesBlender'.format(blendSquash))

            cmds.connectAttr('{0}.output'.format(blendSquash), '{0}.scale{1}'.format(startBone, scaleAttrs[0]))
            cmds.connectAttr('{0}.output'.format(blendSquash), '{0}.scale{1}'.format(startBone, scaleAttrs[1]))

        return results

    def installGlobalStretchyness(ikChain, curve, boneDirection='X', localSystem=False,
                                  stretchAttr='stretch',
                                  squash=True, squashAttr='squash', squashPower=.5, squashPowerAttr='squashPower',
                                  maxValue=1.0, verbose=False):
        """
        install the strechy system on a bone described by startJoint and endJoint
        :param startJoint: The start of the bone
        :param endjoint: The end of the bone
        :param curve: the curve wher the point on curve info are connected
        :param boolean localSystem: if the strechy system is a local system whithout any dependance of the scale of a parent
        :param unicode stretchAttr: The name of the attribute driving the stretch
        :param squash: If the bone can be scaled
        :param unicode squashAttr: The name of the attribute driving the squash
        :param float squashPower: The strength of the squash, the equation to aproximate a squash is 1/sqrt(ratio)
        :param unicode squashPowerAttr: The name of the attribute driving the squash power
        :param float maxValue: The value max at which the stretch and squash are at 100%
        :param verbose: Debug infos if True
        """
        results = []
        scaleAttributes = {'X': ('Y', 'Z'), 'Y': ('Z', 'X'), 'Z': ('X', 'Y')}

        if not isinstance(ikChain, (tuple, list)):
            raise ValueError('[installGlobalStretchyness] Invalid ik chain supplied')
        if len(ikChain) < 2:
            raise ValueError('[installGlobalStretchyness] Invalid ik chain supplied')

        if cmds.objExists(curve):
            nurbsCurve = dagLib.getFirstShape(curve)
            if not dagLib.isANurbsCurve(nurbsCurve):
                raise ValueError('[installGlobalStretchyness] The supplied object {0} is not a nurbsCurve'.format(curve))
        else:
            raise ValueError('[installGlobalStretchyness] The supplied object {0} does not exist'.format(curve))

        if not localSystem:
            outCurvePlug = cmds.listHistory(nurbsCurve, query=True, futureWorldAttr=True)[0]
        else:
            outCurvePlug = cmds.listHistory(nurbsCurve, query=True, futureLocalAttr=True)[0]

        curveInfo = cmds.createNode('curveInfo')
        results.append(curveInfo)
        inCurveInfoPlug = curveInfo + '.inputCurve '
        cmds.connectAttr(outCurvePlug, inCurveInfoPlug)
        outCurveInfoPlug = curveInfo + '.arcLength '

        ratio = cmds.createNode('multiplyDivide', name='ratio')
        results.append(ratio)
        cmds.setAttr('{0}.operation'.format(ratio), 2, lock=True)  # divide operation
        cmds.connectAttr('{0}.arcLength '.format(curveInfo), '{0}.input1X'.format(ratio))
        cmds.setAttr('{0}.input2X'.format(ratio), cmds.getAttr(outCurveInfoPlug), lock=True)

        blendStretch = cmds.createNode('blendTwoAttr', name='blendStretchGlobal')
        results.append(blendStretch)
        cmds.setAttr('{0}.input[0]'.format(blendStretch), 1.0, lock=True)
        cmds.connectAttr('{0}.outputX'.format(ratio), '{0}.input[1]'.format(blendStretch))

        if not cmds.attributeQuery(stretchAttr, n=ikChain[0], exists=True):
            cmds.addAttr(ikChain[0], k=True, ln=stretchAttr, at='double', min=.0, max=maxValue, dv=.0)

        blendStretchPlug = ikChain[0] + '.' + stretchAttr
        if maxValue != 1.0:
            setRange = cmds.createNode('setRange')
            results.append(setRange)
            cmds.connectAttr(blendStretchPlug, '{0}.valueX'.format(setRange))
            cmds.setAttr('{0}.minX'.format(setRange), .0, lock=True)
            cmds.setAttr('{0}.maxX'.format(setRange), 1.0, lock=True)
            cmds.setAttr('{0}.oldMinX'.format(setRange), .0, lock=True)
            cmds.setAttr('{0}.oldMaxX'.format(setRange), maxValue, lock=True)
            blendStretchPlug = setRange + '.outValueX'

        cmds.connectAttr(blendStretchPlug, '{0}.attributesBlender'.format(blendStretch))

        if squash:
            if not cmds.attributeQuery(squashAttr, n=ikChain[0], exists=True):
                cmds.addAttr(ikChain[0], k=True, ln=squashAttr, at='double', min=.0, max=maxValue, dv=.0)

            blendSquashPlug = ikChain[0] + '.' + squashAttr
            if maxValue != 1.0:
                # here the setRange node already exists
                #
                cmds.connectAttr(blendSquashPlug, '{0}.valueY'.format(setRange))
                cmds.setAttr('{0}.minY'.format(setRange), .0, lock=True)
                cmds.setAttr('{0}.maxY'.format(setRange), 1.0, lock=True)
                cmds.setAttr('{0}.oldMinY'.format(setRange), .0, lock=True)
                cmds.setAttr('{0}.oldMaxY'.format(setRange), maxValue, lock=True)
                blendSquashPlug = setRange + '.outValueY'

            if not cmds.attributeQuery(squashPowerAttr, n=ikChain[0], exists=True):
                cmds.addAttr(ikChain[0], k=True, ln=squashPowerAttr, at='double', min=.01, dv=squashPower)

            squashPowerPlug = ikChain[0] + '.' + squashPowerAttr

            # Approximation volume preservation: 1/sqrt(ratio)
            #
            power = cmds.createNode('multiplyDivide', name='power')
            results.append(power)
            cmds.setAttr('{0}.operation'.format(power), 3, lock=True)  # power operation
            cmds.connectAttr('{0}.outputX'.format(ratio), '{0}.input1X'.format(power))
            cmds.connectAttr(squashPowerPlug, '{0}.input2X'.format(power))

            inverse = cmds.createNode('multiplyDivide', name='inverse')
            results.append(inverse)
            cmds.setAttr('{0}.operation'.format(inverse), 2, lock=True)  # divide operation
            cmds.setAttr('{0}.input1X'.format(inverse), 1.0, lock=True)
            cmds.connectAttr('{0}.outputX'.format(power), '{0}.input2X'.format(inverse))

            blendSquash = cmds.createNode('blendTwoAttr', name='blendSquashGlobal')
            results.append(blendSquash)
            cmds.setAttr('{0}.input[0]'.format(blendSquash), 1.0, lock=True)
            cmds.connectAttr('{0}.outputX'.format(inverse), '{0}.input[1]'.format(blendSquash))
            cmds.connectAttr(blendSquashPlug, '{0}.attributesBlender'.format(blendSquash))

        for i in xrange(0, (len(ikChain) - 1)):
            startBone = ikChain[i]
            endBone = ikChain[i + 1]

            if not cmds.objExists(startBone) or not cmds.objectType(startBone, isAType='joint'):
                raise ValueError('[installGlobalStretchyness] Start node {0} does not exist or is not a joint'.format(startBone))

            if not cmds.objExists(endBone) or not cmds.objectType(endBone, isAType='joint'):
                raise ValueError('[installGlobalStretchyness] End node {0} does not exist or is not a joint'.format(endBone))

            boneDirection = boneDirection.upper()
            directionAttr = 'translate{0}'.format(boneDirection)
            if not cmds.attributeQuery(directionAttr, n=endBone, exists=True):
                raise ValueError('[installGlobalStretchyness] Supplied bone direction "{0}" is invalid, must be X, Y, or Z'.format(boneDirection))

            scaleAttrs = scaleAttributes[boneDirection]

            length = cmds.getAttr('{0}.{1}'.format(endBone, directionAttr))
            multLength = cmds.createNode('multDoubleLinear')
            results.append(multLength)
            cmds.setAttr('{0}.input1'.format(multLength), length, lock=True)
            cmds.connectAttr('{0}.output'.format(blendStretch), '{0}.input2'.format(multLength))
            cmds.connectAttr('{0}.output'.format(multLength), '{0}.{1}'.format(endBone, directionAttr))
            if squash:
                for scaleAttr in scaleAttrs:
                    scale = cmds.getAttr('{0}.scale{1}'.format(endBone, scaleAttr))
                    multScale = cmds.createNode('multDoubleLinear')
                    results.append(multScale)
                    cmds.setAttr('{0}.input1'.format(multScale), scale, lock=True)
                    cmds.connectAttr('{0}.output'.format(blendSquash), '{0}.input2'.format(multScale))
                    cmds.connectAttr('{0}.output'.format(multScale), '{0}.scale{1}'.format(startBone, scaleAttr))

        return results

    ####################################################################################################################################################
    #

    results = []
    scaleAttributes = {'X': ('Y', 'Z'), 'Y': ('Z', 'X'), 'Z': ('X', 'Y')}
    if isinstance(ikChain, (tuple, list)) and len(ikChain) >= 2:
        if stretchMethod == 'Local':
            for i in xrange(0, (len(ikChain) - 1)):
                result = installLocalStretchyness(ikChain[i], ikChain[i + 1], curve, boneDirection, localSystem, stretchAttr, squash, squashAttr, squashPower, squashPowerAttr, maxValue, verbose)
                results += result
        elif stretchMethod == 'Global':
            results = installGlobalStretchyness(ikChain, curve, boneDirection, localSystem, stretchAttr, squash, squashAttr, squashPower, squashPowerAttr, maxValue, verbose)
        elif stretchMethod == 'Blendable':
            boneDirection = boneDirection.upper()
            directionAttr = 'translate{0}'.format(boneDirection)
            if not cmds.attributeQuery(directionAttr, typ='joint', exists=True):
                raise ValueError('[installStretchyness] Supplied bone direction "{0}" is invalid, must be X, Y, or Z'.format(boneDirection))

            scaleAttrs = scaleAttributes[boneDirection]

            # Apply the local stretch
            #
            for i in xrange(0, (len(ikChain) - 1)):
                installLocalStretchyness(ikChain[i], ikChain[i + 1], curve, boneDirection, localSystem, stretchAttr, squash, squashAttr, squashPower, squashPowerAttr, maxValue, verbose)
            # Save the connections from the local stretch
            #
            inTranslatePlugLocals = []
            inScalePlugLocals = []
            for i in xrange(0, (len(ikChain) - 1)):
                translatePlug = ikChain[i + 1] + '.' + directionAttr
                inTranslatePlugLocal = attributeLib.savePlugConnections(translatePlug, side=0, force=True, verbose=False)[0]
                inTranslatePlugLocals.append(inTranslatePlugLocal)
                inScaleLocal = []
                for scaleAttr in scaleAttrs:
                    scalePlug = ikChain[i] + '.scale' + scaleAttr
                    cx = attributeLib.savePlugConnections(scalePlug, side=0, force=True, verbose=False)[0]
                    inScaleLocal.append(cx)

                inScalePlugLocals.append(inScaleLocal)

            # Apply the global stretch
            #
            installGlobalStretchyness(ikChain, curve, boneDirection, localSystem, stretchAttr, squash, squashAttr, squashPower, squashPowerAttr, maxValue, verbose)
            # Save the connections from the global stretch
            #
            inTranslatePlugGlobals = []
            inScalePlugGlobals = []
            for i in xrange(0, (len(ikChain) - 1)):
                translatePlug = ikChain[i + 1] + '.' + directionAttr
                inTranslatePlugGlobal = attributeLib.savePlugConnections(translatePlug, side=0, force=True, verbose=False)[0]
                inTranslatePlugGlobals.append(inTranslatePlugGlobal)
                inScaleGlobal = []
                for scaleAttr in scaleAttrs:
                    scalePlug = ikChain[i] + '.scale' + scaleAttr
                    cx = attributeLib.savePlugConnections(scalePlug, side=0, force=True, verbose=False)[0]
                    inScaleGlobal.append(cx)

                inScalePlugGlobals.append(inScaleGlobal)

            # Now install the blenders
            #
            if not cmds.attributeQuery('globalStretch', n=ikChain[0], exists=True):
                cmds.addAttr(ikChain[0], k=True, ln='globalStretch', at='double', min=.0, max=1.0, dv=.0)

            globalStretchPlug = ikChain[0] + '.globalStretch'

            for i in xrange(0, (len(ikChain) - 1)):
                translatePlug = ikChain[i + 1] + '.' + directionAttr
                blenderTranslate = cmds.createNode('blendTwoAttr', name=('blendTranslate' + directionAttr + 'LocalGlobal'))
                cmds.connectAttr(globalStretchPlug, '{0}.attributesBlender'.format(blenderTranslate))
                cmds.connectAttr(inTranslatePlugLocals[i][0], '{0}.input[0]'.format(blenderTranslate))
                cmds.connectAttr(inTranslatePlugGlobals[i][0], '{0}.input[1]'.format(blenderTranslate))
                cmds.connectAttr('{0}.output'.format(blenderTranslate), translatePlug)
                for j, scaleAttr in enumerate(scaleAttrs):
                    scalePlug = ikChain[i] + '.scale' + scaleAttr
                    blenderScale = cmds.createNode('blendTwoAttr', name=('blendScale' + scaleAttr + 'LocalGlobal'))
                    cmds.connectAttr(globalStretchPlug, '{0}.attributesBlender'.format(blenderScale))
                    cmds.connectAttr(inScalePlugLocals[i][j][0], '{0}.input[0]'.format(blenderScale))
                    cmds.connectAttr(inScalePlugGlobals[i][j][0], '{0}.input[1]'.format(blenderScale))
                    cmds.connectAttr('{0}.output'.format(blenderScale), scalePlug)

        else:
            raise ValueError('[installStretchyness] Invalid stretch method "stretchMethod"')
    else:
        raise ValueError('[installStretchyness] Invalid ik chain supplied')

    return results


def createIkSplineSystem(rootJointIk, jointSk=None, stretch=False, stretchMethod='Local', boneDirection='X', localSystem=True,
                         stretchAttr='stretch', squash=True, squashAttr='squash', squashPower=.5, squashPowerAttr='squashPower',
                         maxValue=1.0,
                         verbose=False):
    """
    Install an ikSpline system, with a potential input deformation chain start at rootJointSk, the system can be local
    :param Maya joint rootJointIk: The first joint of the ik system, the chain must be a contigous joint chain, the ik system will go from root to the tip of the chain,
                                   no other type than joint will be travered
    :param Maya joint jointSk: This joint can be a classical Maya joint, or a sk joint generated by the Template rig tool, or a list of joints
    :param str boneDirection: The direction of the bones in the chain (x, y, or z)
    :param str stretchMethod: The method of calcul for the stretch, Local by using pointOnCurveInfo nodes, Global by using a curveInfo node
    :param boolean localSystem: In order to make all the different computation in the local space of the rootJointIk
    :param boolean stretch: To allow stretchyness on the chain
    :param unicode stretchAttr: The name of the attribute driving the stretch
    :param boolean squash: If strechyness is True, the possibility to have some squash effects on the chain
    :param unicode squashAttr: The name of the attribute driving the squash
    :param float squashPower: The strength of the squash
    :param unicode squashPowerAttr: The name of the attribute driving the squash power
    :param float maxValue: The value max at which the stretch and squash are at 100%
    :param boolean verbose: Debug variable, print infos
    """
    def createIkSpline(startJointIk, endJointIk, parentCurve=False):
        """
        Create the ikSpline handle
        :param Maya joint startJointIk: The start joint
        :param Maya joint endJointIk: The end effector (last joint solved)
        :return: The created nodes
        :rtyp: tuple
        """
        if not cmds.objExists(startJointIk) or not cmds.objectType(startJointIk, isAType='joint'):
            raise ValueError('[createIkSpline] Supplied start node {0} does not exist or is not a joint'.format(startJointIk))
        if not cmds.objExists(endJointIk) or not cmds.objectType(endJointIk, isAType='joint'):
            raise ValueError('[createIkSpline] Supplied end node {0} does not exist or is not a joint'.format(endJointIk))

        result = cmds.ikHandle(startJoint=startJointIk, endEffector=endJointIk, solver='ikSplineSolver', createCurve=True, simplifyCurve=False, rootOnCurve=True, parentCurve=parentCurve)

        np = nameLib.NameParser(startJointIk)
        baseName = np.getBaseName()
        index = np.getNameIndex()
        baseName += index
        suffix = np.getNameSuffix()
        if suffix:
            baseName += '_' + suffix
        ikHandle = cmds.rename(result[0], ('ikh_' + baseName))
        parent = dagLib.getFirstParentOfType(startJointIk, typ='all', traverse=False)
        if parent:
            ikHandle = cmds.parent(ikHandle, parent)[0]
        effector = cmds.rename(result[1], ('eff_' + baseName))
        curve = cmds.rename(result[2], ('crv_' + baseName))

        return (ikHandle, effector, curve)

    ######################################################################################################################################################
    #

    results = []
    if rootJointIk and cmds.objExists(rootJointIk) and cmds.objectType(rootJointIk, isAType='joint'):
        ikChain = dagLib.getHierarchyBranch(rootJointIk, typ='joint', traverse=False)[::-1]
        res = createIkSpline(ikChain[0], ikChain[-1], parentCurve=localSystem)
        results.extend(res)
        curve = res[-1]
        if stretch:
            res = installStretchyness(ikChain, curve, stretchMethod, boneDirection, localSystem, stretchAttr, squash, squashAttr, squashPower, squashPowerAttr, maxValue, verbose)
            results.extend(res)

        if jointSk:
            skHierarchy = []
            if isinstance(jointSk, basestring):  # A root has been passed!
                ctrl = control.Control.getControlFromNode(jointSk)
                if cmds.objExists(ctrl):
                    c = control.Control(ctrl)
                    cBranch = c.listRelativesControl(ad=True)
                    cBranch.insert(0, c)
                    for c in cBranch:
                        sk = c.getNode('sk')
                        if cmds.objExists(sk):
                            skHierarchy.append(sk)
                else:
                    skHierarchy = (cmds.listRelatives(jointSk, ad=True, type='joint') or [])[::-1]
                    skHierarchy.insert(0, jointSk)
            elif isinstance(jointSk, (list, tuple)):  # A root has been passed!
                skHierarchy = jointSk

            if len(skHierarchy):
                skinCluster = cmds.skinCluster(curve, skHierarchy, maximumInfluences=2, toSelectedBones=True, bindMethod=0, skinMethod=0)[0]
                results.append(skinCluster)
                weightCurveCvs(curve, method='Quadratic', threshold=0.01)
                if localSystem:  # Creation of the live bindPreMatrix
                    bpmGroup = skeletonLib.createBindPreMatrix(skinCluster)
                    results.append(bpmGroup)
                    # The geomMatrix must always be re-evaluated when the bindPreMatrix are tweaked if the transforms of the geometry were not identity at the binding time
                    #
                    deformed = cmds.skinCluster(skinCluster, query=True, geometry=True)[0]
                    cmds.connectAttr('{0}.worldMatrix'.format(deformed), '{0}.geomMatrix'.format(skinCluster))
    else:
        raise ValueError('[createIkSplineSystem] Input joints doesn\'t exist or are not of type "joint"')

    return results


def follicleFromCurve(curve):
    """
    Get the downStream follicle connected to the curve
    :param curve: The nurbs curve
    :return: The follicle or None
    """
    if cmds.objExists(curve):
        nurbsCurve = dagLib.getFirstShape(curve)
        if not dagLib.isANurbsCurve(nurbsCurve):
            raise ValueError('[follicleFromCurve] The supplied object {0} is not a nurbsCurve'.format(curve))
    else:
        raise ValueError('[follicleFromCurve] The supplied object {0} does not exist'.format(curve))

    follicle = dgLib.getFirstTypedConnected('follicle', nurbsCurve, returnPlug=False, source=False, destination=True, depth=-1, verbose=False)
    if follicle:
        return follicle
    else:
        return None


def curveFromFollicle(follicle):
    """
    Get the upStream curve connected to the follicle
    :param follicle: The follicle
    :return: The nurbsCurve shape or None
    """
    if cmds.objExists(follicle):
        follicleShape = dagLib.getFirstShape(follicle)
        if not cmds.objectType(follicleShape, isType='follicle'):
            raise ValueError('[curveFromFollicle] The supplied object {0} is not a follicle'.format(follicle))
    else:
        raise ValueError('[curveFromFollicle] The supplied object {0} does not exist'.format(follicle))

    curve = dgLib.getFirstTypedConnected('nurbsCurve', follicleShape, returnPlug=False, source=True, destination=False, depth=1, verbose=False)
    if curve:
        return curve
    else:
        return None


def outputCurveFromFollicle(follicle):
    """
    Get the downStream output curve connected to the follicle
    :param follicle: The follicle
    :return: The nurbsCurve shape or None
    """
    if cmds.objExists(follicle):
        follicleShape = dagLib.getFirstShape(follicle)
        if not cmds.objectType(follicleShape, isType='follicle'):
            raise ValueError('[outputCurveFromFollicle] The supplied object {0} is not a follicle'.format(follicle))
    else:
        raise ValueError('[outputCurveFromFollicle] The supplied object {0} does not exist'.format(follicle))

    outputCurve = dgLib.getFirstTypedConnected('nurbsCurve', follicleShape, returnPlug=False, source=False, destination=True, depth=1, verbose=False)
    if outputCurve:
        return outputCurve
    else:
        return None


def follicleFromOutputCurve(outputCurve):
    """
    Get the upStream follicle connected to the output curve
    :param outputCurve: The nurbs curve
    :return: The follicle or None
    """
    if cmds.objExists(outputCurve):
        nurbsCurve = dagLib.getFirstShape(outputCurve)
        if not dagLib.isANurbsCurve(nurbsCurve):
            raise ValueError('[follicleFromOutputCurve] The supplied object {0} is not a nurbsCurve'.format(outputCurve))
    else:
        raise ValueError('[follicleFromOutputCurve] The supplied object {0} does not exist'.format(outputCurve))

    follicle = dgLib.getFirstTypedConnected('follicle', nurbsCurve, returnPlug=False, source=True, destination=False, depth=1, verbose=False)
    if follicle:
        return follicle
    else:
        return None


def hairSystemFromCurve(curve):
    """
    Get the downStream hairSystem connected to the curve
    :param curve: The nurbs curve
    :return: The hairSystem or None
    """
    if cmds.objExists(curve):
        nurbsCurve = dagLib.getFirstShape(curve)
        if not dagLib.isANurbsCurve(nurbsCurve):
            raise ValueError('[hairSystemFromCurve] The supplied object {0} is not a nurbsCurve'.format(curve))
    else:
        raise ValueError('[hairSystemFromCurve] The supplied object {0} does not exist'.format(curve))

    hairSystem = dgLib.getFirstTypedConnected('hairSystem', nurbsCurve, returnPlug=False, source=False, destination=True, depth=-1, verbose=False)
    if hairSystem:
        return hairSystem
    else:
        return None


def nucleusFromHairSystem(hairSystem):
    """
    Get the downStream nucleus solver connected to the hairSystem
    :param hairSystem: The hairSystem
    :return: The nucleus solver or None
    """
    if cmds.objExists(hairSystem):
        hairSystemShape = dagLib.getFirstShape(hairSystem)
        if not cmds.objectType(hairSystemShape, isType='hairSystem'):
            raise ValueError('[nucleusFromHairSystem] The supplied object {0} is not an hairSystem'.format(hairSystem))
    else:
        raise ValueError('[nucleusFromHairSystem] The supplied object {0} does not exist'.format(hairSystem))

    nucleus = dgLib.getFirstTypedConnected('nucleus', hairSystem, returnPlug=False, source=False, destination=True, depth=-1, verbose=False)
    if nucleus:
        return nucleus
    else:
        return None


def outputCurvesGroupFromCurve(curve):
    """
    Get the outputCurves Group from the dynamic curve
    :param hairSystem: the nurbsCurve
    :return: The group
    """
    outputCurveShape = outputCurveFromFollicle(follicleFromCurve(curve))
    outputCurve = dagLib.getFirstTransform(outputCurveShape)
    outputCurvesGroup = dagLib.getFirstParentOfType(outputCurve, typ='transform', traverse=True)
    return outputCurvesGroup


def isCurveDynamic(curve):
    """
    Test if a curve is a dynamic curve (connected to a follicle)
    :param curve: The nurbsCurve
    :return: boolean
    """
    if cmds.objExists(curve):
        nurbsCurve = dagLib.getFirstShape(curve)
        if not dagLib.isANurbsCurve(nurbsCurve):
            raise ValueError('[makeDynamic] The supplied object {0} is not a nurbsCurve'.format(curve))
    else:
        raise ValueError('[makeDynamic] The supplied object {0} does not exist'.format(curve))

    follicle = follicleFromCurve(nurbsCurve)
    if follicle:
        return True
    else:
        return False


def makeCurvesDynamic(curve, hairSystem=None):
    """
    Transform a nurbsCurve into a dynamic curve
    :param curve: The nurbsCurve
    :param hairSystem: An already created hairSystem
    """
    if cmds.objExists(curve):
        nurbsCurve = dagLib.getFirstShape(curve)
        if not dagLib.isANurbsCurve(nurbsCurve):
            raise ValueError('[makeDynamic] The supplied object {0} is not a nurbsCurve'.format(curve))
    else:
        raise ValueError('[makeDynamic] The supplied object {0} does not exist'.format(curve))

    cmds.select(nurbsCurve)  # ugly, I know, but the mel procedure from Autodesk needs input selections

    if hairSystem and cmds.objExists(hairSystem):
        hairSystemShape = dagLib.getFirstShape(hairSystem)
        if cmds.objectType(hairSystemShape, isType='hairSystem'):
            cmds.select(hairSystemShape, add=True)

    melCommand = 'makeCurvesDynamic 2 { "0", "0", "1", "1", "0"};'
    mel.eval(melCommand)
    follicle = follicleFromCurve(curve)
    hairSystem = hairSystemFromCurve(curve)
    nucleus = nucleusFromHairSystem(hairSystem)
    outputCurve = outputCurveFromFollicle(follicle)

    return [follicle, hairSystem, nucleus, outputCurve]


def installDynamic(attributesNode, curve, triggerNode, worldTrigger=True, hairSystem=None):
    """
    Install an hairSystem on a curve, and tweak the system to give the user the possiblity to have an interactive dynamic
    If the curve is part of an ikSpline system, the strechyness of the dynamic system is connected to the stretchy rig of the ik system
    The attributes connected must have the same min and max values (0 -> 1 to 0 -> 1 or or 0 -> 10 to 0 -> 10 for example)
    :param attributesNode:
    :param curve:
    :param triggerNode:
    :TODO: Have the possibility to connect the attrs with different min and/or max
    """

    attrsList = [{'longName': 'dynamic', 'attributeType': 'bool', 'keyable': True, 'defaultValue': False},
                 {'longName': 'startFrame', 'attributeType': 'double', 'keyable': True, 'defaultValue': 1.0},
                 {'longName': 'interactive', 'attributeType': 'bool', 'keyable': True, 'defaultValue': False},
                 {'longName': 'pointLock', 'attributeType': 'enum', 'keyable': True, 'enumName': 'No Attach:Base:Tip:BothEnds:', 'defaultValue': 1},
                 {'longName': 'collisionRadius', 'attributeType': 'double', 'keyable': False, 'defaultValue': 1.0},
                 {'longName': 'stretch', 'attributeType': 'float', 'keyable': True, 'minValue': .0, 'defaultValue': .0, 'maxValue': 1.0},
                 {'longName': 'squash', 'attributeType': 'float', 'keyable': True, 'minValue': .0, 'defaultValue': .0, 'maxValue': 1.0},
                 {'longName': 'squashPower', 'attributeType': 'float', 'keyable': True, 'minValue': .0, 'defaultValue': .5},
                 {'longName': 'stiffness', 'attributeType': 'float', 'keyable': True, 'minValue': .0, 'defaultValue': .85, 'maxValue': 1.0},
                 {'longName': 'damp', 'attributeType': 'float', 'keyable': True, 'minValue': .0, 'defaultValue': 20.0, 'maxValue': 100.0},
                 {'longName': 'gravity', 'attributeType': 'float', 'keyable': True, 'minValue': .0, 'defaultValue': 9.87},
                 {'longName': 'startCurveAttract', 'attributeType': 'float', 'keyable': True, 'minValue': .0, 'defaultValue': .25, 'maxValue': 1.0},
                 {'longName': 'attractionDamp', 'attributeType': 'float', 'keyable': True, 'minValue': .0, 'defaultValue': 1.0, 'maxValue': 1.0},
                 {'longName': 'iterations', 'attributeType': 'long', 'keyable': True, 'minValue': 1, 'defaultValue': 4, 'maxValue': 100}
                 ]

    if isCurveDynamic(curve):
        raise RuntimeWarning('[installDynamic] The curve {0} is already a dynamic curve'.format(curve))
        return False

    if not cmds.objExists(attributesNode):
        raise ValueError('[makeDynamic] Supplied node {0} does not exist'.format(attributesNode))

    if cmds.objExists(curve):
        nurbsCurve = dagLib.getFirstShape(curve)
        if not dagLib.isANurbsCurve(nurbsCurve):
            raise ValueError('[makeDynamic] The supplied object {0} is not a nurbsCurve'.format(curve))
    else:
        raise ValueError('[makeDynamic] The supplied object {0} does not exist'.format(curve))

    if cmds.objExists(triggerNode):
        if not dagLib.isDagNode(triggerNode):
            raise ValueError('[makeDynamic] The supplied object {0} is not a dagNode'.format(triggerNode))
    else:
        raise ValueError('[makeDynamic] The supplied object {0} does not exist'.format(triggerNode))

    # Create the custom attributes to drive the simulation
    #
    attributeLib.createDynAttrs(attributesNode, attrsList)
    # Make the supplied curve dynamic (wrap a mel procedure supplied by Autodesk)
    #
    results = makeCurvesDynamic(curve, hairSystem)
    follicle = results[0]
    hairSystem = results[1]
    # Set the parameters for the follicle
    #
    cmds.setAttr('{0}.overrideDynamics'.format(follicle), True)
    cmds.connectAttr('{0}.pointLock'.format(attributesNode), '{0}.pointLock'.format(follicle), force=True)
    cmds.connectAttr('{0}.damp'.format(attributesNode), '{0}.damp'.format(follicle), force=True)
    cmds.connectAttr('{0}.stiffness'.format(attributesNode), '{0}.stiffness'.format(follicle), force=True)
    cmds.connectAttr('{0}.collisionRadius'.format(attributesNode), '{0}.clumpWidth'.format(follicle), force=True)
    cmds.connectAttr('{0}.startCurveAttract'.format(attributesNode), '{0}.startCurveAttract'.format(follicle), force=True)
    cmds.connectAttr('{0}.attractionDamp'.format(attributesNode), '{0}.attractionDamp'.format(follicle), force=True)
    # disconnect input of currentTime
    #
    inCurrentTime = cmds.connectionInfo('{0}.currentTime'.format(hairSystem), sfd=True)
    if inCurrentTime:
        inCurrentTimeNode = attributeLib.nodeFromPlug(inCurrentTime)
        if cmds.nodeType(inCurrentTimeNode) == 'time':
            cmds.disconnectAttr(inCurrentTime, '{0}.currentTime'.format(hairSystem))
        else:
            return results
    # disconnect input of startframe
    #
    inStartFrame = cmds.connectionInfo('{0}.startFrame'.format(hairSystem), sfd=True)
    if inStartFrame:
        cmds.disconnectAttr(inStartFrame, '{0}.startFrame'.format(hairSystem))

    cmds.connectAttr('{0}.startFrame'.format(attributesNode), '{0}.startFrame'.format(hairSystem), force=True)

    # In this dynamic rig, we don't use the nucleus solver
    #
    cmds.setAttr('{0}.active'.format(hairSystem), False)
    # Allow self collide
    #
    cmds.setAttr('{0}.selfCollide'.format(hairSystem), True)
    # Improve the collision sampling
    #
    cmds.setAttr('{0}.collideOverSample'.format(hairSystem), 5)
    # Connection of the different attributes to the dynamic system
    #
    cmds.connectAttr('{0}.gravity'.format(attributesNode), '{0}.gravity'.format(hairSystem), force=True)
    cmds.connectAttr('{0}.iterations'.format(attributesNode), '{0}.iterations'.format(hairSystem), force=True)
    # Creation of a decomposeMatrix connected to the trigger to force the evaluation of the hairSystem
    #
    decomposeMatrix = cmds.createNode('decomposeMatrix')
    multMatrix = cmds.createNode('multMatrix')
    if worldTrigger:
        cmds.connectAttr('{0}.worldMatrix'.format(triggerNode), '{0}.matrixIn[0]'.format(multMatrix), force=True)
    else:
        cmds.connectAttr('{0}.matrix'.format(triggerNode), '{0}.matrixIn[0]'.format(multMatrix), force=True)
    cmds.connectAttr('{0}.matrixSum'.format(multMatrix), '{0}.inputMatrix'.format(decomposeMatrix), force=True)
    # Creation of the expression to fake the time and obtain an interactive dynamic
    #
    expression = 'int $dyn = {0}.dynamic;\n'.format(attributesNode)
    expression += 'int $interactive = {0}.interactive;\n'.format(attributesNode)
    expression += 'int $startFrame = {0}.startFrame;\n'.format(attributesNode)
    expression += 'float $outTime = time1.outTime;\n'
    expression += 'float $forceTime = .0;\n'
    expression += 'if($dyn == true)\n'
    expression += '{\n'
    expression += '\tif(!$interactive)\n'
    expression += '\t\t{0}.currentTime = $outTime;\n'.format(hairSystem)
    expression += '\telse\n'
    expression += '\t{\n'
    expression += '\t\tif($outTime > $startFrame)\n'
    expression += '\t\t{\n'
    expression += '\t\t\t$forceTime += {0}.outputTranslateX;\n'.format(decomposeMatrix)
    expression += '\t\t\t$forceTime += {0}.outputTranslateY;\n'.format(decomposeMatrix)
    expression += '\t\t\t$forceTime += {0}.outputTranslateZ;\n'.format(decomposeMatrix)
    expression += '\t\t\t$forceTime += {0}.outputRotateX;\n'.format(decomposeMatrix)
    expression += '\t\t\t$forceTime += {0}.outputRotateY;\n'.format(decomposeMatrix)
    expression += '\t\t\t$forceTime += {0}.outputRotateZ;\n'.format(decomposeMatrix)
    expression += '\t\t\t{0}.currentTime = {0}.currentTime + 1;\n'.format(hairSystem)
    expression += '\t\t}\n'
    expression += '\t\telse\n'
    expression += '\t\t\t{0}.currentTime = $outTime;\n'.format(hairSystem)
    expression += '\t}\n'
    expression += '}\n'
    expression += 'else\n'
    expression += '\t{0}.currentTime = $startFrame - 1.0;\n'.format(hairSystem)

    expr = cmds.expression(string=expression, alwaysEvaluate=True)
    results.append(expr)

    return results


def finalizeDynamicRig(curve):
    """
    Finalize the dynamic rig, connection of the different system (ikSpline, stretch, collision profile, cleanning)
    The installation of the stretchyness must hapen before the finalization
    :param attributesNode:
    :param curve:
    :param triggerNode:
    """
    def getAttributesNode(curve):
        """
        Get the node where the dyn attrs have been created
        :param curve: The input nurbsCurve of the hairSystem
        :return: the node where the attrs have been created
        """
        attributesNode = ''
        if isCurveDynamic(curve):
            hairSystem = hairSystemFromCurve(curve)
            inStartFrame = cmds.connectionInfo('{0}.startFrame'.format(hairSystem), sfd=True)
            if inStartFrame:
                attributesNode = attributeLib.nodeFromPlug(inStartFrame)

        return attributesNode

    if cmds.objExists(curve):
        attributesNode = getAttributesNode(curve)
        if cmds.objExists(attributesNode):  # A special node with attributes to drive the dyn is present
            follicle = follicleFromCurve(curve)
            outputCurve = outputCurveFromFollicle(follicle)
            # We retreive from the curve an eventual ik system
            #
            ikSplineHandle = riggingLib.getSplineIkHandleFromCurve(curve)
            ikChain = []
            if cmds.objExists(ikSplineHandle):
                cmds.hide(ikSplineHandle)
                attributeLib.lockAllAttributes(ikSplineHandle)

                outCurvePlug = cmds.listHistory(outputCurve, query=True, futureWorldAttr=True)[0]
                cmds.connectAttr(outCurvePlug, '{0}.inCurve'.format(ikSplineHandle), force=True)
                # We retreive the ikChain
                #
                ikChain = riggingLib.getIkHandleJointList(ikSplineHandle, includeStart=True, includeEnd=True, verbose=False)
                numIkJoints = len(ikChain)
                for i, ikJoint in enumerate(ikChain):
                    keyableUdAttrs = cmds.listAttr(ikJoint, ud=True, keyable=True) or []
                    for keyableUdAttr in keyableUdAttrs:
                        if cmds.attributeQuery(keyableUdAttr, node=attributesNode, exists=True):
                            sourcePlug = attributesNode + '.' + keyableUdAttr
                            destPlug = ikJoint + '.' + keyableUdAttr
                            if cmds.getAttr(destPlug, se=True):
                                cmds.connectAttr(sourcePlug, destPlug)

                    # Create the system to design the collision profile that will be connected to the clumpWidthScale
                    #
                    attrsList = [{'longName': 'collisionRadius', 'attributeType': 'float', 'keyable': True, 'minValue': .0, 'defaultValue': 1.0}]
                    attributeLib.createDynAttrs(ikJoint, attrsList)
                    paramU = curveLib.getParamUOnCurve(ikJoint, curve, normalized=True)
                    cmds.connectAttr('{0}.collisionRadius'.format(ikJoint), '{0}.clumpWidthScale[{1}].clumpWidthScale_FloatValue'.format(follicle, i))
                    cmds.setAttr('{0}.clumpWidthScale[{1}].clumpWidthScale_Position'.format(follicle, i), paramU)
                    cmds.setAttr('{0}.clumpWidthScale[{1}].clumpWidthScale_Interp'.format(follicle, i), 3)  # Spline interpolation
                    # Get the direction of the joint
                    #
                    if i < numIkJoints - 1:
                        aimVector = skeletonLib.getJointAim(ikJoint, ikChain[i + 1], 1, False)
                    else:
                        aimVector = skeletonLib.getJointAim(ikChain[i - 1], ikJoint, 1, False)

                    makeNurbCircle = cmds.createNode('makeNurbCircle')
                    circleShape = cmds.createNode('nurbsCurve', parent=ikJoint, name=(ikJoint + 'Shape'))
                    cmds.connectAttr('{0}.outputCurve'.format(makeNurbCircle), '{0}.create'.format(circleShape))
                    cmds.setAttr('{0}.normal'.format(makeNurbCircle), round(aimVector.x, 3), round(aimVector.y, 3), round(aimVector.z, 3), type='double3')
                    mult = cmds.createNode('multDoubleLinear')
                    cmds.connectAttr('{0}.collisionRadius'.format(attributesNode), '{0}.input1'.format(mult))
                    cmds.connectAttr('{0}.collisionRadius'.format(ikJoint), '{0}.input2'.format(mult))
                    cmds.connectAttr('{0}.output'.format(mult), '{0}.radius'.format(makeNurbCircle))

                # Now clean the hierarchies and the inheritsTransform attributes
                #
                if ikChain:
                    rootGroup = dagLib.getFirstParentOfType(ikChain[0], typ='dagNode', traverse=True)  # In the case of this dynamic rig, the firt transform above the ik root is the aster group of the rig
                    if cmds.objExists(rootGroup):
                        # Creation of the group to store the local dyn system
                        #
                        dynGroupName = nameLib.buildNewName(ikChain[0], 'Dynamic', newPrefix='grp')
                        dynGroup = cmds.createNode('transform', name=dynGroupName, parent=rootGroup)

                        attrsList = [{'longName': 'showDynamicSystem', 'attributeType': 'bool', 'defaultValue': False}]
                        attributeLib.createDynAttrs(rootGroup, attrsList)
                        cmds.connectAttr('{0}.showDynamicSystem'.format(rootGroup), '{0}.visibility'.format(dynGroup))
                        rev = cmds.createNode('reverse')
                        cmds.connectAttr('{0}.showDynamicSystem'.format(rootGroup), '{0}.inputX'.format(rev))
                        cmds.connectAttr('{0}.outputX'.format(rev), '{0}.intermediateObject'.format(dynGroup))
                        attributeLib.lockAllAttributes(dynGroup)
                        # clean the ikChain
                        #
                        ikChain[0] = cmds.parent(ikChain[0], dynGroup)[0]
                        # searching the different groups to clean
                        #
                        bpmGroup = skinClusterLib.getBindPreMatrixGroup(curve)

                        hairSystem = hairSystemFromCurve(curve)
                        nucleusSolver = nucleusFromHairSystem(hairSystem)
                        if cmds.objExists(nucleusSolver):
                            try:
                                cmds.delete(nucleusSolver)
                            except:
                                pass

                        follicleTransform = dagLib.getFirstTransform(follicle)
                        hairSystemTransform = dagLib.getFirstTransform(hairSystem)
                        outputCurvesGroup = outputCurvesGroupFromCurve(curve)

                        groups = [bpmGroup, ikSplineHandle, follicleTransform, hairSystemTransform, nucleusSolver, outputCurvesGroup]

                        for group in groups:
                            if cmds.objExists(group):
                                parent = dagLib.getFirstParentOfType(group, typ='transform', traverse=False)
                                if parent == dynGroup:
                                    continue
                                transformations = dagLib.getTransformations(group, space='world')
                                group = cmds.parent(group, dynGroup)[0]
                                cmds.setAttr('{0}.inheritsTransform'.format(group), False)
                                dagLib.setTransformations(group, transformations, space='world')
                                cmds.hide(group)
                                attributeLib.lockAllAttributes(group)


def patchScale(curve, verbose=False):
    """
    Patch the local calculus on the length on curve local system with inherits transform off on the curves roots
    Usefull only in the case of a local dynamic system witch stretch
    :param curve: The dynamic curve
    """
    if isCurveDynamic(curve):
        follicle = follicleFromCurve(curve)
        outputCurve = outputCurveFromFollicle(follicle)
        outCx = cmds.listConnections('{0}.local'.format(outputCurve), s=False, d=True, p=True) or []
        if outCx:
            outputCurvesGroup = outputCurvesGroupFromCurve(curve)
            tr = cmds.createNode('transform', p=outputCurvesGroup)
            sh = cmds.createNode('nurbsCurve', p=tr)
            cmds.connectAttr('{0}.local'.format(outputCurve), '{0}.create'.format(sh))
            # Search the scale to compensate
            #
            ikSplineHandle = riggingLib.getSplineIkHandleFromCurve(outputCurve, verbose=False)
            ikChain = riggingLib.getIkHandleJointList(ikSplineHandle, includeStart=True, includeEnd=False, verbose=False)
            dcpm = cmds.createNode('decomposeMatrix')
            cmds.connectAttr('{0}.parentInverseMatrix'.format(ikChain[0]), '{0}.inputMatrix'.format(dcpm))
            cmds.connectAttr('{0}.outputTranslate'.format(dcpm), '{0}.translate'.format(tr))
            cmds.connectAttr('{0}.outputRotate'.format(dcpm), '{0}.rotate'.format(tr))
            cmds.connectAttr('{0}.outputScale'.format(dcpm), '{0}.scale'.format(tr))
            cmds.connectAttr('{0}.outputShear'.format(dcpm), '{0}.shear'.format(tr))

            for plug in outCx:
                try:
                    cmds.connectAttr('{0}.worldSpace'.format(sh), plug, force=True)
                except:
                    continue

            if not verbose:
                attributeLib.lockAllAttributes(tr)
                cmds.setAttr('{0}.intermediateObject'.format(tr), True)


def installBranchDynamic(fkBranchRoot, attributesNode, triggerNode, stretch=False, stretchMethod='Global', boneDirection='X', localSystem=True,
                         stretchAttr='stretch', squash=True, squashAttr='squash', squashPower=.5, squashPowerAttr='squashPower',
                         maxValue=1.0, space='world',
                         verbose=False):
    """
    Install a dynamic system on a branch build with the nsTpl system
    :param unicode Maya joint fkBranchRoot: The root of the fk branch (can be a control, a root, a sk (everything linked to a control)
    :param unicode Maya node attributesNode: Where the attributes that drive the dyn are stored
    :param unicode Maya node triggerNode: Which dagNode is used to trigger the real time dyn
    :param boolean stretch: If there will be some stretch on the rig
    :param str stretchMethod: The method of calcul for the stretch, Local by using pointOnCurveInfo nodes, Global by using a curveInfo node, or Blendable (local/global)
    :param str boneDirection: The direction of the bones in the chain (X, Y, or Z)
    :param boolean localSystem: In order to make all the different computations in the local space of the branch
    :param str stretchAttr: The name of the attribute driving the stretch
    :param boolean squash: If strechyness is True, the possibility to have some squash effects on the chain
    :param str squashAttr: The name of the attribute driving the squash
    :param float squashPower: The strength of the squash
    :param str squashPowerAttr: The name of the attribute driving the squash power
    :param float maxValue: The value max at which the stretch and squash are at 100%
    :param boolean verbose: Debug variable, print infos
    """
    if cmds.objExists(fkBranchRoot):
        ctrl = control.Control.getControlFromNode(fkBranchRoot)
        if cmds.objExists(ctrl):
            c = control.Control(ctrl)
            cBranch = c.listRelativesControl(ad=True)
            cBranch.insert(0, c)
            if len(cBranch) < 2:
                raise RuntimeError('[installBranchDynamic] The branch must have at least 2 elements')
                return

            # Duplicate the control branch to have a simple joint chain
            #
            results = duplicateControlTree(cBranch[0].getControl(), nameVariant='dyn', skipControl=True, skipSk=True, skipPose=True, verbose=False)
            resultDict = results[cBranch[0].getControl()]
            rootJointIk = resultDict['root']
            control.Control.setNodeIdToMultis(cBranch[0].getControl(), rootJointIk, 'dyn')
            # Create the ikSpline system, the stretch will be appied after the dynamic
            #
            results = createIkSplineSystem(rootJointIk, jointSk=cBranch[0].getNode('sk'), stretch=False, localSystem=localSystem)  # If localSystem, the curve will be automatically parented to the parent of rootJointIk
            ikSplineHandle = results[0]
            curve = results[2]
            # Install the dynamic
            #
            results = installDynamic(attributesNode, curve, triggerNode, worldTrigger=True, hairSystem=None)  # A hairSystem is created each time the method is called, to avoid unwanted cycles
            outputCurve = results[3]
            ikChain = riggingLib.getIkHandleJointList(ikSplineHandle, includeStart=True, includeEnd=True, verbose=False)
            # Install the stretchyness rig
            #
            if stretch:
                installStretchyness(ikChain, outputCurve, stretchMethod, boneDirection, localSystem, stretchAttr, squash, squashAttr, squashPower, squashPowerAttr, maxValue)
                patchScale(curve)  # Tricks to avoid double transformation with the worldSpace output of the hairSystem

            # Now we can finalize the rig by connecting different element (dyn to stretch system, colliding profile), cleaning of the hierarchies
            #
            finalizeDynamicRig(curve)
            # Create the chain to post animate the dynamic
            #
            results = duplicateControlTree(cBranch[0].getControl(), nameVariant='postDyn', skipControl=False, skipSk=False, skipPose=False, verbose=False)
            resultDict = results[cBranch[0].getControl()]
            controlPostDyn = resultDict['control']
            # Install the blender, it will be installed in local mode
            #
            installChainBlender(cBranch[0].getControl(), rootJointIk, controlPostDyn, blenderAttr='dynWeight', space=space)
            attrsList = [{'longName': 'chains', 'attributeType': 'enum', 'keyable': True, 'enumName': 'Post Dynamic Chain:Pre Dynamic Chain:Both Chains:', 'defaultValue': 0}]
            attributeLib.createDynAttrs(attributesNode, attrsList)
            driverPlug = attributesNode + '.chains'
            rootA = cBranch[0].getNode('root')
            rootB = resultDict['root']
            drivenPlugRootA = rootA + '.visibility'
            if attributeLib.isPlugConnected(drivenPlugRootA, side=0):
                mult = dgLib.insertMultDoubleLinear(1.0, 1.0, drivenPlugRootA, side=0, name='multDoubleLinear#')
                drivenPlugRootA = mult + '.input2'

            drivenPlugRootB = rootB + '.visibility'
            if attributeLib.isPlugConnected(drivenPlugRootB, side=0):
                mult = dgLib.insertMultDoubleLinear(1.0, 1.0, drivenPlugRootB, side=0, name='multDoubleLinear#')
                drivenPlugRootB = mult + '.input2'

            animLib.setDrivenKey(driverPlug, 0, drivenPlugRootA, 0, blendWeighted=True, createDefaultKey=False, itt='linear', ott='linear', preInfinity='Constant', postInfinity='Constant', verbose=False)
            animLib.setDrivenKey(driverPlug, 0, drivenPlugRootB, 1, blendWeighted=True, createDefaultKey=False, itt='linear', ott='linear', preInfinity='Constant', postInfinity='Constant', verbose=False)
            animLib.setDrivenKey(driverPlug, 1, drivenPlugRootA, 1, blendWeighted=True, createDefaultKey=False, itt='linear', ott='linear', preInfinity='Constant', postInfinity='Constant', verbose=False)
            animLib.setDrivenKey(driverPlug, 1, drivenPlugRootB, 0, blendWeighted=True, createDefaultKey=False, itt='linear', ott='linear', preInfinity='Constant', postInfinity='Constant', verbose=False)
            animLib.setDrivenKey(driverPlug, 2, drivenPlugRootA, 1, blendWeighted=True, createDefaultKey=False, itt='linear', ott='linear', preInfinity='Constant', postInfinity='Constant', verbose=False)
            animLib.setDrivenKey(driverPlug, 2, drivenPlugRootB, 1, blendWeighted=True, createDefaultKey=False, itt='linear', ott='linear', preInfinity='Constant', postInfinity='Constant', verbose=False)

        else:
            raise ValueError('[installBranchDynamic] Unable to find the control for object {0}'.format(fkBranchRoot))
    else:
        raise ValueError('[installBranchDynamic] Object {0} does not exist'.format(fkBranchRoot))


def getColliders(curve, colliderType='Sphere'):
    """
    Get the hairConstraints of type collider
    :param curve: The dynamic curve
    :param colliderType: The type of collider, sphere or cube
    :return: the constraints
    """
    colliders = []
    validColliderTypes = {'Sphere': 6, 'Cube': 7}
    if colliderType not in validColliderTypes:
        return colliders

    colliderInt = validColliderTypes[colliderType]
    if cmds.objExists(curve):
        if isCurveDynamic(curve):
            hairSystemShape = hairSystemFromCurve(curve)
            inputHairPinIndexes = cmds.getAttr('{0}.inputHairPin'.format(hairSystemShape), multiIndices=True) or []
            for inputHairPinIndex in inputHairPinIndexes:
                inputHairPinPlug = '{0}.inputHairPin[{1}]'.format(hairSystemShape, inputHairPinIndex)
                hairConstraints = cmds.listConnections(inputHairPinPlug, s=True, d=False, sh=True, type='hairConstraint') or []
                for hairConstraint in hairConstraints:
                    constraintMethodPlug = '{0}.constraintMethod'.format(hairConstraint)
                    constraintMethod = cmds.getAttr(constraintMethodPlug)
                    if constraintMethod == colliderInt:
                        colliders.append(hairConstraint)

    return colliders


def addCollider(curve, colliderType='Sphere'):
    """
    Add a hairConstraint of type collider to the dynamic system
    :param curve: The dynamic curve
    :param colliderType: The type of collider, sphere or cube
    :return: the constraint
    """
    validColliderTypes = {'Sphere': 6, 'Cube': 7}
    collider = ''
    if cmds.objExists(curve):
        if isCurveDynamic(curve):
            hairSystemShape = hairSystemFromCurve(curve)
            inputHairPinIndex = attributeLib.getMultiFirstAvailableIndex(hairSystemShape, 'inputHairPin')
            colliderInt = validColliderTypes.get('colliderType', 6)
            colliderInt -= 1
            outputCurve = outputCurveFromFollicle(follicleFromCurve(curve))
            if cmds.objExists(outputCurve):
                cmds.select(outputCurve)
                mel.eval('createHairConstraint({0})'.format(colliderInt))
                inputHairPinPlug = '{0}.inputHairPin[{1}]'.format(hairSystemShape, inputHairPinIndex)
                hairConstraintShape = cmds.listConnections(inputHairPinPlug, s=True, d=False, sh=True, type='hairConstraint')[0]
                hairConstraintTransform = dagLib.getFirstTransform(hairConstraintShape)
                hairConstraintTransform = cmds.rename(hairConstraintTransform, 'collider#')
                collider = hairConstraintTransform

                multMatrix = dgLib.getPrunedFirstTypedConnected('multMatrix', ('{0}.currentTime'.format(hairSystemShape)), returnPlug=False, source=True, destination=False, pruneType='dagNode', depth=-1, verbose=False)
                if cmds.objExists(multMatrix):
                    multMatrixIndex = attributeLib.getMultiFirstAvailableIndex(multMatrix, 'matrixIn')
                    cmds.connectAttr('{0}.worldMatrix'.format(hairConstraintTransform), '{0}.matrixIn[{1}]'.format(multMatrix, multMatrixIndex), force=True)

    return collider


def addControlColliders(node, colliderType='Sphere', verbose=False):
    """
    Add a colliders to a dynamic control
    :param node: The control
    :param colliderType: sphere or box
    :param verbose: debug variable
    """
    collider = ''
    ctrl = control.Control.getControlFromNode(node)
    if cmds.objExists(ctrl):
        c = control.Control(ctrl)
        dyn = c.getNode('dyn')
        if cmds.objExists(dyn):
            ikSplineHandles = riggingLib.getIkHandleList(dyn, verbose=False)
            if ikSplineHandles:
                outputCurve = riggingLib.getCurveFromSplineIkHandle(ikSplineHandles[0])
                follicle = follicleFromOutputCurve(outputCurve)
                curve = curveFromFollicle(follicle)
                if cmds.objExists(curve) and isCurveDynamic(curve):
                    collider = addCollider(curve, colliderType)

    return collider


def addBranchControlColliders(node, colliderType='Sphere', verbose=False):
    """
    Add a hierarchy of colliders on the branch of dynamic controls
    :param node: The root control
    :param colliderType: sphere or box
    :param verbose: debug variable
    """
    colliders = []
    ctrl = control.Control.getControlFromNode(node)
    if cmds.objExists(ctrl):
        c = control.Control(ctrl)
        cAllDescendants = c.listRelativesControl(ad=True)
        cAllDescendants.insert(0, c)
        for c in cAllDescendants:
            dyn = c.getNode('dyn')
            if cmds.objExists(dyn):
                ikSplineHandles = riggingLib.getIkHandleList(dyn, verbose=False)
                if ikSplineHandles:
                    outputCurve = riggingLib.getCurveFromSplineIkHandle(ikSplineHandles[0])
                    follicle = follicleFromOutputCurve(outputCurve)
                    curve = curveFromFollicle(follicle)
                    if cmds.objExists(curve) and isCurveDynamic(curve):
                        colliders.append(addCollider(curve, colliderType))

        collider = colliders[0]
        colliderShape = dagLib.getFirstShape(collider)
        attrs = cmds.listAttr(colliderShape, v=True, k=True) or []
        for i in xrange(1, len(colliders)):
            colliders[i] = cmds.parent(colliders[i], collider)[0]
            cmds.makeIdentity(colliders[i], apply=False, t=True, r=True, s=True)
            colliderDestShape = dagLib.getFirstShape(colliders[i])
            for at in attrs:
                plugSource = colliderShape + '.' + at
                if cmds.attributeQuery(at, n=colliderDestShape, exists=True):
                    plugDest = colliderDestShape + '.' + at
                    cmds.connectAttr(plugSource, plugDest)
                    cmds.setAttr(plugDest, lock=True, keyable=False)

            cmds.hide(colliders[i])
            attributeLib.lockAllAttributes(colliders[i])
            cmds.setAttr('{0}.intermediateObject'.format(colliders[i]), True)

    return colliders


def cleanUpSystem(curve, verbose=False):
    """
    Clean the dynamic rig
    :param curve: The dynamic nurbsCurve
    """
    if not isCurveDynamic(curve):
        raise RuntimeWarning('[installDynamic] The curve {0} is not a dynamic curve'.format(curve))
        return False

    follicle = follicleFromCurve(curve)
    outputCurve = outputCurveFromFollicle(follicle)
    # We retreive from the curve an eventual ik system
    #
    ikSplineHandle = riggingLib.getSplineIkHandleFromCurve(curve)
    if cmds.objExists(ikSplineHandle):
        cmds.hide(ikSplineHandle)
        attributeLib.lockAllAttributes(ikSplineHandle)
        # Switch the connection from the original curve to the dyn curve
        #
        outCurvePlug = cmds.listHistory(outputCurve, query=True, futureWorldAttr=True)[0]
        inCurvePlug = '{0}.inCurve'.format(ikSplineHandle)
        if not cmds.isConnected(outCurvePlug, inCurvePlug):
            cmds.connectAttr(outCurvePlug, inCurvePlug, force=True)
            if verbose:
                print 'Connecting ', outCurvePlug, 'to', inCurvePlug

    hairSystem = hairSystemFromCurve(curve)
    nucleusSolver = nucleusFromHairSystem(hairSystem)
    try:
        cmds.delete(nucleusSolver)
    except:
        pass

    follicleTransform = dagLib.getFirstTransform(follicle)
    cmds.hide(follicleTransform)
    attributeLib.lockAllAttributes(follicleTransform)
    if verbose:
        print 'Hiding node and locking keyable attributes of', follicleTransform

    hairSystemTransform = dagLib.getFirstTransform(hairSystem)
    outputCurvesGroup = outputCurvesGroupFromCurve(curve)

    dynGroup = dagLib.getFirstParentOfType(follicleTransform, typ='dagNode', traverse=False)
    if cmds.objExists(dynGroup):
        groups = [hairSystemTransform, outputCurvesGroup]
        for group in groups:
            if cmds.objExists(group):
                parent = dagLib.getFirstParentOfType(group, typ='transform', traverse=False)
                if parent == dynGroup:
                    continue
                transformations = dagLib.getTransformations(group, space='world')
                group = cmds.parent(group, dynGroup)[0]
                cmds.setAttr('{0}.inheritsTransform'.format(group), False)
                dagLib.setTransformations(group, transformations, space='world')
                cmds.hide(group)
                attributeLib.lockAllAttributes(group)
                if verbose:
                    print 'Parenting node and locking keyable attributes of', group


def installDynamicControl(node, attributesNode=None, stretchyness=True, boneDirection='X',
                          stretchAttr='stretch', squash=True, squashAttr='squash', squashPower=.5, squashPowerAttr='squashPower',
                          verbose=False):
    """
    :param node: The control node
    :param attributesNode: where the dyn attrs will be created
    :param stretchyness: if we use stretch in the dynamic
    :param boneDirection: the direction of the bone
    :param str stretchAttr: The name of the attribute driving the stretch
    :param boolean squash: If strechyness is True, the possibility to have some squash effects on the chain
    :param str squashAttr: The name of the attribute driving the squash
    :param float squashPower: The strength of the squash
    :param str squashPowerAttr: The name of the attribute driving the squash power
    :TODO: Support y and z aligned joints for version of maya > 2014
    """
    if cmds.objExists(node):
        ctrl = control.Control.getControlFromNode(node)
        if cmds.objExists(ctrl):
            c = control.Control(ctrl)
            dyn = c.getNode('dyn')
            if cmds.objExists(dyn):
                cmds.warning('[installDynamicControl] Node {0} is already dynamic'.format(node))
                return

            cChild = c.getControlMainChild()
            if not cChild:  # We need at least a child to build a dynamic bone
                return
            # be sure that the dynamics will be built on a cg in the bindPose position
            #
            cg = c.getControlGroup()
            cg.goToBindPoseCg(progressBar=None)
            # Get the rig group to create the general dyn attrs on if the attributesNode is not specified
            #
            rigGroup = cg.getRigGroup()
            if attributesNode and (not cmds.objExists(attributesNode) or not isinstance(attributesNode, basestring)):
                attributesNode = None

            if not attributesNode:
                if cmds.objExists(rigGroup):
                    attributesNode = rigGroup
            # We collect the necessary informations to build the chains and the groups
            #
            root = c.getNode('root')
            pose = c.getNode('pose')  # @UnusedVariable
            sk = c.getNode('sk')  # @UnusedVariable

            rootChild = cChild.getNode('root')
            skChild = cChild.getNode('sk')  # @UnusedVariable
            # Pre-creation of the blendDyn attr in order to have the attr in the first position
            #
            blendAttrName = 'dynWeight'
            blenderPlug = ''
            if not cmds.attributeQuery(blendAttrName, n=ctrl, exists=True):
                cmds.addAttr(ctrl, k=True, ln=blendAttrName, at='double', min=.0, max=1.0, dv=.0)
                blenderPlug = ctrl + '.' + blendAttrName
            else:
                blenderPlug = ctrl + '.' + blendAttrName
                if cmds.attributeQuery(blendAttrName, n=ctrl, maxExists=True):
                    maximum = cmds.attributeQuery(blendAttrName, n=ctrl, maximum=True)[0]
                if maximum != 1.0:
                    mult = cmds.createNode('multDoubleLinear')
                    cmds.connectAttr(blenderPlug, mult + '.input1')
                    cmds.setAttr(mult + '.input2', (1.0 / maximum), lock=True)
                    blenderPlug = mult + '.output'
            # Creation of the group to store the local dyn system
            #
            dynGroupName = nameLib.buildNewName(ctrl, 'Dynamic', newPrefix='grp')
            dynGroup = cmds.createNode('transform', name=dynGroupName, parent=root)

            attrsList = [{'longName': 'showDynamicSystem', 'attributeType': 'bool', 'defaultValue': False}]
            attributeLib.createDynAttrs(ctrl, attrsList)
            cmds.connectAttr('{0}.showDynamicSystem'.format(ctrl), '{0}.visibility'.format(dynGroup))
            rev = cmds.createNode('reverse')
            cmds.connectAttr('{0}.showDynamicSystem'.format(ctrl), '{0}.inputX'.format(rev))
            cmds.connectAttr('{0}.outputX'.format(rev), '{0}.intermediateObject'.format(dynGroup))
            attributeLib.lockAllAttributes(dynGroup)
            # Creation of the ik bone
            #
            ikBaseJointName = nameLib.buildNewName(ctrl, '', newPrefix='dyn')
            ikBaseJoint = cmds.createNode('joint', name=ikBaseJointName, parent=dynGroup)
            ikTipJointName = nameLib.buildNewName(ctrl, 'Tip', newPrefix='dyn')
            ikTipJoint = cmds.createNode('joint', name=ikTipJointName, parent=ikBaseJoint)
            transformations = dagLib.getTransformations(rootChild, space='local', verbose=False)
            dagLib.setTransformations(ikTipJoint, transformations, space='local', verbose=False)
            ###################################################################
            # Registering this dynamic joint in the control
            #
            control.Control.setNodeIdToMultis(ctrl, ikBaseJoint, 'dyn')
            # Creation of the new skin joint
            #
            baseJointName = nameLib.buildNewName(ctrl, '', newPrefix='j')
            baseJoint = cmds.createNode('joint', name=baseJointName, parent=dynGroup)
            control.ControlGroup.connectControlToSkin(ctrl, baseJoint)
            # build the ik spline system
            #
            results = createIkSplineSystem(ikBaseJoint, jointSk=baseJoint, stretch=False)
            ikSplineHandle = results[0]
            curve = results[2]
            bpmGroup = skinClusterLib.getBindPreMatrixGroup(curve)
            bpmGroup = cmds.parent(bpmGroup, dynGroup)[0]
            attributeLib.lockAllAttributes(bpmGroup)
            # Install the dynamics
            #
            installDynamic(ctrl, curve, ctrl, worldTrigger=False, hairSystem=None)

            follicle = follicleFromCurve(curve)
            outputCurve = outputCurveFromFollicle(follicle)

            attrsList = [{'longName': 'dynamic', 'attributeType': 'bool', 'keyable': True, 'defaultValue': False},
                         {'longName': 'startFrame', 'attributeType': 'double', 'keyable': True, 'defaultValue': 1.0},
                         {'longName': 'interactive', 'attributeType': 'bool', 'keyable': True, 'defaultValue': False},
                         {'longName': 'gravity', 'attributeType': 'float', 'keyable': True, 'minValue': .0, 'defaultValue': 9.87},
                         {'longName': 'iterations', 'attributeType': 'long', 'keyable': True, 'minValue': 1, 'defaultValue': 4, 'maxValue': 100}
                         ]
            # Create the attrs on the attributesNode
            #
            if cmds.objExists(attributesNode):
                attributeLib.createDynAttrs(attributesNode, attrsList)
                keyableUdAttrs = cmds.listAttr(attributesNode, ud=True, keyable=True) or []
                for keyableUdAttr in keyableUdAttrs:
                    if cmds.attributeQuery(keyableUdAttr, node=ctrl, exists=True):
                        sourcePlug = attributesNode + '.' + keyableUdAttr
                        destPlug = ctrl + '.' + keyableUdAttr
                        if cmds.getAttr(destPlug, se=True):
                            cmds.connectAttr(sourcePlug, destPlug)
                            cmds.setAttr(destPlug, keyable=False, lock=True)

            # mult dynWeight by dynamics
            #
            multDynWeight = cmds.createNode('multDoubleLinear')
            cmds.connectAttr(blenderPlug, multDynWeight + '.input1')
            cmds.connectAttr(ctrl + '.dynamic', multDynWeight + '.input2')
            blenderPlug = multDynWeight + '.output'

            # Tune the iterations
            #
            cmds.setAttr('{0}.iterations'.format(attributesNode), 15)
            # Hide the unnecessary attributes
            #
            attrsList = [('pointLock', {'keyable': False, 'lock': True}),
                         ('startCurveAttract', {'keyable': False}),
                         ('attractionDamp', {'keyable': False})
                         ]

            stretchAttrsList = [('stretch', {'keyable': False, 'lock': True}),
                                ('squash', {'keyable': False, 'lock': True}),
                                ('squashPower', {'keyable': False, 'lock': True})
                                ]

            if not stretchyness:
                attrsList += stretchAttrsList

            if cmds.objExists(attributesNode):
                for attrName, kargs in attrsList:
                    cmds.setAttr('{0}.{1}'.format(ctrl, attrName), **kargs)

            ikChain = riggingLib.getIkHandleJointList(ikSplineHandle, includeStart=True, includeEnd=True, verbose=False)
            if stretchyness:
                installStretchyness(ikChain, outputCurve, stretchMethod='Local', boneDirection=boneDirection, localSystem=True, stretchAttr=stretchAttr, squash=True, squashAttr=squashAttr, squashPower=squashPower, squashPowerAttr=squashPowerAttr, maxValue=1.0, verbose=False)
                boneDirection = boneDirection.upper()
                directionAttr = 'translate{0}'.format(boneDirection)
                ikEndPlug = ikChain[-1] + '.' + directionAttr
                rootChildPlug = rootChild + '.' + directionAttr
                cmds.connectAttr(ikEndPlug, rootChildPlug, force=True)

                for keyableUdAttr, kargs in stretchAttrsList:
                    sourcePlug = ctrl + '.' + keyableUdAttr
                    destPlug = ikChain[0] + '.' + keyableUdAttr
                    if cmds.attributeQuery(keyableUdAttr, node=ikChain[0], exists=True) and cmds.getAttr(destPlug, se=True):
                        cmds.connectAttr(sourcePlug, destPlug)
                        cmds.setAttr(destPlug, **kargs)

                patchScale(curve)

            # Create the system to design the collision profile that will be connected to the clumpWidthScale
            #
            cmds.deleteAttr('{0}.collisionRadius'.format(ctrl))
            numIkJoints = len(ikChain)
            for i, ikJoint in enumerate(ikChain):
                attrsList = [{'longName': 'collisionRadius', 'attributeType': 'float', 'keyable': True, 'minValue': .0, 'defaultValue': 1.0}]
                attributeLib.createDynAttrs(ikJoint, attrsList)
                paramU = curveLib.getParamUOnCurve(ikJoint, curve, normalized=True)
                cmds.connectAttr('{0}.collisionRadius'.format(ikJoint), '{0}.clumpWidthScale[{1}].clumpWidthScale_FloatValue'.format(follicle, i))
                cmds.setAttr('{0}.clumpWidthScale[{1}].clumpWidthScale_Position'.format(follicle, i), paramU)
                cmds.setAttr('{0}.clumpWidthScale[{1}].clumpWidthScale_Interp'.format(follicle, i), 3)  # Spline interpolation
                # Get the direction of the joint
                #
                if i < numIkJoints - 1:
                    aimVector = skeletonLib.getJointAim(ikJoint, ikChain[i + 1], 1, False)
                else:
                    aimVector = skeletonLib.getJointAim(ikChain[i - 1], ikJoint, 1, False)

                makeNurbCircle = cmds.createNode('makeNurbCircle')
                circleShape = cmds.createNode('nurbsCurve', parent=ikJoint, name=(ikJoint + 'Shape'))
                cmds.connectAttr('{0}.outputCurve'.format(makeNurbCircle), '{0}.create'.format(circleShape))
                cmds.setAttr('{0}.normal'.format(makeNurbCircle), round(aimVector.x, 3), round(aimVector.y, 3), round(aimVector.z, 3), type='double3')
                cmds.connectAttr('{0}.collisionRadius'.format(ikJoint), '{0}.radius'.format(makeNurbCircle))

            # Connect upstream triggers
            #
            outMatrixPlugs = cmds.listConnections('{0}.matrix'.format(ctrl), s=False, d=True, p=True) or []
            if outMatrixPlugs:
                for outMatrixPlug in outMatrixPlugs:
                    outMatrixNode = attributeLib.nodeFromPlug(outMatrixPlug)
                    if cmds.objectType(outMatrixNode, isType='multMatrix'):
                        idx = attributeLib.getMultiFirstAvailableIndex(outMatrixNode, 'matrixIn')

                        #######################################################
                        # if cmds.objExists(rigGroup):
                        #     cmds.connectAttr('{0}.worldMatrix'.format(rigGroup), '{0}.matrixIn[{1}]'.format(outMatrixNode, idx))
                        # cParent = c.listRelativesControl(parent=True)
                        # if cParent:  # We need at least a child to build a dynamic bone
                        #     ctrlParent = cParent[0].getControl()
                        #     idx = attributeLib.getMultiFirstAvailableIndex(outMatrixNode, 'matrixIn')
                        #     cmds.connectAttr('{0}.worldMatrix'.format(ctrlParent), '{0}.matrixIn[{1}]'.format(outMatrixNode, idx))
                        #######################################################

                        # Patch DODORAPTOR 08/04/2016
                        #
                        cParent = c.listRelativesControl(parent=True)
                        if cParent:  # We need at least a child to build a dynamic bone
                            ctrlParent = cParent[0].getControl()
                            idx = attributeLib.getMultiFirstAvailableIndex(outMatrixNode, 'matrixIn')
                            cmds.connectAttr('{0}.worldMatrix'.format(ctrlParent), '{0}.matrixIn[{1}]'.format(outMatrixNode, idx))
                        else:
                            ro = c.getNode('root')
                            cmds.connectAttr('{0}.worldMatrix'.format(ro), '{0}.matrixIn[{1}]'.format(outMatrixNode, idx))


            # Create the blending system
            #
            pairBlend = cmds.createNode('pairBlend')
            cmds.setAttr('{0}.rotInterpolation'.format(pairBlend), 1)
            cmds.connectAttr(blenderPlug, pairBlend + '.weight', force=True)

            cmds.connectAttr(ctrl + '.translate', pairBlend + '.inTranslate1', force=True)
            cmds.connectAttr(ctrl + '.rotate', pairBlend + '.inRotate1', force=True)
            cmds.connectAttr(ikBaseJoint + '.translate', pairBlend + '.inTranslate2', force=True)
            cmds.connectAttr(ikBaseJoint + '.rotate', pairBlend + '.inRotate2', force=True)

            skTranslatePlug = sk + '.translate'
            if attributeLib.isPlugConnected(skTranslatePlug, side=0):
                attributeLib.unPlug(skTranslatePlug, source=True, dest=False, force=True, verbose=False)

            cmds.connectAttr(pairBlend + '.outTranslate', skTranslatePlug, force=True)

            skRotatePlug = sk + '.rotate'
            if attributeLib.isPlugConnected(skRotatePlug, side=0):
                attributeLib.unPlug(skRotatePlug, source=True, dest=False, force=True, verbose=False)

            cmds.connectAttr(pairBlend + '.outRotate', skRotatePlug, force=True)
            cmds.connectAttr(sk + '.rotateOrder', pairBlend + '.rotateOrder', force=True)

            blendColors = cmds.createNode('blendColors')
            cmds.connectAttr(blenderPlug, blendColors + '.blender', force=True)

            skScalePlug = sk + '.scale'
            if attributeLib.isPlugConnected(skScalePlug, side=0):
                attributeLib.unPlug(skScalePlug, source=True, dest=False, force=True, verbose=False)

            cmds.connectAttr(ctrl + '.scale', blendColors + '.color2', force=True)
            cmds.connectAttr(ikBaseJoint + '.scale', blendColors + '.color1', force=True)
            cmds.connectAttr(blendColors + '.output', skScalePlug, force=True)

            # Clean-up the rig
            #
            cleanUpSystem(curve)
        else:
            raise RuntimeError('[installDynamicControl] Unable to retreive the control object from node "{0}"'.format(node))
    else:
        raise ValueError('[installDynamicControl] The supplied node "{0}" does not exist'.format(node))


def installBranchDynamicControl(branchRootNode, attributesNode=None, stretchyness=True, boneDirection='X',
                                stretchAttr='stretch', squash=True, squashAttr='squash', squashPower=.5, squashPowerAttr='squashPower',
                                verbose=False):
    """
    :param branchRootNode: The root control node
    :param attributesNode: where the dyn attrs will be created
    :param stretchyness: if we use stretch in the dynamic
    :param boneDirection: the direction of the bone
    :param str stretchAttr: The name of the attribute driving the stretch
    :param boolean squash: If strechyness is True, the possibility to have some squash effects on the chain
    :param str squashAttr: The name of the attribute driving the squash
    :param float squashPower: The strength of the squash
    :param str squashPowerAttr: The name of the attribute driving the squash power
    :TODO: Support y and z aligned joints for version of maya > 2014
    """
    if cmds.objExists(branchRootNode):
        ctrl = control.Control.getControlFromNode(branchRootNode)
        if cmds.objExists(ctrl):
            c = control.Control(ctrl)
            cAllDescendants = c.listRelativesControl(allDescendants=True)
            if not cAllDescendants:  # We need at least a child to build a dynamic chain
                return
            cAllDescendants.insert(0, c)
            if len(cAllDescendants) > 1:
                for cChild in cAllDescendants:
                    node = cChild.getControl()
                    installDynamicControl(node, attributesNode, stretchyness, boneDirection, stretchAttr, squash, squashAttr, squashPower, squashPowerAttr, verbose=False)
                    cChild.updateControl()  # allow to retreive the new nodeId 'dyn'
                    # Now we must connect the dufferent collision helpers in the hierarchy
                    #
                    parents = cChild.listRelativesControl(parent=True)
                    if parents:
                        parentDynJoint = parents[0].getNode('dyn')
                        if cmds.objExists(parentDynJoint):  # The parent control is dynamic
                            parentDynJointChildren = cmds.listRelatives(parentDynJoint, pa=True, c=True, type='joint') or []
                            if parentDynJointChildren:
                                parentDynJointTip = parentDynJointChildren[0]
                                dynJoint = cChild.getNode('dyn')
                                if verbose:
                                    print 'dyn joint:', dynJoint, ' parent dyn joint tip:', parentDynJointTip
                                if cmds.objExists(dynJoint):
                                    if cmds.getAttr('{0}.collisionRadius'.format(parentDynJointTip), se=True):
                                        cmds.connectAttr('{0}.collisionRadius'.format(dynJoint), '{0}.collisionRadius'.format(parentDynJointTip), force=True)
                                        cmds.setAttr('{0}.collisionRadius'.format(parentDynJointTip), lock=True, keyable=False)
                                        parentDynJointTipShape = dagLib.getFirstShape(parentDynJointTip)
                                        if cmds.objExists(parentDynJointTipShape):
                                            cmds.hide(parentDynJointTipShape)

        else:
            raise RuntimeError('[installDynamicControl] Unable to retreive the control object from node "{0}"'.format(node))
    else:
        raise ValueError('[installDynamicControl] The supplied branch root  "{0}" does not exist'.format(branchRootNode))


###############################################################################
# # Patch for dyn refresh problem
# #
# controls = cmds.ls('c_*', sl=True, tr=True) or []
# for c in controls:
#     if cmds.attributeQuery('dynamic', node=c, exists=True) and cmds.attributeQuery('dynWeight', node=c, exists=True):
#         outDynamic = cmds.listConnections(c + '.dynamic', s=False, d=True, scn=True) or []
#         if len(outDynamic) == 1:
#             outDynWeight = cmds.listConnections(c + '.dynWeight', s=False, d=True, scn=True, p=True) or []
#             if outDynWeight:
#                 print('Patch control {0}'.format(c))
#                 multDynWeight = cmds.createNode('multDoubleLinear')
#                 cmds.connectAttr(c + '.dynWeight', multDynWeight + '.input1')
#                 cmds.connectAttr(c + '.dynamic', multDynWeight + '.input2')
#                 for cx in outDynWeight:
#                     if not cmds.isConnected(multDynWeight + '.output', cx):
#                         cmds.connectAttr(multDynWeight + '.output', cx, force=True)
#         else:
#             cmds.warning('Dynamic already patched for control {0}...'.format(c))
###############################################################################








