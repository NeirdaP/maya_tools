# -*- coding: utf-8 -*-
'''
Created on 19 janv. 2016

@author: ogeorges
'''
from uas.common.ui.qt_abstraction import QProgressBar

from maya import cmds
from maya.api.OpenMaya import MGlobal

from ..foundations import nameLib, dagLib, dgLib, animLib, skeletonLib


__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2016 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


def getChildSk(dagNode):
    """
    Get all the first sk child joint
    :param dagNode: The current joint
    """
    childSk = None
    if dagNode and cmds.objExists(dagNode):
        children = dagLib.getHierarchyBranch(dagNode, typ='joint', traverse=True)[::-1][1:]  # Reversed with exclusion of the dagNode
        if children:
            for child in children:
                np = nameLib.NameParser(child)
                prefix = np.getNamePrefix()
                if prefix == 'sk':
                    childSk = child
                    break

        if not childSk:  # Try another method, it really depends of how the fk chain has been built...
            rootJoint = dagLib.getHierarchyRoot(dagNode, nodeType='joint', traverse=True)
            branch = dagLib.getHierarchyBranch(rootJoint, typ='joint', traverse=True)
            branch = dagLib.sortByHierarchyDepth(branch, typ='joint', traverse=True)
            skBranch = []
            for node in branch:
                np = nameLib.NameParser(node)
                prefix = np.getNamePrefix()
                if prefix == 'sk':
                    skBranch.append(node)
            index = skBranch.index(dagNode)
            if index < (len(skBranch) - 1):
                childSk = skBranch[index + 1]

    return childSk


def getParentSk(dagNode):
    """
    Get the first parent with an sk joint
    :param sk: The current joint
    """
    sk = None
    if dagNode and cmds.objExists(dagNode):
        root = dagLib.getFirstParentOfType(dagNode, typ='joint', traverse=True)
        if cmds.objExists(root):
            children = cmds.listRelatives(root, c=True, pa=True, type='joint') or []
            if children:
                for child in children:
                    np = nameLib.NameParser(child)
                    prefix = np.getNamePrefix()
                    if prefix == 'sk':
                        return child

            sk = getParentSk(root)

    return sk


def getParentHook(dagNode):
    """
    Get the first parent that is a hook
    :param sk:
    """
    hook = None
    if dagNode and cmds.objExists(dagNode):
        parent = dagLib.getFirstParentOfType(dagNode, typ='transform', traverse=True)
        if cmds.objExists(parent):
            np = nameLib.NameParser(parent)
            prefix = np.getNamePrefix()
            if prefix == 'hook':
                return parent

            hook = getParentHook(parent)

    return hook


def searchSkParent(dagNode, verbose=False):
    """
    Search the sk node to parent the current dagNode
    :param dagNode: The current sk joint
    """
    parentSk = None
    if dagNode and cmds.objExists(dagNode):
        parentRoot = dagLib.getFirstParentOfType(dagNode, typ='all', traverse=True)
        parentSk = getParentSk(parentRoot)
        if not parentSk:
            parentHook = getParentHook(dagNode)
            if parentHook:
                if verbose:
                    print 'Parent hook: ' + parentHook
                decomposeMatrix = dgLib.getFirstTypedConnected('decomposeMatrix', parentHook, returnPlug=False, source=True, destination=False, depth=-1, verbose=False)
                if cmds.objExists(decomposeMatrix):
                    if verbose:
                        print '\tDecomposeMatrix: ' + decomposeMatrix
                    upstreamDagNode = dgLib.getFirstTypedConnected('dagNode', parentHook, returnPlug=False, source=True, destination=False, depth=-1, verbose=False)
                    if cmds.objExists(upstreamDagNode):
                        if verbose:
                            print '\t\tUpstreamDagNode: ' + upstreamDagNode
                        parentSk = getParentSk(upstreamDagNode)
                        if not parentSk:
                            parentSk = searchSkParent(upstreamDagNode, verbose)
                else:
                    constraint = dgLib.getFirstTypedConnected('constraint', parentHook, returnPlug=False, source=True, destination=False, depth=-1, verbose=False)
                    if cmds.objExists(constraint):
                        if verbose:
                            print '\tConstraint: ' + constraint
                        targets = animLib.getConstraintTargets(constraint, returnType='nodes', verbose=False)
                        if targets:
                            if verbose:
                                print('\t\tTargets {0}: '.format(targets))
                            for target in targets:
                                parentSk = searchSkParent(target, verbose)
                                if parentSk:
                                    return parentSk
                        else:
                            return None

    return parentSk


def duplicateSkinningSkeleton(rigRoot, verbose=False, progressBar=None):
    """
    Duplicate the sk joint of a rig and create a hierarchy. This function is mainly used when the interactive skinBind method is used.
    The interactive skinBind method can only be used on bones and not on joints.
    :param rigRoot: The root of the rig
    :return list: The new created joints
    :TODO: retreive scale shear and scaleCompensate
    """
    skHierarchy = []
    if not cmds.objExists(rigRoot):
        raise ValueError('[duplicateSkinningSkeleton] The supplied rig root does not exist')

    joints = cmds.listRelatives(rigRoot, ad=True, type='joint', pa=True) or []
    if not joints:
        MGlobal.displayWarning('[duplicateSkinningSkeleton] No joints under {0}'.format(rigRoot))

    skGroupName = 'grp_skinningJoints'
    if cmds.objExists(skGroupName):
        return (cmds.listRelatives(skGroupName, ad=True, type='joint', pa=True) or [])[::-1]

    skGroup = cmds.createNode('transform', name=skGroupName)

    createdBar = False
    if not progressBar:
        progressBar = QProgressBar()
        progressBar.setWindowTitle('Duplicating skinning skeleton')
        createdBar = True

    progressBar.setMinimum(0)
    progressBar.setMaximum(len(joints))
    progressBar.setVisible(True)
    progressBar.setFormat('Duplicating joints %p%')

    data = {}
    for i, joint in enumerate(joints):  # @UnusedVariable
        if isinstance(progressBar, QProgressBar):
            progressBar.setValue(i)
        np = nameLib.NameParser(joint)
        shortName = np.getShortName()
        prefix = np.getNamePrefix()
        if not prefix == 'sk':
            continue

        if verbose:
            print('Current skinning joint: {0}'.format(shortName))

        if len(skHierarchy) > 0:
            if verbose:
                print('\tLast created skinning joint: {0}'.format(skHierarchy[-1]))

        transformations = dagLib.getTransformations(joint, space='world', verbose=False)
        scale = (1.0, 1.0, 1.0)
        shear = (.0, .0, .0)
        transformations = (transformations[0], transformations[1], scale, shear)
        rotateOrder = cmds.getAttr('{0}.rotateOrder'.format(joint))

        parentSk = searchSkParent(joint, verbose)
        if parentSk:
            np.setName(parentSk)
            parentSk = np.getShortName()

        newSk = cmds.createNode('joint', n=shortName, parent=skGroup)
        if verbose:
            cmds.refresh()
        cmds.setAttr('{0}.rotateOrder'.format(newSk), rotateOrder)
        dagLib.setTransformations(newSk, transformations=transformations, space='world', verbose=False)

        data[newSk] = parentSk
        skHierarchy.append(newSk)

    nameLib.setLabelsToJoints(skHierarchy, verbose=verbose)

    count = 0
    progressBar.setMinimum(0)
    progressBar.setMaximum(len(data))
    progressBar.setFormat('Recreating parenting %p%')
    for sk in data:
        count += 1
        if isinstance(progressBar, QProgressBar):
            progressBar.setValue(count)
        if verbose:
            print('Searching parent for {0}'.format(sk))
        skParent = data[sk]
        if skParent:
            if verbose:
                print('\tParent short name {0}'.format(skParent))
            pattern = ('\\b' + skParent + '\\b')
            filters = nameLib.filterByName(pattern, (cmds.listRelatives(skGroup, ad=True, pa=True, type='joint') or []))
            if filters:
                if verbose:
                    print('\tFind {0} in the joints created, use the first one'.format(filters))
                sk = cmds.parent(sk, filters[0])[0]
                skeletonLib.rotateToJointOrient(sk)

    if isinstance(progressBar, QProgressBar):
        progressBar.reset()
        progressBar.setVisible(False)
        if createdBar:
            progressBar.deleteLater()

    skHierarchy = (cmds.listRelatives(skGroup, ad=True, pa=True, type='joint') or [])[::-1]
    return skHierarchy









































