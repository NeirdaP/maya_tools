# -*- coding: utf-8 -*-
'''
Created on 23 juil. 2014

@author: ogeorges
'''
import maya.cmds as cmds

__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2014 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"


class ObjectType(object):
    '''
    Class used to handle the rig obj's types
    '''
    def __init__(self, obj):
        '''
        Constructor
        '''
        self.obj = ''
        self.mayaNodeType = ''
        self.rigNodeType = ''
        if cmds.objExists(obj):
            self.obj = obj
            self.update()
        else:
            raise ValueError('[__init__] The supplied object {0} does not exist'.format(obj))

    def update(self):
        '''
        update the class attribute values
        '''
        if cmds.objExists(self.obj):
            self.mayaNodeType = cmds.nodeType(self.obj)
            if cmds.attributeQuery('nodeType', n=self.obj, exists=True):
                self.rigNodeType = cmds.getAttr('{0}.nodeType'.format(self.obj))
        else:
            raise ValueError('[__init__] The supplied object {0} no more exist'.format(self.obj))

    def setRigNodeType(self, rigNodeType, lockIt=False):
        '''
        Method to set the rig obj type
        '''
        success = False
        if cmds.objExists(self.obj):
            if isinstance(rigNodeType, str):
                if not cmds.attributeQuery('nodeType', n=self.obj, exists=True):  # If the attribute is not present
                    try:
                        cmds.addAttr(self.obj, ln='nodeType', dt='string')
                        cmds.setAttr('{0}.nodeType'.format(self.obj), rigNodeType, type='string')
                        self.rigNodeType = rigNodeType
                        if lockIt and (not cmds.referenceQuery(self.obj, isNodeReferenced=True) and not cmds.lockNode(self.obj, query=True)[0]):  # an attribute created on a referenced object can't be locked
                            cmds.setAttr('{0}.nodeType'.format(self.obj), lock=True)
                        success = True
                    except:
                        raise
                else:
                    isLocked = cmds.getAttr('{0}.nodeType'.format(self.obj), lock=True)
                    if isLocked and (not cmds.referenceQuery(self.obj, isNodeReferenced=True) and not cmds.lockNode(self.obj, query=True)[0]):  # an attribute created on a referenced object can't be or unlocked
                        try:
                            cmds.setAttr('{0}.nodeType'.format(self.obj), lock=False)
                            cmds.setAttr('{0}.nodeType'.format(self.obj), rigNodeType, type='string')
                            self.rigNodeType = rigNodeType
                            if lockIt:
                                cmds.setAttr('{0}.nodeType'.format(self.obj), lock=True)
                            success = True
                        except:
                            raise
                    elif not isLocked:
                        try:
                            cmds.setAttr('{0}.nodeType'.format(self.obj), rigNodeType, type='string')
                            self.rigNodeType = rigNodeType
                            if lockIt and (not cmds.referenceQuery(self.obj, isNodeReferenced=True) and not cmds.lockNode(self.obj, query=True)[0]):
                                cmds.setAttr('{0}.nodeType'.format(self.obj), lock=True)
                            success = True
                        except:
                            raise
        else:
            raise RuntimeError('[setRigNodeType] The object {0} does not exist'.format(self.obj))
        return success

    def getNodeType(self):
        """
        """
        if self.rigNodeType:
            return self.rigNodeType
        else:
            return self.mayaNodeType

    def getMayaNodeType(self):
        '''
        '''
        return self.mayaNodeType

    def getRigNodeType(self):
        '''
        '''
        return self.rigNodeType

    def isOfType(self, otherType):
        '''
        compare the current class type with otherType
        '''
        isOfType = False
        if self.rigNodeType == otherType:
            isOfType = True
        elif self.mayaNodeType == otherType:
            isOfType = True

        return isOfType
