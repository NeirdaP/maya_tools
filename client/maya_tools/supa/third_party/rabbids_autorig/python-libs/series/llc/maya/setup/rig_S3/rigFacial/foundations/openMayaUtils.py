'''
Created on 4 sept. 2014

@author: ogeorges
'''

import maya.OpenMaya as OpenMaya
import maya.cmds as cmds


def getMObject(dn):
    """
    Utility function to get the MObject associated to a DG node
    """
    if cmds.objExists(dn):
        # We create a selection
        sel = OpenMaya.MSelectionList()
        OpenMaya.MGlobal.getSelectionListByName(dn, sel)
        mo = OpenMaya.MObject()
        # We get the first element of the selection list
        sel.getDependNode(0, mo)
        # We return it
        return mo
    else:
        return None


def getMDagPath(nodeName):
    """Get a MDagPath from node name
    Utility function to get the MDagPath associated with a node
    :param nodeName: The name of the node whose MDagPath we want
    """
    if cmds.objExists(nodeName):
        # We create a selection
        #
        sel = OpenMaya.MSelectionList()
        OpenMaya.MGlobal.getSelectionListByName(nodeName, sel)
        dp = OpenMaya.MDagPath()
        # We get the first element of the selection list
        sel.getDagPath(0, dp)
        # We return it
        return dp
    else:
        return None


def pathFromMObject(node=OpenMaya.MObject.kNullObj, full=False):
    """update the control withe the last full path
    """
    path = ''
    if not node.isNull():
        dagNodeFn = OpenMaya.MFnDagNode(node)
        dagPath = OpenMaya.MDagPath()
        dagNodeFn.getPath(dagPath)
        if not full:
            path = dagPath.partialPathName()
        else:
            path = dagPath.fullPathName()

    return path


def getAttribute(node, attr):
    """Get an MObject representing an attribute from a maya node and an attribute
    :param unicode node: Maya node
    :param unicode attribute: Maya attribute
    :return: The MObject
    :rtyp: MObject
    """
    oAttribute = OpenMaya.MObject.kNullObj
    if cmds.objExists(node) and cmds.attributeQuery(attr, node=node, exists=True):
        oNode = getMObject(node)
        depFn = OpenMaya.MFnDependencyNode(oNode)
        oAttribute = depFn.attribute(attr)

    return oAttribute


def getMPlug(node, attribute):
    """Get a MPlug from a maya node and an attribute
    :param unicode node: Maya node
    :param unicode attribute: Maya attribute
    :return: The MPlug
    :rtyp: MPlug
    """
    plug = OpenMaya.MPlug()
    oNode = getMObject(node)
    oAttribute = getAttribute(node, attribute)
    if not oNode.isNull() and not oAttribute.isNull():
        plug = OpenMaya.MPlug(oNode, oAttribute)

    return plug






