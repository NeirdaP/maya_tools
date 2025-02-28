# -*- coding: utf-8 -*-
'''
Created on 16 juin 2015

@author: ogeorges
'''
import math

import maya.api.OpenMaya as om
import maya.cmds as cmds
import dagLib, mathLib, matrixLib, attributeLib, nameLib


__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2015 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"
__refactor_date__ = 20180616
__refactor_author__ = "Juline"

import smks_core.src.python.maths.scalars.utils


def doCreateJointAxisAttributes():
    '''
    Interactive version of createJointAxisAttributes, use the selection
    '''
    success = True
    currentSelection = cmds.ls(sl=True, type='transform')
    if currentSelection:
        for obj in currentSelection:
            success *= createJointAxisAttributes(obj, keyable=False, aim=(1, 0, 0), up=(0, 1, 0))
    else:
        raise RuntimeWarning('[doCreateJointAxisAttributes] Selection is empty, transforms must be selected')

    return success


def createJointAxisAttributes(node, keyable=False, aim=(1, 0, 0), up=(0, 1, 0)):
    '''
    Create the default aim and up attributes on an object that are used to align the transforms
    '''
    success = True
    if not cmds.objExists(node):
        success = False
        return success

    try:
        if not cmds.attributeQuery('aim', node=node, exists=True):
            cmds.addAttr(node, ln='aim', at='double3')
            cmds.addAttr(node, k=keyable, ln='aimX', at='double', p='aim')
            cmds.addAttr(node, k=keyable, ln='aimY', at='double', p='aim')
            cmds.addAttr(node, k=keyable, ln='aimZ', at='double', p='aim')
        cmds.setAttr(('%s.aim' % node), aim[0], aim[1], aim[2], type='double3')
    except:
        raise
        success *= False

    try:
        if not cmds.attributeQuery('up', node=node, exists=True):
            cmds.addAttr(node, ln='up', at='double3')
            cmds.addAttr(node, k=keyable, ln='upX', at='double', p='up')
            cmds.addAttr(node, k=keyable, ln='upY', at='double', p='up')
            cmds.addAttr(node, k=keyable, ln='upZ', at='double', p='up')
        cmds.setAttr(('%s.up' % node), up[0], up[1], up[2], type='double3')
    except:
        raise
        success *= False

    return success


def doRotateToJointOrient():
    '''
    Interactive version of rotateToJointOrient
    '''
    results = []
    selection = cmds.ls(sl=True, type='joint') or []
    if len(selection):
        for joint in selection:
            try:
                rotateToJointOrient(joint)
                results.append(joint)
            except:
                pass
    else:
        cmds.error('[doRotateToJointOrient] No joints selected')

    return results


def rotateToJointOrient(joint):
    '''
    Concatenate the complete rotation matrix to the jointOrient
    '''
    if not cmds.objExists(joint):
        cmds.error('[rotateToJointOrient] The supplied joint {0} does not exist'.format(joint))

    if not cmds.objectType(joint, isAType='joint'):
        cmds.error('[rotateToJointOrient] The supplied node {0} is not a joint or a derivate type'.format(joint))

    try:
        selectionList = om.MSelectionList()
        selectionList.add(joint)
        dagPath = selectionList.getDagPath(0)

        inclusiveMatrix = dagPath.inclusiveMatrix()
        exclusiveMatrixInverse = dagPath.exclusiveMatrixInverse()
        matrix = inclusiveMatrix * exclusiveMatrixInverse
        transformationMatrix = om.MTransformationMatrix(matrix)

        eulerRotation = transformationMatrix.rotation(asQuaternion=False)
        jointOrientX = om.MAngle(eulerRotation.x).asDegrees()
        jointOrientY = om.MAngle(eulerRotation.y).asDegrees()
        jointOrientZ = om.MAngle(eulerRotation.z).asDegrees()

        cmds.setAttr('{0}.rotateAxisX'.format(joint), .0)
        cmds.setAttr('{0}.rotateAxisY'.format(joint), .0)
        cmds.setAttr('{0}.rotateAxisZ'.format(joint), .0)

        cmds.setAttr('{0}.rotateX'.format(joint), .0)
        cmds.setAttr('{0}.rotateY'.format(joint), .0)
        cmds.setAttr('{0}.rotateZ'.format(joint), .0)

        cmds.setAttr('{0}.jointOrientX'.format(joint), jointOrientX)
        cmds.setAttr('{0}.jointOrientY'.format(joint), jointOrientY)
        cmds.setAttr('{0}.jointOrientZ'.format(joint), jointOrientZ)
    except:
        raise


def doJointOrientToRotate():
    '''
    Interactive version of jointOrientToRotate
    '''
    results = []
    selection = cmds.ls(sl=True, type='joint') or []
    if len(selection):
        for joint in selection:
            try:
                jointOrientToRotate(joint)
                results.append(joint)
            except:
                pass
    else:
        cmds.error('[doJointOrientToRotate] No joints selected')
    return results


def jointOrientToRotate(joint):
    '''
    Concatenate the complete rotation matrix to the rotate
    '''
    if not cmds.objExists(joint):
        cmds.error('[jointOrientToRotate] The supplied joint {0} does not exist'.format(joint))
    if not cmds.objectType(joint, isAType='joint'):
        cmds.error('[jointOrientToRotate] The supplied node {0} is not a joint or a derivate type'.format(joint))
    try:
        selectionList = om.MSelectionList()
        selectionList.add(joint)
        dagPath = selectionList.getDagPath(0)
        inclusiveMatrix = dagPath.inclusiveMatrix()
        exclusiveMatrixInverse = dagPath.exclusiveMatrixInverse()
        matrix = inclusiveMatrix * exclusiveMatrixInverse
        transformationMatrix = om.MTransformationMatrix(matrix)
        eulerRotation = transformationMatrix.rotation(asQuaternion=False)
        eulerRotation.reorderIt(cmds.getAttr("{0}.rotateOrder".format(joint)))
        rx = om.MAngle(eulerRotation.x).asDegrees()
        ry = om.MAngle(eulerRotation.y).asDegrees()
        rz = om.MAngle(eulerRotation.z).asDegrees()
        cmds.setAttr("{0}.rotateAxis".format(joint), .0, .0, .0)
        cmds.setAttr("{0}.rotate".format(joint), rx, ry, rz)
        cmds.setAttr("{0}.jointOrient".format(joint), .0, .0, .0)
    except:
        raise


def getSkeletonRoot(node, mixed):
    """
    """
    root = ''

    if cmds.objExists(node) and (cmds.objectType(node, isAType='joint') or mixed):
        root = dagLib.getHierarchyRoot(node, 'joint', mixed)
    else:
        raise ValueError('[getSkeletonRoot] {0} does not exist or is not a joint'.format(node))

    return root


def getSkeletonJointDepth(node, mixed):
    """Cette procédure renvoie la "profondeur" du joint par rapport au root.
    0 pour le root, 1 pour ses fils et ainsi de suite.
    :param node unicode - le node de type joint.
    :param mixed boolean: si true alors l'exploration traverse les nodes non joints.
    :rtyp int: la profondeur du node.
    """
    depth = 0

    if cmds.objExists(node) and (cmds.objectType(node, isAType='joint') or mixed != 0):
        depth = dagLib.getHierarchyNodeDepth(node, 'joint', mixed)
    else:
        raise ValueError('[getskeletonJointDepth] {0} does not exist or is not a joint'.format(node))

    return depth


def sortBySkeletonDepth(jointList, mixed):
    """Cette procédure trie par hierarchie (du root en premier vers les feuilles en dernier).
    :param jointList unicode[]: une liste de nodes de type joint.
    :param mixed boolean: si true alors l'exploration traverse les nodes non joints.
    :return unicode[]: la liste triée par ordre de profondeur (root d'abord).
    """
    sortedJoints = dagLib.sortByHierarchyDepth(jointList, 'joint', mixed)
    return sortedJoints


def getSkeletonBranch(node, mixed):
    """Cette procédure renvoie la branche d'un squelette située sous le joint "node".
    mixed = 0 s'arrête au premier node qui ne soit pas un "joint".
    mixed = 1 traverse les transform (mais ne les comptabilise pas).
    mixed = 2 renvoie joints et transforms.
    Cette dernière option est identique à AM_getHierarchyBranch (node, "all", mixed).
    :param node unicode: le node de type joint.
    :param mixed int: si l'exploration traverse les nodes non joints et/ou les comtabilise.
    :rtyp list[]: la branche partant du node.
    """
    children = []

    if cmds.objExists(node) and (cmds.nodeType(node) == 'joint' or mixed != 0):
        if mixed == 2:
            children = dagLib.getHierarchyBranch(node, 'all', mixed)
        else:
            children = dagLib.getHierarchyBranch(node, 'joint', mixed)
    else:
        raise ValueError('[getSkeletonBranch] {0} is not a joint'.format(node))

    return children


def getSkeletonPath(ancestor, descendant, mixed):
    """Cette procédure renvoie le "chemin" dans une hiérarchie qui mène de "ancestor" à "descendant".
    C'est à dire la sous branche de "ancestor" qui contient "descendant".
    Sur une shape instanciée ne renverra que le premier path trouvé.
    :param ancestor unicode: le node de type joint ancetre.
    :param descendant unicode: le node de type joint descendant.
    :param mixed boolean: si true alors l'exploration traverse les nodes non joints.
    :return unicode[]: le chemin trouvé.
    """
    path = []

    if mixed:
        typ = 'all'
    else:
        typ = 'joint'

    if (cmds.objExists(ancestor) and cmds.nodeType(ancestor) == 'joint') and (cmds.objExists(descendant) and (cmds.nodeType(descendant) == 'joint' or mixed)):
        path = dagLib.getHierarchyPath(ancestor, descendant, typ)
    else:
        raise ValueError('[getSkeletonPath] {0} is not a joint'.format(descendant))

    return path


def getBranchUpperJoint(joint, traverse=True):
    """
    this proc return the upper joint with only one child in a branch
    :param joint:
    :param traverse: To traverse the hierarchy with transform
    :retur: the found joint
    """

    if traverse:
        typ = 'transform'
    else:
        typ = 'joint'

    parent = cmds.listRelatives(joint, type=typ, p=True, pa=True) or []
    if parent:
        children = cmds.listRelatives(parent[0], c=True, pa=True, type=typ) or []
        if len(children) > 1:
            return joint
        joint = parent[0]
        joint = getBranchUpperJoint(joint, traverse)

    return joint


def getSkeletonBranchRoot(dagNodes, mixed):
    """Cette procédure renvoie renvoie le(s) root(s) d'une branche,si la liste comporte des branches distinctes, renvoie plusieurs roots.
    :param dagNodes unicode[]: la liste des nodes à traiter.
    :param mixed boolean: si true alors l'exploration traverse les nodes non joints.
    :rtyp unicode[]: les roots trouvés.
    """

    outside = False
    traverse = mixed
    roots = dagLib.getBranchRoot(dagNodes, 'joint', outside, traverse)
    return roots


def getJointMainChildLoop(joint, parentAim, mixed):
    """
    Détermine la direction "aim" du joint (vecteur de ce joint vers
    sont descendant "refChild". Si "refChild" n'est pas précisé ("")
    on prend celui des descendant qui est le plus "dans l'axe" (par rapport
    au vector "père de joint" -> "joint". Si "joint" n'a pas de père, on évalue
    la direction "0 0 0" vers "joint" comme "direction de l'axe principal"
    (typiquement pour un root, proche de <<0.0, 1.0, 0.0>> = axe Y
    le paramètre mixed indique s'il faut accepter ou non les tranforms intercalés dans le squelette
    0 = squelettes uniquement composés de "joint"
    1 = squelettes mixtes
    Pour mixed = 1 ils se peut donc que le "main child" soit un transform et non un joint
    :param joint unicode: le joint.
    :param aim MVector aim direction of the parent
    :param mixed boolean: si true l'exploration traverse les nodes non joints.
    :rtyp unicode: le fils le plus proche dans la direction du aim vector.
    """

    axisTolerance = cmds.tolerance(q=True, linear=True)

    mainChild = ''

    maxDot = 0.0

    if mixed:
        jointChildren = cmds.listRelatives(joint, c=True, pa=True, typ=('joint', 'transform')) or []
    else:
        jointChildren = cmds.listRelatives(joint, c=True, pa=True, typ='joint') or []

    if len(jointChildren):
        jointPos = cmds.xform(joint, q=True, ws=True, t=True)

        # We take the first one if we're the impossibility to find a good candidate
        #
        mainChild = jointChildren[0]

        for child in jointChildren:
            if cmds.objectType(child, isAType='joint') or mixed:
                childPos = cmds.xform(child, q=True, ws=True, t=True)
                childDirection = [.0, .0, .0]
                childDirection[0] = childPos[0] - jointPos[0]
                childDirection[1] = childPos[1] - jointPos[1]
                childDirection[2] = childPos[2] - jointPos[2]

                childDirection = om.MVector(childDirection[0], childDirection[1], childDirection[2])
                nextChild = child
                if mathLib.equivalentTol(childDirection.length(), 0.0, axisTolerance):
                    warningString = child + ' is superposed on ' + joint + ', '
                    nextChild = getJointMainChildLoop(child, parentAim, mixed)
                    if nextChild == '':
                        warningString += 'and unable to find suitable child for ' + child
                        childDirection = om.MVector.kZeroVector
                    else:
                        warningString += 'using ' + nextChild + ' instead'
                        childPos = cmds.xform(child, q=True, ws=True, t=True)
                        childDirection = [.0, .0, .0]
                        childDirection[0] = childPos[0] - jointPos[0]
                        childDirection[1] = childPos[1] - jointPos[1]
                        childDirection[2] = childPos[2] - jointPos[2]

                        childDirection = om.MVector(childDirection[0], childDirection[1], childDirection[2])

                    print warningString

                if mathLib.equivalentTol(childDirection.length(), 0.0, axisTolerance):
                    cmds.warning('[getJointMainChildLoop] Unable to get valid direction for joint {0}, skipped'.format(child))
                else:
                    curDot = smks_core.src.python.maths.scalars.utils.normalize() * smks_core.src.python.maths.scalars.utils.normalize()
                    curDot = math.fabs(curDot)
                    if curDot > maxDot:
                        maxDot = curDot
                        mainChild = nextChild

    return mainChild


def getJointMainChild(joint, mixed):
    """Cette procédure récupère le fils le plus proche dans la direction "aim" du joint.
    Si "joint" n'a pas de père, on évalue la direction "0 0 0" vers "joint" comme "direction de l'axe principal" (typiquement pour un root, proche de <<0.0, 1.0, 0.0>> = axe Y).
    Paramètre mixed : 0 = squelettes uniquement composés de "joint"
    1 = squelettes mixtes (il se peut donc que le mainChild soit un transform et non un joint.)
    :param joint unicode: le joint.
    :param mixed boolean: si true l'exploration traverse les nodes non joints.
    :rtyp unicode: le fils le plus proche dans la direction du aim vector.
    """
    mainChild = ''
    if cmds.objExists(joint) and (cmds.objectType(joint, isAType='joint') or mixed):
        print 'Finding parent aim for node ', joint
        aim = getJointParentAim(joint, 0, mixed)
        mainChild = getJointMainChildLoop(joint, aim, mixed)
    else:
        raise ValueError('[getJointMainChild] joint {0} does not exist'.format(joint))

    return mainChild


def doGetJointMainChild():
    """Cette procédure récupère le fils le plus proche dans la direction "aim" du joint sélectionné.
    Si "joint" n'a pas de père, on évalue la direction "0 0 0" vers "joint" comme "direction de l'axe principal" (typiquement pour un root, proche de <<0.0, 1.0, 0.0>> = axe Y).
    Paramètre mixed à 1 squelettes mixtes (il se peut donc que le mainChild soit un transform et non un joint.)
    """
    mainChild = ''

    sel = cmds.ls(sl=True, typ='joint') or []

    mixed = True  # Squelette mixtes (avec transforms intercalés)

    if len(sel) > 0:
        mainChild = getJointMainChild(sel[0], mixed)
    else:
        raise ValueError('[doGetJointMainChild] You must select a joint to call getJointMainChild on')

    return mainChild


def getJointMainDirectionLoop(joint, mixed, space):
    """
    Détermine la direction principal du joint (vecteur de ce joint vers
    le barycentre de ses fils
    le paramètre mixed indique s'il faut accepter ou non les tranforms intercalés dans le squelette
    0 = squelettes uniquement composés de "joint"
    1 = squelettes mixtes
    Pour mixed = 1 ils se peut donc que le "main child" soit un transform et non un joint
    :param joint unicode: le joint.
    :param space int: le referentiel.
    :param mixed boolean: si true l'exploration traverse les nodes non joints.
    :rtyp unicode: le fils le plus proche dans la direction du aim vector.
    """

    axisTolerance = cmds.tolerance(q=True, linear=True)

    mainDir = getJointParentAim(joint, space, mixed)  # we take the parent aim by default

    if mixed:
        jointChildren = cmds.listRelatives(joint, c=True, pa=True, typ=('joint', 'transform')) or []
    else:
        jointChildren = cmds.listRelatives(joint, c=True, pa=True, typ='joint') or []

    if len(jointChildren):
        jointPos = cmds.xform(joint, q=True, ws=True, t=True)
        childPos = dagLib.childrenBarycenter(joint, mixed, space=0)
        childDirection = [.0, .0, .0]
        childDirection[0] = childPos[0] - jointPos[0]
        childDirection[1] = childPos[1] - jointPos[1]
        childDirection[2] = childPos[2] - jointPos[2]

        childDirection = om.MVector(childDirection[0], childDirection[1], childDirection[2])
        if mathLib.equivalentTol(childDirection.length(), 0.0, axisTolerance):
            cmds.warning('[getJointMainDirectionLoop] Unable to find suitable direction for {0}, parent aim will be used'.format(joint))
            mainDir = getJointParentAim(joint, space, mixed)
        else:
            mainDir = om.MVector(childDirection[0], childDirection[1], childDirection[2])

        smks_core.src.python.maths.scalars.utils.normalize()

        if space == 1:
            jointWorldInverseMatrix = om.MMatrix(cmds.getAttr(joint + '.worldInverseMatrix'))
            mainDir *= jointWorldInverseMatrix

    return mainDir


def getJointMainDirection(joint, mixed, space):
    """Cette procédure renvoie le vecteur direction entre joint et le barycentre de ses fils.
    Si "joint" n'a pas de fils, on prendra la direction aim de son parent
    Paramètre mixed : 0 = squelettes uniquement composés de "joint"
    1 = squelettes mixtes (il se peut donc que le mainChild soit un transform et non un joint.)
    :param joint unicode: le joint.
    :param mixed boolean: si true l'exploration traverse les nodes non joints.
    :param space int: le referentiel.
    :rtyp MVector: la direction la plus parallele au aim du père.
    """
    mainDir = om.MVector.kZeroVector
    if cmds.objExists(joint) and (cmds.objectType(joint, isAType='joint') or mixed):
        mainDir = getJointMainDirectionLoop(joint, mixed, space)
    else:
        raise ValueError('[getJointMainDirection] joint {0} does not exist'.format(joint))

    return mainDir


def doGetJointMainDirection(space=1):  # local space by default
    """Cette procédure renvoie le vecteur direction entre joint et le barycentre de ses fils.
    Si "joint" n'a pas de fils, on prendra la direction aim de son parent
    renvoi la direction dans l'espace local du joint
    """
    mainDir = om.MVector.kZeroVector

    sel = cmds.ls(sl=True, typ='joint') or []

    mixed = True  # Squelette mixtes (avec transforms intercalés)

    if len(sel) > 0:
        mainDir = getJointMainDirection(sel[0], mixed, space)
    else:
        raise ValueError('[doGetJointMainDirection] You must select a joint to call getJointMainChild on')

    return mainDir


def getJointParentAim(joint, space, mixed):
    """Cette proc�dure récupère la direction "aim" du parent du joint.
    Paramètre space : 0="world" 1 ="repère local du joint" 2 = "repère local du père du joint"
    Paramètre mixed : 0 = squelettes uniquement composés de "joint"
    1 = squelettes mixtes (il se peut donc que le p�re soit un transform et non un joint, sauf dans le cas ou joint est le plus haut "joint" du la hi�rarchie = le root du squelette.)
    :param joint unicode: le joint.
    :param space int: le referentiel.
    :param mixed boolean: si true l'exploration traverse les nodes non joints.
    :rtyp MVector: aim vector du joint.
    """
    axisTolerance = cmds.tolerance(query=True, linear=True)

    parentAimVector = om.MVector.kZeroVector

    sceneUp = cmds.upAxis(query=True, ax=True)
    sceneFront = ''
    sceneRight = ''  # @UnusedVariable

    up = om.MVector.kZeroVector
    front = om.MVector.kZeroVector  # @UnusedVariable
    right = om.MVector.kZeroVector  # @UnusedVariable

    if sceneUp == 'y':
        sceneFront = 'z'
        sceneRight = 'x'  # @UnusedVariable
        up = om.MVector.kYaxisVector
        front = om.MVector.kZaxisVector  # @UnusedVariable
        right = om.MVector.kXaxisVector  # @UnusedVariable
    elif sceneUp == 'z':
        sceneFront = '-y'
        sceneRight = 'x'  # @UnusedVariable
        up = om.MVector.kZaxisVector
        front = om.MVector.kYnegAxisVector  # @UnusedVariable
        right = om.MVector.kXaxisVector  # @UnusedVariable
    else:
        raise RuntimeError('[getJointParentAim] Unexpected upAxis value: {0}'.format(sceneUp))

    if cmds.objExists(joint) and (cmds.objectType(joint, isAType='joint') or mixed is True):
        jointParent = ''
        jointPos = cmds.xform(joint, q=True, ws=True, t=True)
        parentAim = [.0, .0, .0]

        if mixed:
            # Si squelette mixte, on prend le père qu'il soit "transform" ou "joint"
            # SAUF si le joint est déjà root du squelette
            #
            res = cmds.listRelatives(joint, p=True, pa=True) or []
            if getSkeletonRoot(joint, 1) == joint:
                del res[:]
        else:
            # Sinon uniquement les joints
            #
            res = cmds.listRelatives(joint, p=True, pa=True, type='joint') or []

        if len(res):
            jointParent = res[0]

        if jointParent != '':
            parentPos = cmds.xform(jointParent, q=True, ws=True, t=True)
            parentAim[0] = jointPos[0] - parentPos[0]
            parentAim[1] = jointPos[1] - parentPos[1]
            parentAim[2] = jointPos[2] - parentPos[2]
        else:
            cmds.warning('[getJointParentAim] {0} has no parent, assuming skeletons face "{1}" direction and using "{2}"'.format(joint, sceneFront, sceneUp))
            parentAim[0] = up.x
            parentAim[1] = up.y
            parentAim[2] = up.z

        parentAimVector = om.MVector(parentAim[0], parentAim[1], parentAim[2])

        if mathLib.equivalentTol(parentAimVector.length(), 0.0, axisTolerance):
            cmds.warning('[getJointParentAim] {0} is superposed on {1}, using next parent'.format(jointParent, joint))
            parentAimVector = getJointParentAim(jointParent, space, mixed)
        else:
            smks_core.src.python.maths.scalars.utils.normalize()

        if space == 1:
            jointWorldInverseMatrix = om.MMatrix(cmds.getAttr(joint + '.worldInverseMatrix'))
            parentAimVector *= jointWorldInverseMatrix
            smks_core.src.python.maths.scalars.utils.normalize()
        elif space == 2:
            parentWorldInverseMatrix = om.MMatrix(cmds.getAttr(jointParent + '.worldInverseMatrix'))
            parentAimVector *= parentWorldInverseMatrix
            smks_core.src.python.maths.scalars.utils.normalize()

    else:
        raise ValueError('[getJointParentAim] joint {0} does not exist'.format(joint))

    return parentAimVector


def doGetJointParentAim(space=1):  # local space by default
    """Cette procédure renvoie le vecteur aim pour le parent du joint sélectionné.
    Ceci dans l'espace spécifié par space = 0, world space, space = 1 local du joint"
    le paramètre mixed à 1 = squelettes mixtes gérés.
    """
    parentAim = om.MVector.kZeroVector

    sel = cmds.ls(sl=True, typ='joint') or []

    mixed = True  # squelette mixtes (avec transforms intercalés)

    if len(sel) > 0:
        joint = sel[0]

        parentAim = getJointParentAim(joint, space, mixed)
    else:
        raise ValueError('[doGetJointParentAim] You must select a joint to call doGetJointParentAim on')

    return parentAim


def getJointAim(joint, refChild, space, mixed):
    """Cette proc�dure renvoie le vecteur aim pour le joint donné,
    ceci dans l'espace spécifié par space : 0 = "world", 1 = "repère local du joint"
    le paramètre "mixed" indique s'il faut accepter ou non les tranforms intercalés dans le squelette
    0 = squelettes uniquement composés de "joint"
    1 = squelettes mixtes
    :param joint unicode: le node de type joint.
    :param refChild unicode: le fils visé, argument optionnel.
    :param space int: le referentiel du vecteur.
    :param mixed boolean: si true alors l'exploration traverse les nodes non joints.
    :rtyp MVector: le vecteur aim.
    """
    axisTolerance = cmds.tolerance(query=True, linear=True)

    jointAim = getJointParentAim(joint, space, mixed)

    childDirection = [.0, .0, .0]
    if not cmds.objExists(refChild) or (not cmds.objectType(refChild, isAType='joint') and not cmds.objectType(refChild, isAType='transform')):  # we use child's barycenter to determine the main direction
        jointAim = getJointMainDirection(joint, mixed, space)
    else:
        jointPos = cmds.xform(joint, q=True, ws=True, t=True)
        childPos = cmds.xform(refChild, q=True, ws=True, t=True)
        childDirection[0] = childPos[0] - jointPos[0]
        childDirection[1] = childPos[1] - jointPos[1]
        childDirection[2] = childPos[2] - jointPos[2]
        jointAim = om.MVector(childDirection[0], childDirection[1], childDirection[2])

        if mathLib.equivalentTol(jointAim.length(), 0.0, axisTolerance):
            cmds.warning('[getJointAim] Given reference child {0} is superposed on joint {1}, using next child'.format(refChild, joint))
            refChild = getJointMainChild(refChild, mixed)
            if refChild == '':
                cmds.warning('[getJointAim] Unable to find suitable child and can not compute Aim vector')
                jointAim = om.MVector.kZeroVector
            else:
                childPos = cmds.xform(refChild, q=True, ws=True, t=True)
                childDirection[0] = childPos[0] - jointPos[0]
                childDirection[1] = childPos[1] - jointPos[1]
                childDirection[2] = childPos[2] - jointPos[2]
                jointAim = om.MVector(childDirection[0], childDirection[1], childDirection[2])

        jointAim = smks_core.src.python.maths.scalars.utils.normalize()

        if space == 1:  # local space
            jointWorldInverseMatrix = om.MMatrix(cmds.getAttr(joint + '.worldInverseMatrix'))
            jointAim *= jointWorldInverseMatrix

    return jointAim


def doGetJointAim(space=1):  # local space by default
    """Cette procédure renvoie le vecteur aim pour le joint sélectionné.
    Ceci dans l'espace spécifié par space = 0, world space, space = 1 local du joint"
    le paramètre mixed à 1 = squelettes mixtes gérés.
    """
    jointAim = om.MVector.kZeroVector

    sel = cmds.ls(sl=True, typ='joint') or []

    mixed = True  # squelette mixtes (avec transforms intercalés)

    if len(sel) > 0:
        joint = sel[0]
        refChild = ''
        if len(sel) > 1:
            refChild = sel[1]

        jointAim = getJointAim(joint, refChild, space, mixed)
    else:
        raise ValueError('[doGetJointAim] You must select a joint to call doGetJointAim on')

    return jointAim


def getJointUp(joint, jointLocalAim, space, mixed):
    """Cette procédure renvoie le Up d'un joint en fonction du Aim fourni.
    Le paramètre mode change la procédure de détermination des axes :
    Ceci dans l'espace spécifié par space : 0 = "world", 1 = "repère local du joint"
    Le paramètre mixed indique s'il faut accepter ou non les tranforms intercalés dans le squelette
    0 = squelettes uniquement composés de "joint", 1 = squelettes mixtes.
    :param joint unicode: le joint.
    :param jointLocalAim MVector: la direction du joint, son "aim".
    :param space int: le référentiel utilisé.
    :param mixed int: détermine si l'exploration traverse les nodes de type non joints.
    :rtyp: MVector: le vecteur Up.
    """
    axisTolerance = cmds.tolerance(q=True, linear=True)

    jointUp = om.MVector.kZeroVector

    if cmds.objExists(joint) and (cmds.objectType(joint, isAType='joint') or mixed):
        sceneUp = cmds.upAxis(query=True, ax=True)
        sceneFront = ''
        sceneRight = ''  # @UnusedVariable

        up = om.MVector.kZeroVector  # @UnusedVariable
        front = om.MVector.kZeroVector  # @UnusedVariable
        right = om.MVector.kZeroVector  # @UnusedVariable

        if sceneUp == 'y':
            sceneFront = 'z'
            sceneRight = 'x'  # @UnusedVariable
            up = om.MVector.kYaxisVector  # @UnusedVariable
            front = om.MVector.kZaxisVector  # @UnusedVariable
            right = om.MVector.kXaxisVector  # @UnusedVariable
        elif sceneUp == 'z':
            sceneFront = '-y'
            sceneRight = 'x'  # @UnusedVariable
            up = om.MVector.kZaxisVector  # @UnusedVariable
            front = om.MVector.kYnegAxisVector  # @UnusedVariable
            right = om.MVector.kXaxisVector  # @UnusedVariable
        else:
            raise RuntimeError('[getJointUp] Unexpected upAxis value: {0}'.format(sceneUp))

        jointWorldMatrix = om.MMatrix(cmds.getAttr(joint + '.worldMatrix'))
        jointWorldInverseMatrix = om.MMatrix(cmds.getAttr(joint + '.worldInverseMatrix'))

        jointWorldAim = smks_core.src.python.maths.scalars.utils.normalize()
        # print 'jointWorldAim:', jointWorldAim
        parentWorldAim = smks_core.src.python.maths.scalars.utils.normalize()  # Get the joint parent in world space
        # print 'parentWorldAim:', parentWorldAim
        jointWorldUp = smks_core.src.python.maths.scalars.utils.normalize()
        # print 'jointWorldUp:', jointWorldUp, 'length:', jointWorldUp.length()

        if mathLib.equivalentTol(jointWorldUp.length(), 0.0, axisTolerance):
            cmds.warning('[getJointUp] Unable to determine up vector for joint {0}, assuming skeletons face {1} direction and using {2}'.format(joint, sceneFront, sceneRight))
            jointWorldUp = right

        if space == 0:
            jointUp = jointWorldUp
        elif space == 1:
            jointUp = smks_core.src.python.maths.scalars.utils.normalize()
        else:
            raise ValueError('[getJointUp] Invalid space parameter')
    else:
        raise ValueError('[getJointUp] joint {0} does not exist'.format(joint))

    return jointUp


def doGetJointUp(space=1):  # local space by default
    """Cette procédure renvoie le vecteur up pour le joint sélectionné.
    Ceci dans l'espace spécifié par space = 0, world space, space = 1 local du joint"
    le paramètre mixed à 1 = squelettes mixtes gérés.
    """
    jointUp = om.MVector.kZeroVector

    sel = cmds.ls(sl=True, typ='joint') or []

    mixed = True  # squelette mixtes (avec transforms intercalés)

    if len(sel) > 0:
        joint = sel[0]
        refChild = ''
        if len(sel) > 1:
            refChild = sel[1]

        jointAim = getJointAim(joint, refChild, 1, mixed)
        jointUp = getJointUp(joint, jointAim, space, mixed)
    else:
        raise ValueError('[doGetJointUp] You must select a joint to call doGetJointUp on')

    return jointUp


def getJointAxis(joint, refChild, space, mixed):
    """Cette procédure renvoie un tableau de 2 vecteurs (aim et up dans cet ordre) pour le joint donné.
    Le paramètre mode change la procédure de détermination des axes :
    Ceci dans l'espace spécifié par space : 0 = "world", 1 = "repère local du joint"
    Le paramètre mixed indique s'il faut accepter ou non les tranforms intercalés dans le squelette
    0 = squelettes uniquement composés de "joint", 1 = squelettes mixtes.
    :param joint unicode: le joint.
    :param refChild string: le fils à spécifié si possible.
    :param space int: le référentiel utilisé.
    :param mixed boolean: détermine si l'exploration traverse les nodes de type non joints.
    :rtyp MVector[]: les vecteur Aim etUp ainsi calculés.
    """
    jointAxis = []
    if cmds.objExists(joint) and (cmds.objectType(joint, isAType='joint') or mixed is True):
        jointLocalAim = om.MVector.kZeroVector
        jointLocalUp = om.MVector.kZeroVector
        jointAim = om.MVector.kZeroVector
        jointUp = om.MVector.kZeroVector

        jointWorldMatrix = om.MMatrix(cmds.getAttr(joint + '.worldMatrix'))

        jointLocalAim = getJointAim(joint, refChild, 1, mixed)
        jointLocalUp = getJointUp(joint, jointLocalAim, 1, mixed)

        if space == 0:
            jointAim = smks_core.src.python.maths.scalars.utils.normalize()
            jointUp = smks_core.src.python.maths.scalars.utils.normalize()
        elif space == 1:
            jointAim = smks_core.src.python.maths.scalars.utils.normalize()
            jointUp = smks_core.src.python.maths.scalars.utils.normalize()
        else:
            raise ValueError('[getJointAxis] Invalid space parameter')

        jointAxis.append(jointAim)
        jointAxis.append(smks_core.src.python.maths.scalars.utils.normalize())
    else:
        raise ValueError('[getJointAxis] joint {0} does not exist'.format(joint))

    return jointAxis


def readAimUpAxis(node):
    """Cette procédure lit et retourne les vecteurs aim et up d'un joint sous leur forme calculée
    :param node unicode: le node à interroger
    :rtyp MVector: the aim and up axis
    """
    axisTolerance = cmds.tolerance(q=True, linear=True)

    aimAndUp = []

    mixed = 1
    space = 1  # @UnusedVariable

    aim = om.MVector.kZeroVector
    up = om.MVector.kZeroVector

    if cmds.attributeQuery('aim', n=node, exists=True):
        aim = om.MVector(cmds.getAttr(node + '.aim')[0])
    if cmds.attributeQuery('up', n=node, exists=True):
        up = om.MVector(cmds.getAttr(node + '.up')[0])

    aimAndUp.extend([aim, up])

    if aim.length() < axisTolerance or up.length() < axisTolerance:
        cmds.warning('[readAimUpAxis] No stored Aim and Up for object {0}'.format(node))
        try:
            aimAndUp = storeJointAxis(node, '', mixed)
            print ('// Aim and Up computed and stored: {0} {1} //'.format(aimAndUp[0], aimAndUp[1]))
        except:
            raise

    return aimAndUp


def writeJointAxis(joint, aim, up):
    """Cette procédure enregistre les joint axis dans les attributs du joint
    @param aim MVector: le vecteur aim à enregistrer.
    @param up MVector: le vecteur up à enregistrer.
    @rtyp boolean: True si l'ajout d'attributs s'est effectivement déroulé.
    """
    success = createJointAxisAttributes(joint)

    if cmds.getAttr(joint + '.aim', se=True):
        try:
            cmds.setAttr(joint + '.aim', aim.x, aim.y, aim.z, type='double3')
            success *= True
        except:
            cmds.warning('[writeJointAxis] Attribute Aim for {0} cannot be set'.format(joint))
            success *= False

    if cmds.getAttr(joint + '.up', se=True):
        try:
            cmds.setAttr(joint + '.up', up.x, up.y, up.z, type='double3')
            success *= True
        except:
            cmds.warning('[writeJointAxis] Attribute Up for {0} cannot be set'.format(joint))
            success *= False

    return success


def storeJointAxis(joint, refChild, mixed, aimAndUp=None):
    """Cette procédure enregistre les joint axis dans les attributs du joint.
    (aim passé dans aimAndUp[0] et up dans aimAndUp[1])
    Les recalcule si on ne les fournit pas, et dans le cas d'un succès leur valeur sera dans aimAndup.
    """
    space = 1  # On stocke toujours en interne en local
    tol = cmds.tolerance(query=True, linear=True)

    if not dagLib.isDagNode(joint):
        cmds.warning('[storeJointAxis] joint {0} does not exist or is not a dag node'.format(joint))
        return False

    if refChild != '' and not dagLib.isDagNode(refChild):
        refChild = ''
        cmds.warning('[storeJointAxis] {0} does not exist or is not a dag node'.format(refChild))

    aim = om.MVector.kZeroVector
    up = om.MVector.kZeroVector

    if isinstance(aimAndUp, (list, tuple)):
        if len(aimAndUp) >= 1 and isinstance(aimAndUp[0], om.MVector):
            aim = aimAndUp[0]
        if len(aimAndUp) > 1 and isinstance(aimAndUp[1], om.MVector):
            up = aimAndUp[1]
    else:
        aimAndUp = [aim, up]

    if aim.length() < tol:
        aimAndUp = getJointAxis(joint, refChild, space, mixed)
        aim = aimAndUp[0]
        up = aimAndUp[1]
    elif up.length() < tol:
        aimAndUp[1] = getJointUp(joint, aim, space, mixed)
        up = aimAndUp[1]

    aimAndUp[0] = smks_core.src.python.maths.scalars.utils.normalize()
    aimAndUp[1] = smks_core.src.python.maths.scalars.utils.normalize()

    success = writeJointAxis(joint, aim, up)

    return success


def doGetJointAxis(space=1):
    """Cette procédure renvoie un tableau de 2 vecteurs (aim et up dans cet ordre) pour le joint sélectionné.
    Le paramètre mode change la procédure de détermination des axes :
    Ceci dans l'espace spécifié par space à 1 = "repère local du joint"
    Le paramètre mixed est à 1 les squelettes mixtes sont gérés.
    :param space: le referentiel, 0: world space, 1: local space
    :rtyp MVector[]: aim and up MVector
    """
    jointAxis = []
    mixed = True  # squelette mixtes (avec transforms intercalés)

    sel = cmds.ls(sl=True, typ='joint') or []
    if len(sel):
        joint = sel[0]
        mainChild = ''
        if len(sel) > 1:
            mainChild = sel[1]
        jointAxis = getJointAxis(joint, mainChild, space, mixed)
    else:
        raise ValueError('[doGetJointAxis] You must select at least a joint to call doGetJointAxis on')

    return jointAxis


def doStoreJointAxis():
    """Cette procédure enregistre les joint axis dans les attributs du joint sélectionné.
    """
    success = False
    sel = cmds.ls(sl=True, typ='joint') or []

    mixed = True  # squelette mixtes (avec transforms intercalés)

    if len(sel) >= 1:
        joint = sel[0]
        mainChild = ''
        if len(sel) > 1:
            mainChild = sel[1]

        success = storeJointAxis(joint, mainChild, mixed, aimAndUp=None)
    else:
        raise ValueError('[v] You must select at least a joint to call doStoreJointAxis on')

    return success


def storeJointsArrayAxis(joints, mixed):
    """Cette procédure enregistre les tableaux "aim" et "up" correspondant au tableau des joints à traiter.
    :param joints unicode[]: le tableau des joints.
    :param mixed boolean: détermine si l'exploration traverse les nodes de type non joints.
    :rtyp int: le nombre de joints effectivement updatés.
    """
    jointSuccess = 0
    aimAndUp = None
    if isinstance(joints, (list, tuple)):
        for joint in joints:
            try:
                storeJointAxis(joint, '', mixed, aimAndUp)
                jointSuccess += 1
            except:
                pass

    return jointSuccess


def storeSkeletonAxis(rootJoint, mixed):
    """Cette procédure enregistre les vecteurs aim et up d'un squelette donné par son root.
    Le paramètre mixed paut prendre deux valeurs :
    1 : permet de traiter les hiérarchies mixtes joint / transforms
    0 : ne traite que les squelettes purement constitués de "joint".
    :param rootJoint unicode: le root du squelette.
    :param mixed boolean: détermine si l'exploration traverse les nodes de type non joints.
    :rtyp int: le nombre de joints effectivement updatés.
    """
    nbSuccess = 0
    jointList = []
    if cmds.objExists(rootJoint):
        jointList = getSkeletonBranch(rootJoint, mixed)

    if len(jointList):
        nbSuccess = storeJointsArrayAxis(jointList, mixed)
    else:
        raise RuntimeError('[storeSkeletonAxis] {0} is not a skeleton root'.format(rootJoint))

    return nbSuccess


def doStoreSkeletonAxis():
    """Cette procédure enregistre les vecteurs aim et up d'un squelette donné par son root, Version interactive.
    :rtyp int: le nombre de joints effectivement updatés.
    """
    nbSuccess = 0

    mixed = True  # squelette mixtes (avec transforms intercalés)

    sel = cmds.ls(sl=True, typ='joint') or []
    rootsList = []

    if len(sel):
        for node in sel:
            root = getSkeletonRoot(node, mixed)
            if root not in rootsList:
                rootsList.append(root)

        for root in rootsList:
            nbSuccess += storeSkeletonAxis(root, mixed)
    else:
        raise ValueError('[doStoreSkeletonAxis] You must select at least a joint to call doStoreSkeletonAxis on')

    return nbSuccess


def getNodeBaseAimUpMatrix(dagNode):
    """
    """
    matrix = om.MMatrix.kIdentity

    if cmds.objExists(dagNode) and dagLib.isDagNode(dagNode):
        aimUp = readAimUpAxis(dagNode)
        u = smks_core.src.python.maths.scalars.utils.normalize()
        v = smks_core.src.python.maths.scalars.utils.normalize()
        n = smks_core.src.python.maths.scalars.utils.normalize()
        v = smks_core.src.python.maths.scalars.utils.normalize()
        u = smks_core.src.python.maths.scalars.utils.normalize()
        origin = om.MVector.kZeroVector
        matrix = matrixLib.changeBasisMatrix44(origin, u, v, n)

    return matrix


def extractJointMorphoValues(joint, parent):
    """Cette procédure extrait le vecteur des translations (dans le repère Aim et Up de parent
    """
    result = om.MPoint.kOrigin

    if cmds.objExists(joint) and cmds.objectType(joint, isAType='joint'):
        if parent == '':
            res = cmds.listRelatives(joint, p=True, pa=True, typ=('joint', 'transform')) or []
            if len(res) > 0:
                parent = res[0]

        if parent != '':
            parentAimUp = readAimUpAxis(parent)
            parentAim = parentAimUp[0]
            parentUp = parentAimUp[1]

            parentAim = smks_core.src.python.maths.scalars.utils.normalize()
            parentT = smks_core.src.python.maths.scalars.utils.normalize()
            parentUp = smks_core.src.python.maths.scalars.utils.normalize()

            parentInverseMatrix = om.MMatrix(cmds.getAttr(parent + '.worldInverseMatrix'))
            jointWorldTranslate = om.MPoint(cmds.xform(joint, q=True, ws=True, t=True))
            jointTranslate = jointWorldTranslate * parentInverseMatrix

            orig = om.MVector.kZeroVector
            bMatrix = matrixLib.changeBasisMatrix44(orig, parentAim, parentUp, parentT)

            result = jointTranslate * bMatrix.inverse()
        else:
            result = om.MPoint(cmds.xform(joint, q=True, os=True, t=True))
    else:
        raise ValueError('[extractJointMorphoValues] {0} does not exist or is not a joint'.format(joint))

    return result


def extractJointRotation(joint, parent):
    """Cette procédure extrait les rotations (dans le repère Aim et Up de parent)
    """
    rotateOrders = {0: om.MTransformationMatrix.kXYZ, 1: om.MTransformationMatrix.kYZX,
                    2: om.MTransformationMatrix.kZXY, 3: om.MTransformationMatrix.kXZY,
                    4: om.MTransformationMatrix.kYXZ, 5: om.MTransformationMatrix.kZYX}

    rotation = om.MEulerRotation.kIdentity

    if cmds.objExists(joint) and cmds.objectType(joint, isAType='joint'):
        if parent == '':
            res = cmds.listRelatives(joint, p=True, pa=True, typ=('joint', 'transform')) or []
            if len(res) > 0:
                parent = res[0]

        jointMatrix = om.MMatrix(cmds.getAttr(joint + '.worldMatrix'))
        jointTransformationMatrix = om.MTransformationMatrix(jointMatrix)
        jointRotateMatrix = jointTransformationMatrix.asRotateMatrix()

        if parent != '':
            parentAimUp = readAimUpAxis(parent)
            parentAim = parentAimUp[0]
            parentUp = parentAimUp[1]

            parentAim = smks_core.src.python.maths.scalars.utils.normalize()
            parentT = smks_core.src.python.maths.scalars.utils.normalize()
            parentUp = smks_core.src.python.maths.scalars.utils.normalize()

            orig = om.MVector.kZeroVector
            baseMatrix = matrixLib.changeBasisMatrix44(orig, parentAim, parentUp, parentT)

            parentInverseMatrix = om.MMatrix(cmds.getAttr(parent + '.worldInverseMatrix'))
            parentinverseTransformationMatrix = om.MTransformationMatrix(parentInverseMatrix)
            parentinverseRotateMatrix = parentinverseTransformationMatrix.asRotateMatrix()

            jointRotateMatrix *= parentinverseRotateMatrix

            jointAimUpRotateMatrix = jointRotateMatrix * baseMatrix.inverse()
            jointAimUpTransformationMatrix = om.MTransformationMatrix(jointAimUpRotateMatrix)
            jointAimUpTransformationMatrix.reorderRotation(om.MTransformationMatrix.kXYZ)
            rotation = jointAimUpTransformationMatrix.rotation()

        else:
            jointRotateMatrix = om.MTransformationMatrix(om.MMatrix(cmds.getAttr(joint + '.matrix'))).asRotateMatrix()
            jointRotateMatrix.reorderRotation(rotateOrders[cmds.getAttr(joint + '.rotateOrder')])
            rotation = jointRotateMatrix.rotation()
    else:
        raise ValueError('[extractJointRotation] {0} does not exist or is not a joint'.format(joint))

    return rotation


def mirrorJoint(node, symetric, axis=om.MVector.kXaxisVector, origin=om.MVector.kZeroVector, verbose=False):
    """Procedure permettant de faire le mirroir d'un joint sur un autre joint existant
    :param node:
    :param symetric:
    :param axis:
    :param origin:
    :param verbose:
    """
    success = True

    # Connaissant l'axe de symmétrie (la normale au plan de symmétrie,
    # sachant qu'on transforme de +vector vers -vector, cas le plus courant
    # axis = (1.0, 0.0, 0.0)
    # Determine si le joint est le sommet d'une branche latérale
    #

    axis = smks_core.src.python.maths.scalars.utils.normalize()

    isTopOfBranch = False
    nodeParent = ''
    symetricParent = ''

    res = cmds.listRelatives(node, p=True, pa=True, typ='joint') or []
    if len(res) > 0:
        nodeParent = res[0]

    res = cmds.listRelatives(symetric, p=True, pa=True, typ='joint') or []
    if len(res) > 0:
        symetricParent = res[0]

    if nodeParent != '' and symetricParent != '':
        if nodeParent == symetricParent:
            isTopOfBranch = True
    elif nodeParent == '' and symetricParent == '':
        isTopOfBranch = True

    # Méthode globale
    # On mirror les translations
    #

    nodeWorld = om.MMatrix(cmds.getAttr(node + '.worldMatrix'))

    mMirrorMat = matrixLib.symmetryMatrix(axis, origin)

    mSymWorld = nodeWorld * mMirrorMat

    # On passe la matric en local pour extraire les transforms
    #
    mSymPIMat = om.MMatrix(cmds.getAttr(symetric + '.parentInverseMatrix'))
    mSymLocal = mSymWorld * mSymPIMat
    # On récupère la translation
    #
    symTranslate = om.MTransformationMatrix(mSymLocal).translation(om.MSpace.kTransform)
    # on récupère le rotate Order
    #
    rotateOrder = cmds.getAttr(node + '.rotateOrder')
    # On récupère le joint orient
    #
    # On veut un rotate identique à la source
    # Restriction : on suppose les rotateAxis à 0, 0, 0
    nodeRotate = cmds.getAttr(node + '.rotate')[0]
    # rotateAxis = [0.0, 0.0, 0.0]
    nodeJointOrient = cmds.getAttr(node + '.jointOrient')[0]

    symRotate = nodeRotate
    symJointOrient = nodeJointOrient

    # Si on est en top of branch on fait un 180 autour de l'axe $axis (en global)
    #
    if isTopOfBranch:
        if verbose:
            print(node + ' is root of a lateral branch')

        # On récupère la matrice de rotation uniquement rotate sans symétrie
        #
        mSymRotWorld = om.MTransformationMatrix(nodeWorld).asRotateMatrix()
        normAxis = smks_core.src.python.maths.scalars.utils.normalize()

        Q = om.MQuaternion(math.radians(180.0), normAxis)
        mRotateMat = Q.asMatrix()

        mSymRotWorld = mSymRotWorld * mRotateMat

        # Et on refait le passage en local
        #
        mSymLocal = mSymRotWorld * mSymPIMat

        # Enfin on récupère le joint Orient
        # ROT = [RO] * [R] * [JO]
        # [RO] considere comme identity
        #
        R = om.MEulerRotation(nodeRotate[0], nodeRotate[1], nodeRotate[2], rotateOrder).asMatrix()

        JO = mSymLocal * R.inverse()
        jointOrient = om.MTransformationMatrix(JO).rotation()
        symJointOrient = [math.degrees(jointOrient.x), math.degrees(jointOrient.y), math.degrees(jointOrient.z)]

    try:
        if cmds.getAttr(symetric + '.rotateOrder', se=True):
            cmds.setAttr(symetric + '.rotateOrder', rotateOrder)
        if cmds.getAttr(symetric + '.translate', se=True):
            cmds.setAttr(symetric + '.translate', symTranslate.x, symTranslate.y, symTranslate.z, type='double3')
        if cmds.getAttr(symetric + '.rotate', se=True):
            cmds.setAttr(symetric + '.rotate', symRotate[0], symRotate[1], symRotate[2], type='double3')
        if cmds.getAttr(symetric + '.jointOrient', se=True):
            cmds.setAttr(symetric + '.jointOrient', symJointOrient[0], symJointOrient[1], symJointOrient[2], type='double3')
    except:
        raise
        success = False

    return success


def createBindPreMatrix(skinCluster, verbose=False):
    """
    Create a group with all the duplicated influences connected to the bindPreMatrix[i] of the skinCluster
    Support only joints as influences for the moment
    :param skinCluster: The skinCluster to make local
    :return: The bindPreMatrix group
    """
    bpmGrp = ''
    if cmds.objExists(skinCluster) and cmds.objectType(skinCluster, isType='skinCluster'):
        influences = cmds.skinCluster(skinCluster, query=True, influence=True) or []
        if influences:
            bpmGrp = cmds.createNode('transform', name=(skinCluster + 'BindPreMatrix'))
            cmds.hide(bpmGrp)
            for influence in influences:
                if verbose:
                    print 'Influence:', influence
                skCx = cmds.listConnections('{0}.worldMatrix'.format(influence), s=False, d=True, type='skinCluster', p=True) or []
                if skCx:
                    skPlug = ''
                    for plug in skCx:
                        node = attributeLib.nodeFromPlug(plug)
                        if node == skinCluster:
                            skPlug = plug
                            break

                    if skPlug:
                        index = attributeLib.attributeIndexFromPlug(skPlug, 'matrix')
                        if verbose:
                            print 'Plug:', plug, 'index:', index
                        transformations = dagLib.getTransformations(influence, space='world')
                        np = nameLib.NameParser(influence)
                        prefix = np.getNamePrefix()
                        bpmName = influence.replace(prefix, 'bpm')
                        bpm = cmds.createNode('joint', name=bpmName, p=bpmGrp)
                        dagLib.setTransformations(bpm, transformations)
                        rotateToJointOrient(bpm)
                        cmds.connectAttr('{0}.worldInverseMatrix'.format(bpm), '{0}.bindPreMatrix[{1}]'.format(skinCluster, index), force=True)
                        attributeLib.lockAllAttributes(bpm)

    return bpmGrp


def getFirstNonOverlapParent(joint, mixed=False):
    """
    Retreive the first parent joint in a hierarchy that is not supperposed with the current child
    :param joint unicode: The joint.
    :rtyp unicode: Parent joint.
    """
    nonOverlapParent = ''
    axisTolerance = cmds.tolerance(query=True, linear=True)

    if cmds.objExists(joint) and (cmds.objectType(joint, isAType='joint') or mixed is True):
        jointParent = ''
        jointPos = cmds.xform(joint, q=True, ws=True, t=True)

        if mixed:
            # Si squelette mixte, on prend le père qu'il soit "transform" ou "joint"
            # SAUF si le joint est déjà root du squelette
            #
            res = cmds.listRelatives(joint, p=True, pa=True) or []
            if getSkeletonRoot(joint, 1) == joint:
                del res[:]
        else:
            # Sinon uniquement les joints
            #
            res = cmds.listRelatives(joint, p=True, pa=True, type='joint') or []

        if len(res):
            jointParent = res[0]

        if jointParent != '':
            parentPos = cmds.xform(jointParent, q=True, ws=True, t=True)
            parentAim = [jointPos[0] - parentPos[0], jointPos[1] - parentPos[1], jointPos[2] - parentPos[2]]
            parentAimVector = om.MVector(parentAim[0], parentAim[1], parentAim[2])
            if mathLib.equivalentTol(parentAimVector.length(), 0.0, axisTolerance):
                cmds.warning('[getFirstNonOverlapParent] {0} is superposed on {1}, using next parent'.format(jointParent, joint))
                nonOverlapParent = getFirstNonOverlapParent(jointParent, mixed)
            else:
                nonOverlapParent = jointParent
    else:
        raise ValueError('[getFirstNonOverlapParent] joint {0} does not exist'.format(joint))

    return nonOverlapParent


def getJointSiblings(joint, mixed=True):
    """
    Get all the sibling of a joint
    :param joint: The joint
    :param mixed: If the skeleton is a mixed of joint and transform and we can traverse the transform
    """
    siblings = []
    if cmds.objExists(joint) and (cmds.objectType(joint, isAType='joint') or mixed is True):
        jointParent = getJointParent(joint, mixed)
        if jointParent:
            children = getJointChildren(jointParent, mixed)
            for child in children:
                if child != joint:
                    siblings.append(child)

    return siblings


def getJointChildren(joint, mixed=True):
    """
    Get all the children of a joint
    :param joint unicode: The joint.
    :param mixed boolean: If True non joint nodes are traversed.
    :rtyp unicode: The children of the joint.
    """
    children = []
    if cmds.objExists(joint) and (cmds.objectType(joint, isAType='joint') or mixed is True):
        jointChildren = cmds.listRelatives(joint, c=True, pa=True, typ=('joint', 'transform')) or []
        if jointChildren:
            for child in jointChildren:
                if cmds.objectType(child, isAType='joint'):
                    children.append(child)
                elif cmds.objectType(child, isAType='transform') and mixed is True:
                    children.extend(getJointChildren(child, mixed))

    return children


def getJointParent(joint, mixed=True):
    """
    Get all the parent of a joint
    :param joint unicode: The joint.
    :param mixed boolean: If True non joint nodes are traversed.
    :rtyp unicode: The parent of the joint.
    """
    parent = ''
    if cmds.objExists(joint) and (cmds.objectType(joint, isAType='joint') or mixed is True):
        jointParents = cmds.listRelatives(joint, p=True, pa=True, typ=('joint', 'transform')) or []
        if jointParents:
            if cmds.objectType(jointParents[0], isAType='joint'):
                    parent = jointParents[0]
            elif cmds.objectType(jointParents[0], isAType='transform') and mixed is True:
                parent = getJointParent(jointParents[0], mixed)

    return parent


















