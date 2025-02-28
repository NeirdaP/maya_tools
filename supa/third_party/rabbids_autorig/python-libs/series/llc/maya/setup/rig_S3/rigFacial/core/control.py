# -*- coding: utf-8 -*-
'''
Created on 21 juil. 2014

@author: ogeorges
'''
from collections import OrderedDict
import json
import math
import os.path

from uas.common.ui.qt_abstraction import QProgressBar

import maya.OpenMaya as openMaya  # @UnusedImport
import maya.api.OpenMaya as om
import maya.cmds as cmds
import maya.mel as mel

import smks_core.src.python.maths.scalars.utils
from ..foundations import nameLib, typeLib, mathLib, attributeLib, dagLib, riggingLib, animLib, dgLib, openMayaUtils, \
    matrixLib, skeletonLib, sortLib
from ..foundations.decorators import undoable
from series.llc.maya.setup.autorig.core import namespace


__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2014 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


class ControlTemplate(object):
    '''
    Class to handle the rig templates
    '''
    # Define the valids values of the control attribut
    # TODO: Set these values as module Globals?
    kTolerance = .0001
    isBuilt = True
    validBuildTypes = ['joint', 'transform']
    validLocations = ['none', 'left', 'right', 'middle']
    locationsColorIndexes = [0, 13, 6, 17]
    validInverseLocations = ['none', 'right', 'left', 'middle']
    validLocationsSuffixes = ['', '_L', '_R', '']
    validParentScaleStates = ['transform', 'joint']
    validRotateOrders = ['xyz', 'yzx', 'zxy', 'xzy', 'yxz', 'zyx']
    isMirrored = False
    validMirrorTypes = ['transform', 'joint', 'orientation', 'none']
    addToCtrlSet = True
    addToSkinSet = True
    iconTypes = ['shape', 'handle', 'locator', 'none']
    buildPoseNode = False
    validRootPrefixes = ['root', 'ro']
    validControlPrefixes = ['c', 'ctl', 'ctrl']
    validSkPrefixes = ['sk', 'j']

    def __init__(self, obj):
        '''
        Constructor create the default attributes or retreive them is the object has already been templated
        '''
        self.apiObject = None
        self.controlTemplate = obj
        self.isBuilt = ControlTemplate.isBuilt  # By default the nsTpl node will be built
        self.builtType = ControlTemplate.validBuildTypes[1]  # By default a transform is use as control
        self.location = ControlTemplate.validLocations[0]  # Middle location
        self.parentScale = ControlTemplate.validParentScaleStates[0]  # By default we don't want a compensate scale
        self.rotateOrder = ControlTemplate.validRotateOrders[0]  # By RotateOrder is xyz
        self.isMirrored = ControlTemplate.isMirrored  # By Default a tpl is not mirrored
        self.mirrorType = ControlTemplate.validMirrorTypes[0]  # By default a mirror control's behaviour is like an fk joint
        self.rootPrefix = ControlTemplate.validRootPrefixes[0]
        self.controlPrefix = ControlTemplate.validControlPrefixes[0]
        self.skPrefix = ControlTemplate.validSkPrefixes[0]
        self.baseName = ''
        self.index = 0
        self.addToCtrlSet = ControlTemplate.addToCtrlSet  # By default a node is add to the control set
        self.addToSkinSet = ControlTemplate.addToSkinSet  # By default a node is add to the skinning set
        self.iconType = ControlTemplate.iconTypes[0]  # By default the shape under the nsTpl node will be used, if there is no shape available, the handle will be displayed
        self.buildPoseNode = ControlTemplate.buildPoseNode  # by default the pose node is not built
        if cmds.objExists(obj):
            objType = typeLib.ObjectType(obj)
            if not objType.isOfType('controlTemplate'):  # test if this object has already been templated
                self.createControlTemplateAttributes()
            else:  # we supposed that this object is a nsTpl or a control, we retreive all the necessary informations to fill the class
                self.updateControlTemplateAttributes()
        else:
            raise ValueError('[ControlTemplate] Supplied object {0} does not exist'.format(obj))

    def __str__(self):
        '''
        Method used to print usefull information about the class
        '''
        return ('{0}'.format(self.controlTemplate))

    def createControlTemplateAttributes(self):
        '''
        Method to create all the attributes on the nsTpl object
        '''
        if cmds.objExists(self.controlTemplate):
            objType = typeLib.ObjectType(self.controlTemplate)
            if not objType.isOfType('controlTemplate'):  # test if this object has already been templated
                self.apiObject = openMayaUtils.getMObject(self.controlTemplate)
                # Create the attribute to specified that this node is a nsTpl object
                #
                objType.setRigNodeType('controlTemplate', lockIt=True)
                # Create the attribute to specify if this node is built in the rig
                #
                cmds.addAttr(self.controlTemplate, ln='isBuilt', at='bool', dv=self.isBuilt)
                # Create the attribute to set the type of built for the control, transform or joint
                # The root, the pose, and the skin nodes will always be of type joint, only the control can be either a transform or a joint
                cmds.addAttr(self.controlTemplate, ln='builtType', at='enum', enumName=':'.join(ControlTemplate.validBuildTypes), dv=ControlTemplate.validBuildTypes.index(self.builtType))
                cmds.setAttr('{0}.builtType'.format(self.controlTemplate), keyable=True, channelBox=True)
                # Create the attribute to specify the location of the node, the location suffix is calculated based on the world position of the nsTpl node
                #
                self.location = getObjectLocation(self.controlTemplate, tolerance=ControlTemplate.kTolerance)
                cmds.addAttr(self.controlTemplate, ln='location', at='enum', enumName=':'.join(ControlTemplate.validLocations), dv=ControlTemplate.validLocations.index(self.location))
                # Create the attribute to set the behaviour of the inverseScale parameter of the root joint
                #
                cmds.addAttr(self.controlTemplate, ln='parentScale', at='enum', enumName=':'.join(ControlTemplate.validParentScaleStates), dv=ControlTemplate.validParentScaleStates.index(self.parentScale))
                cmds.setAttr('{0}.parentScale'.format(self.controlTemplate), keyable=True, channelBox=True)
                # Create the attribute to set the rotateOrder
                #
                cmds.setAttr('{0}.rotateOrder'.format(self.controlTemplate), keyable=True, channelBox=True)
                cmds.setAttr('{0}.rotateOrder'.format(self.controlTemplate), ControlTemplate.validRotateOrders.index(self.rotateOrder))
                # Create the attribute to specify if this node is built in the rig
                #
                if self.location != 'none' and self.location != 'middle':
                    self.isMirrored = True
                cmds.addAttr(self.controlTemplate, ln='isMirrored', at='bool', dv=self.isMirrored)
                # Create the attribute to set the type of mirror, behaviour or orientation
                #
                if self.location != 'none' and self.location != 'middle':
                    self.mirrorType = ControlTemplate.validMirrorTypes[1]
                cmds.addAttr(self.controlTemplate, ln='mirrorType', at='enum', enumName=':'.join(ControlTemplate.validMirrorTypes), dv=ControlTemplate.validMirrorTypes.index(self.mirrorType))
                cmds.setAttr('{0}.mirrorType'.format(self.controlTemplate), keyable=True, channelBox=True)
                # Create the attributes to describe the syntax of the objects
                #
                nameParser = nameLib.NameParser(self.controlTemplate)
                cmds.addAttr(self.controlTemplate, ln='name', dt='string')
                self.baseName = nameParser.getBaseName()
                cmds.setAttr('{0}.name'.format(self.controlTemplate), self.baseName, type='string')
                cmds.addAttr(self.controlTemplate, ln='index', dt='string')
                self.index = nameParser.getNameIndex()
                cmds.setAttr('{0}.index'.format(self.controlTemplate), self.index, type='string')

                # Create the attribute to set the different prefix of a created control
                #
                cmds.addAttr(self.controlTemplate, ln='rootPrefix', at='enum', enumName=':'.join(ControlTemplate.validRootPrefixes), dv=ControlTemplate.validRootPrefixes.index(self.rootPrefix))
                cmds.addAttr(self.controlTemplate, ln='controlPrefix', at='enum', enumName=':'.join(ControlTemplate.validControlPrefixes), dv=ControlTemplate.validControlPrefixes.index(self.controlPrefix))
                cmds.addAttr(self.controlTemplate, ln='skPrefix', at='enum', enumName=':'.join(ControlTemplate.validSkPrefixes), dv=ControlTemplate.validSkPrefixes.index(self.skPrefix))

                # Create the attribute to specify if this node is add to the control Set
                #
                cmds.addAttr(self.controlTemplate, ln='ctrlSet', at='bool', dv=self.addToCtrlSet)
                cmds.setAttr('{0}.ctrlSet'.format(self.controlTemplate), keyable=True, channelBox=True)
                # Create the attribute to specify if this node is add to the skinning Set
                #
                cmds.addAttr(self.controlTemplate, ln='skinSet', at='bool', dv=self.addToSkinSet)
                cmds.setAttr('{0}.skinSet'.format(self.controlTemplate), keyable=True, channelBox=True)
                # Create the attribute to set the type of icon used to display the control, an eventual shape under the nsTpl object, or the handle
                #
                cmds.addAttr(self.controlTemplate, ln='iconType', at='enum', enumName=':'.join(ControlTemplate.iconTypes), dv=ControlTemplate.iconTypes.index(self.iconType))
                self.updateIconType()
                # Create the attribute to specify if the pose node is built in the rig
                #
                cmds.addAttr(self.controlTemplate, ln='buildPoseNode', at='bool', dv=self.buildPoseNode)
            else:
                raise RuntimeError('[createControlTemplateAttributes] Supplied object {0} has already been templated'.format(self.controlTemplate))
        return True

    def updateControlTemplateAttributes(self):
        '''
        Method to retreive the values of the different nsTpl node attributes
        '''
        if cmds.objExists(self.controlTemplate):
            objType = typeLib.ObjectType(self.controlTemplate)
            if objType.isOfType('controlTemplate'):  # test if this object has already been templated
                self.apiObject = openMayaUtils.getMObject(self.controlTemplate)
                self.isBuilt = cmds.getAttr('{0}.isBuilt'.format(self.controlTemplate))
                self.builtType = cmds.getAttr('{0}.builtType'.format(self.controlTemplate), asString=True)
                self.location = cmds.getAttr('{0}.location'.format(self.controlTemplate), asString=True)
                self.parentScale = cmds.getAttr('{0}.parentScale'.format(self.controlTemplate), asString=True)
                self.rotateOrder = cmds.getAttr('{0}.rotateOrder'.format(self.controlTemplate), asString=True)
                self.isMirrored = cmds.getAttr('{0}.isMirrored'.format(self.controlTemplate))
                self.mirrorType = cmds.getAttr('{0}.mirrorType'.format(self.controlTemplate), asString=True)
                # in case of a change in the name
                #
                nameParser = nameLib.NameParser(self.controlTemplate)
                self.baseName = nameParser.getBaseName()
                cmds.setAttr('{0}.name'.format(self.controlTemplate), self.baseName, type='string')
                self.index = nameParser.getNameIndex()
                cmds.setAttr('{0}.index'.format(self.controlTemplate), self.index, type='string')

                self.addToCtrlSet = cmds.getAttr('{0}.ctrlSet'.format(self.controlTemplate))
                self.addToSkinSet = cmds.getAttr('{0}.skinSet'.format(self.controlTemplate))
                self.iconType = cmds.getAttr('{0}.iconType'.format(self.controlTemplate), asString=True)
                self.buildPoseNode = cmds.getAttr('{0}.buildPoseNode'.format(self.controlTemplate))

                self.rootPrefix = ControlTemplate.validRootPrefixes[0]
                if cmds.attributeQuery('rootPrefix', node=self.controlTemplate, exists=True):
                    self.rootPrefix = cmds.getAttr('{0}.rootPrefix'.format(self.controlTemplate), asString=True)

                self.controlPrefix = ControlTemplate.validControlPrefixes[0]
                if cmds.attributeQuery('controlPrefix', node=self.controlTemplate, exists=True):
                    self.controlPrefix = cmds.getAttr('{0}.controlPrefix'.format(self.controlTemplate), asString=True)

                self.skPrefix = ControlTemplate.validSkPrefixes[0]
                if cmds.attributeQuery('skPrefix', node=self.controlTemplate, exists=True):
                    self.skPrefix = cmds.getAttr('{0}.skPrefix'.format(self.controlTemplate), asString=True)

            else:
                raise RuntimeError('[updateControlTemplateAttributes] Supplied object {0} has not been templated'.format(self.controlTemplate))
        return True

    def updateIconType(self):
        """
        During the creation or the update of the controlTemplate, iniatlize the enum attr based on what is found under the transform (shape, locator, handle display)
        """
        ctShapes = cmds.listRelatives(self.controlTemplate, s=True, pa=True) or []
        if ctShapes:
            ctDeformableShapes = cmds.ls(ctShapes, type='controlPoint') or []
            ctLocatorShapes = cmds.ls(ctShapes, type='locator') or []
            if ctDeformableShapes:
                cmds.setAttr('{0}.iconType'.format(self.controlTemplate), ControlTemplate.iconTypes.index(ControlTemplate.iconTypes[0]))
            elif ctLocatorShapes:
                cmds.setAttr('{0}.iconType'.format(self.controlTemplate), ControlTemplate.iconTypes.index(ControlTemplate.iconTypes[2]))
        else:
            if cmds.getAttr('{0}.displayHandle'.format(self.controlTemplate)):
                cmds.setAttr('{0}.iconType'.format(self.controlTemplate), ControlTemplate.iconTypes.index(ControlTemplate.iconTypes[1]))
            else:
                cmds.setAttr('{0}.iconType'.format(self.controlTemplate), ControlTemplate.iconTypes.index(ControlTemplate.iconTypes[3]))

    @classmethod
    def locationToSuffix(cls, location):
        '''
        '''
        if isinstance(location, (str, unicode)) and location in ControlTemplate.validLocations:
            return ControlTemplate.validLocationsSuffixes[ControlTemplate.validLocations.index(location)]
        else:
            if location not in ControlTemplate.validLocations:
                raise ValueError('[locationToSuffix] Invalide location supplied')
            return ''

    @classmethod
    def inverseLocation(cls, location):
        '''
        '''
        if isinstance(location, (str, unicode)) and location in ControlTemplate.validLocations:
            return ControlTemplate.validInverseLocations[ControlTemplate.validLocations.index(location)]
        else:
            if location not in ControlTemplate.validLocations:
                raise ValueError('[inverseLocation] Invalide location supplied')
            return ''

    def getControls(self, location='all'):
        '''
        get the control nodes if built, from this nsTpl, and base on the location, if locations is 'all', all locations are returned
        '''
        controls = []
        if cmds.objExists(self.controlTemplate):
            outMessagePlugs = cmds.connectionInfo('{0}.message'.format(self.controlTemplate), dfs=True) or []
            if len(outMessagePlugs):
                for outMessagePlug in outMessagePlugs:
                    nd = outMessagePlug.split('.')[0]
                    if typeLib.ObjectType(nd).getRigNodeType() == 'control':
                        attr = attributeLib.baseAttributeName(outMessagePlug)
                        if attr == 'nodes':
                            c = Control(nd)
                            if c.mirrorSide == location or location == 'all':
                                controls.append(nd)
        else:
            raise RuntimeError('[getControls] The nsTpl node {0} does not exist anymore'.format(self.controlTemplate))
        return controls

    def getControlGroup(self):
        '''
        get the controlGroup node from this nsTpl
        '''
        controlGroup = ''
        if cmds.objExists(self.controlTemplate):
            outMessagePlugs = cmds.connectionInfo('{0}.message'.format(self.controlTemplate), dfs=True) or []
            if len(outMessagePlugs):
                for outMessagePlug in outMessagePlugs:
                    nd = outMessagePlug.split('.')[0]
                    if typeLib.ObjectType(nd).getRigNodeType() == 'controlGroup':
                        attr = attributeLib.baseAttributeName(outMessagePlug)
                        if attr == 'templates':  # To be sure...
                            controlGroup = ControlGroup(nd)
                            break  # Only one controlGroup for a nsTpl
        else:
            raise RuntimeError('[getControlGroup] The nsTpl node {0} does not exist anymore'.format(self.controlTemplate))
        return controlGroup

    def isControlBuilt(self, location='all'):
        '''
        Check if a nsTpl has its corresponding control built
        '''
        built = False
        if cmds.objExists(self.controlTemplate):
            controls = self.getControls(location)
            if len(controls):
                built = True
        else:
            raise RuntimeError('[isControlBuilt] The nsTpl node {0} does not exist anymore'.format(self.controlTemplate))
        return built

    def getParentControlTemplate(self):
        """Get the parent of the tpl control
        """
        cmds.warning('[getParentControlTemplate] OBSOLETE, use listRelativesTemplate')
        if cmds.objExists(self.controlTemplate):
            parents = cmds.listRelatives(self.controlTemplate, p=True, pa=True) or []
            if len(parents):
                if typeLib.ObjectType(parents[0]).isOfType('controlTemplate'):
                    return parents[0]
                else:
                    return ''
            else:
                return ''
        else:
            raise RuntimeError('[getParentControlTemplate] The nsTpl node {0} does not exist anymore'.format(self.controlTemplate))

    def isTemplateInRelatives(self, otherControlTemplate=None, direction='parents'):
        """Test if a control nsTpl is in the relatives of self
        :param ControlTemplate otherControlTemplate: The relatives
        :param str direction: where to search, parent, children, siblings
        :rtyp boolean: if in relatives
        :raises: ValueError unknown direction type
        """
        isInRelatives = False
        if isinstance(otherControlTemplate, ControlTemplate):
            if direction == 'parents':
                tpls = self.listRelativesTemplate(ap=True)
            elif direction == 'descendants':
                tpls = self.listRelativesTemplate(ad=True)
            elif direction == 'siblings':
                tpls = self.listRelativesTemplate(s=True)
            else:
                raise ValueError('[isTemplateInRelatives] Unknown direction {0}'.format(direction))
            # print 'other ', otherControlTemplate.controlTemplate, ' apiObject: ', otherControlTemplate.apiObject
            for tpl in tpls:
                # print '\ttpl ', tpl.controlTemplate, ' api object: ', tpl.apiObject
                if tpl.apiObject == otherControlTemplate.apiObject:
                    isInRelatives = True
                    break

        return isInRelatives

    def isTemplateParentOf(self, otherControlTemplate=None):
        """Check if a controlTemplate is the parent of the current controlTemplate
        :param ControlTemplate otherControl: the controlTemplate to check
        :return: True if parent
        :rtype: boolean
        """
        isParent = False
        if cmds.objExists(self.controlTemplate):
            children = self.listRelativesTemplate(c=True)
            if children:
                for child in children:
                    if child.apiObject == otherControlTemplate.apiObject:
                        isParent = True
                        break

        return isParent

    def parentTemplateTo(self, otherControlTemplate=None, below=True):
        """Parent the current nsTpl under another nsTpl
        :param ControlTemplate otherControlTemplate: The parent
        :param boolean below: if the children are moved too
        """
        if (isinstance(otherControlTemplate, ControlTemplate) and not self.isTemplateInRelatives(otherControlTemplate, direction='descendants') and not otherControlTemplate.isTemplateParentOf(self)):
            if not below:
                tplChildren = self.listRelativesTemplate(c=True)
                if tplChildren:
                    parents = self.listRelativesTemplate(p=True)
                    if not parents:
                        cgGroup = self.getControlGroup()
                        tplGroup = cgGroup.getTplGroup()
                        for tplChild in tplChildren:
                            tplNode = tplChild.getControlTemplate()
                            cmds.parent(tplNode, tplGroup)
                    else:
                        for tplChild in tplChildren:
                            tplChild.parentTemplateTo(parents[0], below=True)

            cmds.parent(self.getControlTemplate(), otherControlTemplate.getControlTemplate())
            openMayaUtils.pathFromMObject(self.apiObject)

        elif otherControlTemplate is None:
            self.unparentTemplate(below=below)

    def unparentTemplate(self, below=True):
        """Unparent the current nsTpl under the tpl group
        :param ControlTemplate otherControlTemplate: The parent
        :param boolean below: if the children are moved too
        """
        # print '- unparentTemplate -'
        cgGroup = self.getControlGroup()
        tplGroup = cgGroup.getTplGroup()
        if not below:
            tplChildren = self.listRelativesTemplate(c=True)
            if tplChildren:
                parents = self.listRelativesTemplate(p=True)
                if not parents:
                    for tplChild in tplChildren:
                        tplNode = tplChild.getControlTemplate()
                        if not dagLib.isParentOf(tplGroup, tplNode):
                            print '\tparent ', tplNode, ' to ', tplGroup
                            cmds.parent(tplNode, tplGroup)
                else:
                    for tplChild in tplChildren:
                        tplChild.parentTemplateTo(parents[0], below=True)
        tplNode = self.getControlTemplate()
        if not dagLib.isParentOf(tplGroup, tplNode):
            # print 'parent ', tplNode, ' to ', tplGroup
            cmds.parent(tplNode, tplGroup)
            openMayaUtils.pathFromMObject(self.apiObject)

    def listRelativesTemplate(self, **kwargs):
        """List all relatives to a control nsTpl
        :param boolean children/c        : children of ControlTemplate
        :param boolean parent/p          : parent of ControlTemplate
        :param boolean allParents/ap     : all parents of ControlTemplate
        :param boolean allDescendants/ad : all descendants of ControlTemplate
        :param boolean siblings/s        : siblings of ControlTemplate
        """
        result = None
        validsArgs = ['children', 'c', 'parent', 'p', 'allParents', 'ap', 'allDescendants', 'ad', 'siblings', 's']
        for arg, value in kwargs.iteritems():
            if arg not in validsArgs:
                raise ValueError('[listRelativesCg] Invalid argument/value {0} {1}'.format(arg, value))
                return result

        if 'children' in kwargs or 'c' in kwargs:
            if kwargs.get('children') or kwargs.get('c'):
                result = []
                children = cmds.listRelatives(self.controlTemplate, pa=True, c=True)
                if children:
                    for child in children:
                        if typeLib.ObjectType(child).isOfType('controlTemplate'):
                            result.append(ControlTemplate(child))
        elif 'parent' in kwargs or 'p' in kwargs:
            if kwargs.get('parent') or kwargs.get('p'):
                result = []
                parents = cmds.listRelatives(self.controlTemplate, pa=True, p=True)
                if parents:
                    for parent in parents:
                        if typeLib.ObjectType(parent).isOfType('controlTemplate'):
                            result.append(ControlTemplate(parent))
        elif 'siblings' in kwargs or 's' in kwargs:
            if kwargs.get('siblings') or kwargs.get('s'):
                result = []
                cParents = self.listRelativesTemplate(parent=True)
                if cParents:
                    cChildren = cParents[0].listRelativesTemplate(children=True)
                    for cChild in cChildren:
                        if cChild.controlTemplate != self.controlTemplate:
                            result.append(cChild)
                else:  # All the control without parents are a sibling
                    controlGroup = self.getControlGroup()
                    tplGroup = controlGroup.getTplGroup()
                    if cmds.objExists(tplGroup):
                        children = cmds.listRelatives(tplGroup, c=True, pa=True)
                        for child in children:
                            if typeLib.ObjectType(child).isOfType('controlTemplate'):
                                result.append(ControlTemplate(child))
        elif 'allParents' in kwargs or 'ap' in kwargs:
            if kwargs.get('allParents') or kwargs.get('ap'):
                result = []
                cParents = self.listRelativesTemplate(parent=True)
                for cParent in cParents:
                    result.append(cParent)
                    result += cParent.listRelativesTemplate(ap=True)
        elif 'allDescendants' in kwargs or 'ad' in kwargs:
            if kwargs.get('allDescendants') or kwargs.get('ad'):
                result = []
                cChildren = self.listRelativesTemplate(children=True)
                for cChild in cChildren:
                    result.append(cChild)
                    result += cChild.listRelativesTemplate(ad=True)

        return result

    def getControlTemplate(self):
        """Return the name of the dag representing this controlTemplate in a maya scene
        :rtype: Maya dag node
        """
        controlTemplate = ''
        self.controlTemplate = openMayaUtils.pathFromMObject(self.apiObject)
        if cmds.objExists(self.controlTemplate):
            controlTemplate = self.controlTemplate
        else:
            raise RuntimeError('[getControlTemplate] The controlTemplate {0} does not exist anymore'.format(self.controlTemplate))

        return controlTemplate


class ControlGroup(object):
    """"Class to handle the control groups
    """
    def __init__(self, obj, doCtrlSet=True, doSkinSet=True, splittable=False, splitted=False):
        '''
        Constructor create the default attributes or retreive them is the object has already been templated
        '''
        self.apiObject = None
        self.controlGroup = ''
        self.name = ''
        self.tplGroup = ''
        self.rigGroup = ''
        self.splittable = splittable
        self.splitted = splitted
        self.ctrlSet = ''
        self.skinSet = ''
        self.members = []
        self.templates = []
        self.parent = None
        self.children = []
        self.membersVisibility = True
        self.doCtrlSet = doCtrlSet
        self.doSkinSet = doSkinSet
        self.camPanels = []

        nameParser = nameLib.NameParser(obj)
        self.name = nameParser.getBaseName()
        nameIndex = nameParser.getNameIndex()
        self.name += nameIndex
        suffix = nameParser.getNameSuffix()

        if suffix:
            self.name += nameParser.getTokensSeparator() + suffix

        if not cmds.objExists(obj):
            controlGroupName = 'cg_{0}'.format(self.name)
            if cmds.objExists(controlGroupName):
                cmds.warning('[ControlGroup] The control group node {0} already exists'.format(controlGroupName))
                return
            self.controlGroup = cmds.createNode('network', name=controlGroupName, skipSelect=True)
            self.apiObject = openMayaUtils.getMObject(self.controlGroup)

            # cmds.lockNode(self.controlGroup, lock=True)  # to avoid the deletion of this node when the objectSets are removed
            objType = typeLib.ObjectType(self.controlGroup)
            objType.setRigNodeType('controlGroup', lockIt=True)
            # add an attribute for the name
            #
            cmds.addAttr(self.controlGroup, ln='name', dt='string')
            cmds.setAttr('{0}.name'.format(self.controlGroup), self.name, type='string', lock=True)
            # Create the attribute to connect the nsTpl root group
            #
            cmds.addAttr(self.controlGroup, ln='tplGroup', at='message')
            # Create the attribute to connect the rig root group
            #
            cmds.addAttr(self.controlGroup, ln='rigGroup', at='message')
            # Create the attribute to specify if this controlGroup is splitted, left and right side will be in two differents child controlGroup
            #

            if splittable:
                cmds.addAttr(self.controlGroup, ln='splitted', at='bool')
                cmds.setAttr('{0}.splitted'.format(self.controlGroup), keyable=True, channelBox=True)
            # Create the attribute to specify if this controlGroup has a controlSet
            #
            cmds.addAttr(self.controlGroup, ln='doCtrlSet', at='bool', dv=self.doCtrlSet)
            cmds.setAttr('{0}.doCtrlSet'.format(self.controlGroup), keyable=True, channelBox=True)
            # Create the attribute to connect the ctrl objectSet to this controlGroup
            #
            cmds.addAttr(self.controlGroup, ln='ctrlSet', at='message')
            # Create the attribute to specify if this controlGroup has a skinSet
            #
            cmds.addAttr(self.controlGroup, ln='doSkinSet', at='bool', dv=self.doSkinSet)
            cmds.setAttr('{0}.doSkinSet'.format(self.controlGroup), keyable=True, channelBox=True)
            # Create the attribute to connect if this controlGroup to the skin objectSet
            #
            cmds.addAttr(self.controlGroup, ln='skinSet', at='message')
            # Creation of the attributes to stock the members of the controlGroup
            #
            cmds.addAttr(self.controlGroup, ln='members', multi=True, at='message')
            # Create the attribute to connect the templates object to this controlGroup size will be equal to members
            #
            cmds.addAttr(self.controlGroup, ln='templates', multi=True, at='message')
            # Creation of the attributes to stock the parents (other controlGroups) of the controlGroup
            #
            cmds.addAttr(self.controlGroup, ln='parent', at='message')
            # Creation of the attributes to stock the children (other controlGroups) of the controlGroup
            #
            cmds.addAttr(self.controlGroup, ln='children', multi=True, at='message')

            # Creation of the attributes to stock the cam panels associated with this control group
            #
            cmds.addAttr(self.controlGroup, ln='camPanels', multi=True, at='message')

            # Create the attribute to drive the visibility of the members
            #
            cmds.addAttr(self.controlGroup, ln='membersVisibility', at='bool', dv=self.membersVisibility)
            cmds.setAttr('{0}.membersVisibility'.format(self.controlGroup), self.membersVisibility, keyable=True, channelBox=True)
            # Update the control sets
            #

            namespace.setNspace(':')
            self.updateControlGroupSet('all')
            # lock the node to avoid its destruction by Maya if there isn't input or output connections anymore
            #

            cmds.lockNode(self.controlGroup, lock=True)

            if self.splittable and self.splitted:
                self.splitCg()


        else:
            if typeLib.ObjectType(obj).isOfType('controlGroup'):
                self.controlGroup = obj
                self.updateControlGroup()
            else:
                raise ValueError('[ControlGroup] The supplied object {0} exists, but is not a controlGroup'.format(obj))

    def __str__(self):
        '''
        Method used to print usefull information about the class
        '''
        return ('{0}'.format(self.controlGroup))

    def updateControlGroup(self):
        '''
        '''
        # print '_DEBUG_ updateControlGroup caller:', inspect.stack()[1][3], ' for cg', self.getControlGroup()
        success = False
        if cmds.objExists(self.controlGroup):
            try:
                self.apiObject = openMayaUtils.getMObject(self.controlGroup)
                self.name = cmds.getAttr('{0}.name'.format(self.controlGroup))
                self.updateParent()
                self.updateChildren()
                self.doCtrlSet = cmds.getAttr('{0}.doCtrlSet'.format(self.controlGroup))
                self.doSkinSet = cmds.getAttr('{0}.doSkinSet'.format(self.controlGroup))
                # add to have the possibility to split a cg
                #
                self.splitted = False
                if cmds.attributeQuery('splitted', node=self.controlGroup, exists=True):
                    self.splitted = cmds.getAttr('{0}.splitted'.format(self.controlGroup))
                self.updateControlGroupSet('all')
                self.tplGroup = self.getTplGroup()
                self.rigGroup = self.getRigGroup()
                self.ctrlSet = self.getControlSet('ctrlSet')
                self.skinSet = self.getControlSet('skinSet')
                self.membersVisibility = cmds.getAttr('{0}.membersVisibility'.format(self.controlGroup))
                self.cleanUpMembers('all')  # update the nsTpl and members too

                if self.splittable and self.splittable:
                    self.updateSplits()

                success = True
            except:
                raise
        else:
            raise RuntimeError('[updateControlGroup] The controlGroup {0} does not exist anymore'.format(self.controlGroup))

        return success

    def getSplits(self):
        """
        Return the splits of the cg
        rtyp list: the list of splits (maya network nodetype)
        """
        splits = []
        if cmds.objExists(self.controlGroup):
            outMessages = cmds.connectionInfo('{0}.message'.format(self.controlGroup), dfs=True) or []
            if outMessages:
                for outMessage in outMessages:
                    attr = attributeLib.attributeFromPlug(outMessage)
                    if attr == 'split':
                        split = attributeLib.nodeFromPlug(outMessage)
                        splits.append(split)

        return splits

    def getSplitLocation(self):
        """
        Get the location of the split if the control group is splitted
        :return: the location
        :rtyp str
        """
        splitLocation = ''
        if self.isCgASplit():
            splitSuffix = nameLib.NameParser(self.controlGroup).getNameSuffix()
            if nameLib.isValidSuffixLocation(splitSuffix):
                splitLocation = nameLib.suffixToLocation(splitSuffix)

        return splitLocation

    def updateSplits(self):
        """
        Update the content of the different splits
        """
        if self.isCgSplitted():
            # print 'Update splitted cg:', self.controlGroup
            splits = self.getSplits()
            if splits:
                self.updateMembers()
                self.clearSplits()
                for split in splits:
                    splitSuffix = nameLib.NameParser(split).getNameSuffix()
                    if nameLib.isValidSuffixLocation(splitSuffix):
                        splitLocation = nameLib.suffixToLocation(splitSuffix)
                        cgSplit = ControlGroup(split)
                        for member in self.members:
                            memberSuffix = nameLib.NameParser(member).getNameSuffix()
                            if nameLib.isValidSuffixLocation(memberSuffix):
                                memberLocation = nameLib.suffixToLocation(memberSuffix)
                                if memberLocation == splitLocation:
                                    cgSplit.addControl(member)
                                    root = Control(member).getNode('root')
                                    if cmds.objExists(root):
                                        dgLib.insertMultDoubleLinear('{0}.membersVisibility'.format(split), 1.0, '{0}.visibility'.format(root), side=1)

    def clearSplits(self):
        """
        Clear the content of the splits
        """
        if self.isCgSplitted():
            # print 'Clear splits of cg:', self.controlGroup
            splits = self.getSplits()
            if splits:
                for split in splits:
                    cgSplit = ControlGroup(split)
                    controlGroup = cgSplit.getControlGroup()
                    indices = cmds.getAttr('{0}.members'.format(controlGroup), multiIndices=True) or []
                    for index in indices:
                        cmds.removeMultiInstance('{0}.members[{1}]'.format(controlGroup, index), b=True)
                        # cgSplit.removeMember(member, below=True, deleteMember=False, removeTemplate=False, progressBar=None)

    def splitCg(self):
        """
        Split the control group in two sub control groups left and right
        :return list: the two new sub cg
        """
        createdControlGroups = []
        if not self.isCgSplitted() and self.isCgSplittable():
            # print 'split cg:', self.controlGroup
            if cmds.referenceQuery(self.controlGroup, isNodeReferenced=True):
                raise RuntimeError('[splitCg] the control group {0} is referenced, unable to unsplit a reference node'.format(self.controlGroup))

            leftLocation = ControlTemplate.validLocationsSuffixes[1]
            rightLocation = ControlTemplate.validLocationsSuffixes[2]

            splits = self.getSplits()
            if not splits:
                splitsLocations = [leftLocation, rightLocation]
                for splitsLocation in splitsLocations:
                    # contruction of the two sub cg names
                    #
                    cgName = self.name + splitsLocation
                    if not isControlGroupExists(cgName):
                        cg = ControlGroup(cgName, doCtrlSet=False, doSkinSet=False, splitted=False, splittable=False)
                        cg.parentCgTo(self)
                        controlGroup = cg.getControlGroup()
                        if cmds.lockNode(controlGroup, query=True, lock=True)[0] is True:
                            cmds.lockNode(controlGroup, lock=False)
                        cmds.addAttr(controlGroup, hidden=True, ln='split', at='message')
                        cmds.connectAttr(self.controlGroup + '.message', controlGroup + '.split', force=True)
                        cmds.lockNode(controlGroup, lock=True)
                        createdControlGroups.append(controlGroup)
                    else:
                        raise RuntimeError('[splitCg] A control group named {0} already exists in the scene'.format(cgName))
            else:
                for split in splits:
                    controlGroup = ControlGroup(split).getControlGroup()
                    createdControlGroups.append(controlGroup)

            self.splitted = True
            cmds.setAttr('{0}.splitted'.format(self.controlGroup), self.splitted)
            self.updateSplits()

        return createdControlGroups

    def unsplitCg(self):
        """
        Unsplit a control group (delete the sub cg
        :rrtyp list of removed cg
        """
        deletedControlGroups = []
        if self.isCgSplitted() and self.isCgSplittable:
            # print 'unsplit cg:', self.controlGroup
            if cmds.referenceQuery(self.controlGroup, isNodeReferenced=True):
                raise RuntimeError('[unsplitCg] the control group {0} is referenced, unable to unsplit a reference node'.format(self.controlGroup))

            splits = self.getSplits()
            for split in splits:
                cgSplit = ControlGroup(split)
                cgToReparents = cgSplit.listRelativesCg(c=True)
                if cgToReparents:
                    for cgToReparent in cgToReparents:
                        cgToReparent.parentCgTo(self)

                if cmds.lockNode(split, query=True, lock=True)[0] is True:
                    # print 'Unlocking', split
                    cmds.lockNode(split, lock=False)

                cgSplit.doCtrlSet = False
                cgSplit.doSkinSet = False
                cgSplit.updateControlGroupSet()  # Remove the control and skin sets

                cmds.delete(split)
                # print 'Delete: ', split
                deletedControlGroups.append(split)

            self.splitted = False
            cmds.setAttr('{0}.splitted'.format(self.controlGroup), self.splitted)
            self.updateControlGroup()

            for member in self.members:
                root = Control(member).getNode('root')
                if cmds.objExists(root):
                    multdoubleLinear = dgLib.getFirstTypedConnected('multDoubleLinear', '{0}.visibility'.format(root), returnPlug=False, source=True, destination=False, depth=1, verbose=False)
                    if not cmds.isConnected('{0}.membersVisibility'.format(self.controlGroup), '{0}.visibility'.format(root)):
                        if cmds.getAttr('{0}.visibility'.format(root), lock=True):
                            cmds.setAttr('{0}.visibility'.format(root), lock=False)
                        cmds.connectAttr('{0}.membersVisibility'.format(self.controlGroup), '{0}.visibility'.format(root), force=True)
                    if cmds.objExists(multdoubleLinear):
                        cmds.delete(multdoubleLinear)

        return deletedControlGroups

    def isCgSplitted(self):
        """
        Check if the current cg is splitted
        :rtyp bool:
        """
        if cmds.objExists(self.controlGroup):
            if cmds.attributeQuery('splitted', node=self.controlGroup, exists=True):
                self.splitted = cmds.getAttr('{0}.splitted'.format(self.controlGroup))
                return self.splitted

        return False

    def isCgASplit(self):
        """
        Check if the current cg is a split
        :rtyp bool:
        """
        if cmds.objExists(self.controlGroup):
            if cmds.attributeQuery('split', node=self.controlGroup, exists=True):
                return True

        return False

    def isCgSplittable(self):
        """
        Check if a cg is splittable
        :rtyp: boolean
        """
        isSplittable = False
        if cmds.objExists(self.controlGroup):
            if cmds.attributeQuery('splitted', node=self.controlGroup, exists=True):
                self.splittable = isSplittable = True

        return isSplittable

    def updateMembers(self):
        '''
        Update the controlGroup class members list
        '''
        if cmds.objExists(self.controlGroup):
            self.members = cmds.listConnections('{0}.members'.format(self.controlGroup), sh=True, source=True) or []
            ###################################################################
            # if self.members:
            #     self.rigGroup = self.getRigGroup()
            #     if not cmds.objExists(self.rigGroup):
            #         self.rigGroup = self.createRigGroup()
            #     roots = []
            #     for member in self.members:
            #         c = Control(member)
            #         tpl = c.getNode('nsTpl')
            #         if cmds.objExists(tpl):
            #             memberRoot = dagLib.getHierarchyRoot(member, 'joint', True)
            #             if memberRoot not in roots and memberRoot != self.rigGroup and not dagLib.isAParentOf(memberRoot, self.rigGroup):
            #                 roots.append(memberRoot)
            #     if roots:
            #         for root in roots:
            #             if not dagLib.isParentOf(self.rigGroup, root):
            #                 cmds.parent(root, self.rigGroup)
            ###################################################################
        else:
            raise RuntimeError('[updateMembers] The controlGroup {0} does not exist anymore'.format(self.controlGroup))

    def updateTemplates(self):
        """Update the controlGroup class templates list
        """
        if cmds.objExists(self.controlGroup):
            self.templates = cmds.listConnections('{0}.templates'.format(self.controlGroup), source=True) or []
            if self.templates:
                self.tplGroup = self.getTplGroup()
                if not cmds.objExists(self.tplGroup):
                    self.tplGroup = self.createTplGroup()
                roots = []
                for template in self.templates:
                    templateRoot = dagLib.getHierarchyRoot(template, 'joint', True)
                    if templateRoot not in roots and templateRoot != self.tplGroup and not dagLib.isAParentOf(templateRoot, self.tplGroup):
                        roots.append(templateRoot)

                if roots:
                    for root in roots:
                        if not dagLib.isParentOf(self.tplGroup, root):
                            cmds.parent(root, self.tplGroup)
        else:
            raise RuntimeError('[updateTemplates] The controlGroup {0} does not exist anymore'.format(self.controlGroup))

    def getTemplates(self):
        """Return all the templates connected to the controlGroup
        :return: the templates connected
        :rtype: list of Maya dags
        """
        self.updateTemplates()  # To be sur that the controlGroup is up to date
        return self.templates

    def getMembers(self):
        """Return all the members connected to the controlGroup
        :return: the members connected
        :rtype: list of Maya dags
        """
        self.updateMembers()  # To be sur that the controlGroup is up to date
        return self.members

    def isChildOf(self, parentCg):
        '''
        Check if a control group is already a child of parentCg
        '''
        isChildOf = False
        if cmds.objExists(parentCg) and typeLib.ObjectType(parentCg).isOfType('controlGroup'):
            if cmds.attributeQuery('parent', node=self.controlGroup, exists=True):
                parents = cmds.listConnections('{0}.parent'.format(self.controlGroup), source=True) or []
                for parent in parents:
                    node = attributeLib.nodeFromPlug(parent)
                    if typeLib.ObjectType(node).isOfType('controlGroup'):
                        cg = ControlGroup(node)
                        cgName = cg.getControlGroupName()
                        if cgName == parentCg.getControlName():
                            isChildOf = True
                            break

        return isChildOf

    def isInDescendants(self, otherCg):
        '''
        Test if a control group is in the descendants of the current cg
        '''
        isInDescendants = False
        cgAllDescendants = self.listRelativesCg(ad=True)
        for cg in cgAllDescendants:
            if cg.getControlGroup() == otherCg.getControlGroup():
                isInDescendants = True

        return isInDescendants

    def isInParents(self, otherCg):
        '''
        Test if a control group is in the parents of the current cg
        '''
        isInParents = False
        cgAllParents = self.listRelativesCg(ap=True)
        for cg in cgAllParents:
            if cg.getControlGroup() == otherCg.getControlGroup():
                isInParents = True

        return isInParents

    def isCgParentOf(self, childCg):
        '''
        Check if a control group is already a parent of childCg
        '''
        isCgParentOf = False
        if cmds.objExists(childCg) and typeLib.ObjectType(childCg).isOfType('controlGroup'):
            if cmds.attributeQuery('children', node=self.controlGroup, exists=True):
                children = cmds.listConnections('{0}.children'.format(self.controlGroup), destination=True) or []
                for child in children:
                    node = attributeLib.nodeFromPlug(child)
                    if typeLib.ObjectType(node).isOfType('controlGroup'):
                        cg = ControlGroup(node)
                        cgName = cg.getControlGroupName()
                        if cgName == childCg.getControlGroupName():
                            isCgParentOf = True
                            break

        return isCgParentOf

    def parentCgTo(self, cgParent=None):
        """Parent a controlGroup to another controlGroup
        :param controlGroup cgParent: the future parent controlGroup
        :raises: RuntimeError Invalid parameter cgParent
        :TODO: Debug if a cg with sets is parented to a cg without sets, and the last one already parented to a cg with sets, the sets of the first one are not reparented
        """
        if self.isCgASplit():
            raise RuntimeError("[parentCgTo] The node {0} is a cg split, and can't be parented".format(self.controlGroup))

        if cgParent is not None and isControlGroup(cgParent):
            if not self.isInDescendants(cgParent):  # Check if cgParent is not a child of self
                self.unparentCg()
                parentPlug = '{0}.parent'.format(self.controlGroup)
                attribute = 'children'
                parentControlGroup = cgParent.getControlGroup()
                idx = attributeLib.getMultiFirstAvailableIndex(parentControlGroup, attribute)
                newChildPlug = '{0}.children[{1}]'.format(parentControlGroup, idx)
                cmds.connectAttr(newChildPlug, parentPlug, force=True)
                # Now handle the control sets
                #
                objectSetTypes = ['ctrlSet', 'skinSet']
                for setType in objectSetTypes:
                    objectSet = self.getControlSet(setType)
                    otherSet = self.getFirstParentCreatedSet(setType)
                    if cmds.objExists(objectSet):
                        if cmds.objExists(otherSet):
                            dgLib.addToSets(objectSet, otherSet, exclusive=True)
                    else:
                        members = self.getMembers()
                        if members:
                            for member in members:
                                if setType == 'skinSet':
                                    sk = Control(member).getNode('sk')
                                    if not cmds.objExists(sk):  # the case of a custom control without nsTpl for example
                                        continue
                                    else:
                                        dgLib.addToSets(sk, otherSet, exclusive=True)

                                elif setType == 'ctrlSet':
                                        dgLib.addToSets(member, otherSet, exclusive=True)

                # Now handle the visibility of the children member visibility
                #
                # remove the connection of memberVisibility between hierarchical cg
                ###############################################################
                # if cmds.attributeQuery('membersVisibility', node=self.controlGroup, exists=True) and cmds.attributeQuery('membersVisibility', node=parentControlGroup, exists=True):
                #     cmds.connectAttr('{0}.membersVisibility'.format(parentControlGroup), '{0}.membersVisibility'.format(self.controlGroup))
                ###############################################################

                self.updateParent()

            else:
                cmds.warning('[parentCgTo] Control group {0} is a child/descendant of control group {1}'.format(cgParent.controlGroup, self.controlGroup))
        elif cgParent is None:
            self.unparentCg()
        else:
            raise RuntimeError('[parentCgTo] Invalid parameter {0}'.format(cgParent))

    def unparentCg(self):
        '''
        Unparent a control group
        '''
        if self.isCgASplit():
            raise RuntimeError("[unparentCg] The node {0} is a cg split, and can't be parented".format(self.controlGroup))

        parentPlug = '{0}.parent'.format(self.controlGroup)
        if attributeLib.isPlugConnected(parentPlug, side=0):
            childPlug = cmds.connectionInfo(parentPlug, sfd=True)
            parentControlGroup = attributeLib.nodeFromPlug(childPlug)
            cmds.disconnectAttr(childPlug, parentPlug)
            cmds.removeMultiInstance(childPlug, b=True)

            # Now handle the control set
            #
            objectSetTypes = ['ctrlSet', 'skinSet']
            for setType in objectSetTypes:
                objectSet = self.getControlSet(setType)
                if cmds.objExists(objectSet):
                    dgLib.removeFromSets(objectSet)
                else:
                    members = self.getMembers()
                    if members:
                        for member in members:
                            if setType == 'skinSet':
                                sk = Control(member).getNode('sk')
                                if not cmds.objExists(sk):  # the case of a custom control without nsTpl for example
                                    continue
                                else:
                                    dgLib.removeFromSets(sk)

                            elif setType == 'ctrlSet':
                                    dgLib.removeFromSets(member)

            # Now handle the visibility of the children member visibility
            #
            if cmds.attributeQuery('membersVisibility', node=self.controlGroup, exists=True) and cmds.attributeQuery('membersVisibility', node=parentControlGroup, exists=True):
                if cmds.isConnected('{0}.membersVisibility'.format(parentControlGroup), '{0}.membersVisibility'.format(self.controlGroup), ignoreUnitConversion=True):
                    cmds.disconnectAttr('{0}.membersVisibility'.format(parentControlGroup), '{0}.membersVisibility'.format(self.controlGroup))

    def listRelativesCg(self, **kwargs):
        """List all relatives to a control group
        :param  boolean children/c        : children of cg
        :param  boolean parent/p          : parent of cg
        :param  boolean allParents/ap     : all parents of cg
        :param  boolean allDescendants/ad : all descendants of cg
        :param  boolean siblings/s        : siblings of cg
        """
        result = None
        validsArgs = ['children', 'c', 'parent', 'p', 'allParents', 'ap', 'allDescendants', 'ad', 'siblings', 's']
        for arg, value in kwargs.iteritems():
            if arg not in validsArgs:
                raise ValueError('[listRelativesCg] Invalid argument/value {0} {1}'.format(arg, value))
                return result

        if len(kwargs) > 1:
            raise ValueError('[listRelativesCg] The argument "children/c", "parent/p", "allParents/ap", "allDescendants/ad" and "siblings/s" are mutualy exclusive')
            return result

        if 'children' in kwargs or 'c' in kwargs:
            if kwargs.get('children') or kwargs.get('c'):
                nodes = cmds.listConnections('{0}.children'.format(self.controlGroup), destination=True) or []
                result = []
                for node in nodes:
                    result.append(ControlGroup(node))
        elif 'parent' in kwargs or 'p' in kwargs:
            if kwargs.get('parent') or kwargs.get('p'):
                nodes = cmds.listConnections('{0}.parent'.format(self.controlGroup), source=True) or []
                result = []
                for node in nodes:
                    result.append(ControlGroup(node))
        elif 'siblings' in kwargs or 's' in kwargs:
            if kwargs.get('siblings') or kwargs.get('s'):
                result = []
                cgParents = self.listRelativesCg(parent=True)
                if cgParents:
                    cgChildren = cgParents[0].listRelativesCg(children=True)
                    for cgChild in cgChildren:
                        if cgChild.controlGroup != self.controlGroup:
                            result.append(cgChild)
                else:  # All the controlGroups without parents are a sibling
                    cgAll = getSceneControlGroups()
                    for cg in cgAll:
                        if cg.controlGroup != self.controlGroup:
                            cgParents = cg.listRelativesCg(parent=True)
                            if not cgParents:
                                result.append(cg)
        elif 'allParents' in kwargs or 'ap' in kwargs:
            if kwargs.get('allParents') or kwargs.get('ap'):
                result = []
                cgParents = self.listRelativesCg(parent=True)
                for cgParent in cgParents:
                    result.append(cgParent)
                    result += cgParent.listRelativesCg(ap=True)
        elif 'allDescendants' in kwargs or 'ad' in kwargs:
            if kwargs.get('allDescendants') or kwargs.get('ad'):
                result = []
                cgChildren = self.listRelativesCg(children=True)
                for cgChild in cgChildren:
                    # print cgChild
                    result.append(cgChild)
                    result += cgChild.listRelativesCg(ad=True)

        return result

    def getControlGroupDepth(self):
        '''
        Get the depth of a control group in a hierarchy
        '''
        depth = 0

        cgParents = self.listRelativesCg(p=True)
        while cgParents:
            cgParent = cgParents[0]
            depth += 1
            cgParents = cgParent.listRelativesCg(p=True)

        return depth

    def getControlGroupRoot(self):
        '''
        Get the upper controlGroup node in a hierarchy
        '''
        root = ''
        result = self.listRelativesCg(ap=True)
        if result:
            root = result[-1]

        return root

    def updateParent(self):
        '''
        update the controlGroup class parent
        '''
        if cmds.objExists(self.controlGroup):
            parents = cmds.listConnections('{0}.parent'.format(self.controlGroup), source=True) or []
            if parents:
                self.parent = parents[0]
            else:
                self.parent = None
        else:
            raise RuntimeError('[updateParent] The controlGroup {0} does not exist anymore'.format(self.controlGroup))

    def updateChildren(self):
        '''
        update the controlGroup class children list
        '''
        if cmds.objExists(self.controlGroup):
            self.children = cmds.listConnections('{0}.children'.format(self.controlGroup), destination=True) or []
        else:
            raise RuntimeError('[updateChildren] The controlGroup {0} does not exist anymore'.format(self.controlGroup))

    def getControlGroupName(self):
        """get the short name of the controlGroup
        :rtype: Maya dag node
        """
        controlGroupName = ''
        if cmds.objExists(self.controlGroup):
            controlGroupName = cmds.getAttr('{0}.name'.format(self.controlGroup))
        else:
            raise RuntimeError('[getControlGroupName] The controlGroup {0} does not exist anymore'.format(self.controlGroup))
        return controlGroupName

    def getControlGroup(self):
        """get the Maya node scene name of the controlGroup
        """
        controlGroup = ''
        if cmds.objExists(self.controlGroup):
            controlGroup = self.controlGroup
        else:
            raise RuntimeError('[getControlGroup] The controlGroup {0} does not exist anymore'.format(self.controlGroup))

        return controlGroup

    def createTplGroup(self):
        '''
        Method to create the tpl group is it not exists
        '''
        name = self.getControlGroupName()
        self.tplGroup = cmds.createNode('transform', name='tpl_{0}'.format(name))
        cmds.connectAttr('{0}.message'.format(self.tplGroup), '{0}.tplGroup'.format(self.controlGroup))
        return self.tplGroup

    def getTplGroup(self):
        '''
        Try to retreive the group where the nsTpl is store
        '''
        # test the validity of the inputs
        #
        if cmds.objExists(self.controlGroup):
            self.tplGroup = cmds.connectionInfo('{0}.tplGroup'.format(self.controlGroup), sfd=True)
            if cmds.objExists(self.tplGroup):
                self.tplGroup = self.tplGroup.split('.')[0]  # Retreive the node, not the plug
            elif not cmds.objExists(self.tplGroup):
                if len(self.templates):
                    name = self.getControlGroupName()
                    match = dagLib.getFirstTransformMatch(self.templates[0], 'tpl_{0}'.format(name), nodeType='transform', relatives='parent')
                    if match:
                        self.tplGroup = match
                        try:
                            cmds.connectAttr('{0}.message'.format(self.tplGroup), '{0}.tplGroup'.format(self.controlGroup))
                        except:
                            raise
        else:
            raise RuntimeError('[getTplGroup] The controlGroup {0} does not exist anymore'.format(self.controlGroup))

        return self.tplGroup

    def createRigGroup(self):
        '''
        Method to create the rig group is it not exists
        '''
        name = self.getControlGroupName()
        self.rigGroup = cmds.createNode('transform', name='rig_{0}'.format(name))
        cmds.connectAttr('{0}.message'.format(self.rigGroup), '{0}.rigGroup'.format(self.controlGroup))
        return self.rigGroup

    def setRigGroup(self, rigGroup, force=False):
        '''
        Method to set the rig group
        '''
        if cmds.objExists(rigGroup) and dagLib.isATransform(rigGroup):
            if attributeLib.isPlugConnected('{0}.rigGroup'.format(self.controlGroup), 0) and not force:
                cmds.warning('[setRigGroup] There is already a rig group {0} connected to the controlGroup {1}, use force parameter to force the connection'.format(self.getRigGroup(), self.controlGroup))
                return ''

            cmds.connectAttr('{0}.message'.format(rigGroup), '{0}.rigGroup'.format(self.controlGroup), force=force)
            self.rigGroup = rigGroup

        return self.rigGroup

    def getRigGroup(self):
        '''
        Try to retreive the group where the rig is store
        '''
        # test the validity of the inputs
        #
        if cmds.objExists(self.controlGroup):
            self.rigGroup = cmds.connectionInfo('{0}.rigGroup'.format(self.controlGroup), sfd=True)
            if cmds.objExists(self.rigGroup):
                self.rigGroup = self.rigGroup.split('.')[0]  # Retreive the node, not the plug
            elif not cmds.objExists(self.rigGroup):
                if len(self.members):
                    name = self.getControlGroupName()
                    match = dagLib.getFirstTransformMatch(self.members[0], 'rig_{0}'.format(name), nodeType='transform', relatives='parent')
                    if match:
                        self.rigGroup = match
                        try:
                            cmds.connectAttr('{0}.message'.format(self.rigGroup), '{0}.rigGroup'.format(self.controlGroup))
                        except:
                            raise
        else:
            raise RuntimeError('[getRigGroup] The controlGroup {0} does not exist anymore'.format(self.controlGroup))

        return self.rigGroup

    def getControlSet(self, objectSetType):
        '''
        '''
        objectSet = ''
        validObjectSetType = ['ctrlSet', 'skinSet']
        # test the validity of the inputs
        #
        if isinstance(objectSetType, str) and objectSetType in validObjectSetType:
            if cmds.objExists(self.controlGroup):
                if objectSetType == 'ctrlSet':
                    inCx = cmds.connectionInfo('{0}.ctrlSet'.format(self.controlGroup), sfd=True)
                    if cmds.objExists(inCx):
                        objectSet = inCx.split('.')[0]
                elif objectSetType == 'skinSet':
                    inCx = cmds.connectionInfo('{0}.skinSet'.format(self.controlGroup), sfd=True)
                    if cmds.objExists(inCx):
                        objectSet = inCx.split('.')[0]
            else:
                raise RuntimeError('[getControlSet] The controlGroup {0} does not exist anymore'.format(self.controlGroup))
        else:
            raise ValueError('[getControlSet] Invalid object type supplied: {0}'.format(objectSetType))

        return objectSet

    def updateSetsMembers(self, objectSetType='all'):
        '''
        Update the skin or control set of the controlGroup
        '''
        validObjectSetType = ['ctrlSet', 'skinSet', 'all']
        if isinstance(objectSetType, str) and objectSetType in validObjectSetType:
            self.updateMembers()
            if len(self.members):
                for member in self.members:
                    template = Control(member).getNode('nsTpl')
                    if cmds.objExists(template):
                        if objectSetType == 'ctrlSet' or objectSetType == 'all':
                            if ControlTemplate(template).addToCtrlSet is True and cmds.objExists(self.ctrlSet) and not cmds.sets(member, isMember=self.ctrlSet):
                                dgLib.removeFromSets(member)
                                cmds.sets(member, forceElement=self.ctrlSet)
                            elif ControlTemplate(template).addToCtrlSet is False and cmds.objExists(self.ctrlSet) and cmds.sets(member, isMember=self.ctrlSet):
                                cmds.sets(member, remove=self.ctrlSet)
                        if objectSetType == 'skinSet' or objectSetType == 'all':
                            sk = Control(member).getNode('sk')
                            if cmds.objExists(sk):
                                if ControlTemplate(template).addToSkinSet is True and cmds.objExists(self.skinSet) and not cmds.sets(sk, isMember=self.skinSet):
                                    dgLib.removeFromSets(sk)
                                    cmds.sets(sk, forceElement=self.skinSet)
                                elif ControlTemplate(template).addToSkinSet is False and cmds.objExists(self.skinSet) and cmds.sets(sk, isMember=self.skinSet):
                                    cmds.sets(sk, remove=self.skinSet)

                    else:
                        # cmds.warning('[updateSetsMembers] Unable to find the nsTpl for member {0}'.format(member))
                        if objectSetType == 'ctrlSet' or objectSetType == 'all':
                            if cmds.objExists(self.ctrlSet) and not cmds.sets(member, isMember=self.ctrlSet):
                                cmds.sets(member, forceElement=self.ctrlSet)
                        if objectSetType == 'skinSet' or objectSetType == 'all':
                            sk = Control(member).getNode('sk')
                            if cmds.objExists(sk):
                                if cmds.objExists(self.skinSet) and not cmds.sets(sk, isMember=self.skinSet):
                                    cmds.sets(sk, forceElement=self.skinSet)

    def getFirstParentCreatedSet(self, objectSetType):
        """From a control group, go up the virtual hierarchy to find the first created objectSet
        :param str objectSetType: the type of objectSet, can be 'crtlSet' or 'skinSet'
        :return: Maya objectSet
        :rtype: str
        """
        cgAllParents = self.listRelativesCg(ap=True)
        for cgParent in cgAllParents:
            objectSet = cgParent.getControlSet(objectSetType)
            if cmds.objExists(objectSet):
                return objectSet

        return ''

    def getAllParentCreatedSet(self, objectSetType):
        """From a control group, go up the virtual hierarchy to find all the created objectSets
        :param str objectSetType: the type of objectSet, can be 'crtlSet' or 'skinSet'
        :return: [Maya objectSet...]
        :rtype: list
        """
        allParentCreatedSet = []
        cgAllParents = self.listRelativesCg(ap=True)
        for cgParent in cgAllParents:
            objectSet = cgParent.getControlSet(objectSetType)
            if cmds.objExists(objectSet):
                allParentCreatedSet.append(objectSet)

        return allParentCreatedSet

    def getFirstChildrenCreatedSet(self, objectSetType):
        """From a control group, go down the virtual hierarchy to find the children created objectSet
        :param str objectSetType: the type of objectSet, can be 'crtlSet' or 'skinSet'
        :return: [Maya objectSets...]
        :rtype: list
        """
        objectSets = []
        cgAllDescendants = self.listRelativesCg(ad=True)
        for cgDescendant in cgAllDescendants:
            objectSet = cgDescendant.getControlSet(objectSetType)
            if cmds.objExists(objectSet):
                objectSets.append(objectSet)

        return objectSets

    def isParentedAboveRelative(self, objectSetType):
        """Test if a control objectSet is parented to an objectSet above its logical one (its parent objectSet), in the case of hole in the sets hierarchy
        :param str objectSetType: the type of objectSet, can be 'crtlSet' or 'skinSet'
        :return: True if the current objectSet is parented above
        :rtype: boolean
        """
        isParentedAboveRelative = False

        objectSet = self.getControlSet(objectSetType)
        if cmds.objExists(objectSet):
            cgParents = self.listRelativesCg(p=True)
            if cgParents:
                cgParent = cgParents[0]
                parentObjectSet = cgParent.getControlSet(objectSetType)
                if cmds.objExists(parentObjectSet):
                    if not dgLib.isMemberOfSets(objectSet, (parentObjectSet,)):
                        isParentedAboveRelative = True
                else:
                    isParentedAboveRelative = True

        return isParentedAboveRelative

    def getObjectSetDepth(self, objectSetType):
        """Return the depth of an objectSet based on the depth of its controlGroup
        :param str objectSetType: the type of objectSet, can be 'crtlSet' or 'skinSet'
        :return: The depth of the objectSet
        :rtype: int
        """
        depth = -1
        objectSet = self.getControlSet(objectSetType)
        if cmds.objExists(objectSet):
            depth = self.getControlGroupDepth()

        return depth

    def updateControlGroupSet(self, objectSetType='all', verbose=False):
        """Based on the objectSet options on the controlGroup, update the corresponding ctrlSet and/or skinSet
        :param str objectSetType: the type of objectSet, can be 'crtlSet', 'skinSet' or 'all'
        :rtype: None
        :raises: RuntimeError if unable to delete the control set
        :raises: RuntimeError if The controlGroup does not exist
        :raises: ValueError if invalid object type supplied
        """
        # print '_DEBUG_ updateControlGroupSet caller:', inspect.stack()[1][3], ' for cg', self.getControlGroup()
        validObjectSetType = ['ctrlSet', 'skinSet', 'all']
        # test the validity of the inputs
        #
        if isinstance(objectSetType, str) and objectSetType in validObjectSetType:
            if cmds.objExists(self.controlGroup):
                self.updateMembers()  # Update the members of the class so the sets will be synchronized without error before leaving the function

                setTypes = []
                doSetAttributes = []
                if objectSetType == 'ctrlSet' or objectSetType == 'all':
                    setTypes.append('ctrlSet')
                    doSetAttributes.append('doCtrlSet')
                if objectSetType == 'skinSet' or objectSetType == 'all':
                    setTypes.append('skinSet')
                    doSetAttributes.append('doSkinSet')

                for i, setType in enumerate(setTypes):
                    prefix = setType.replace('Set', '')
                    doSetAttribute = doSetAttributes[i]
                    inPlug = cmds.connectionInfo('{0}.{1}'.format(self.controlGroup, setType), sfd=True)
                    if not cmds.objExists(inPlug) and (getattr(self, doSetAttribute) is True):
                        setattr(self, setType, cmds.createNode('objectSet', name=(nameLib.namespace(self.controlGroup) + prefix + '_' + self.name)))  # Create the objectSet and fill the attribute in the class
                        cmds.connectAttr(('{0}.message'.format(getattr(self, setType))), ('{0}.{1}'.format(self.controlGroup, setType)))  # connect the newly created objectSet to the controlGroup
                        # Then we proces the parent relationship
                        #
                        parentObjectSet = self.getFirstParentCreatedSet(setType)
                        if cmds.objExists(parentObjectSet):
                            dgLib.addToSets(getattr(self, setType), parentObjectSet, exclusive=True)
                        # Then we proces the children relationship
                        #
                        childrenObjectSets = self.getFirstChildrenCreatedSet(setType)
                        if len(childrenObjectSets):
                            currentSetDepth = self.getObjectSetDepth(setType)  # get the depth of the newly created objectSet (it matches the depth of the cg
                            if verbose:
                                print 'current set depth: ', currentSetDepth
                            for childObjectSet in childrenObjectSets:
                                if verbose:
                                    print 'ObjectSet: ', childObjectSet
                                childCg = objectSetToControlGroup(childObjectSet)
                                if verbose:
                                    print 'ChildCg: ', childCg
                                parentSets = dgLib.listSets(childObjectSet)  # We know that in the case of controlGroup, the members of a set can only be in one set at once
                                if verbose:
                                    print 'Parent set: ', parentSets
                                parentSetDepth = -1
                                if len(parentSets):
                                    parentCg = objectSetToControlGroup(parentSets[0])
                                    if verbose:
                                        print 'ParentCg: ', parentCg
                                    parentSetDepth = parentCg.getObjectSetDepth(setType)
                                    if verbose:
                                        print 'parent depth: ', parentSetDepth

                                if not dgLib.isMemberOfASet(childObjectSet) or (childCg.isParentedAboveRelative(setType) and parentSetDepth < currentSetDepth):  # isolated set or parented to a node above the current one
                                    dgLib.addToSets(childObjectSet, getattr(self, setType), exclusive=True)

                        # Add this set all the members of the cg below in the hierarchy that are not in an objectSet
                        #
                        cgChildren = self.listRelativesCg(ad=True)
                        if cgChildren:
                            for cgChild in cgChildren:
                                cgChildMembers = cgChild.getMembers()
                                if cgChildMembers:
                                    for cgChildMember in cgChildMembers:
                                        if setType == 'skinSet':
                                            sk = Control(cgChildMember).getNode('sk')
                                            if not cmds.objExists(sk):  # the case of a custom control without nsTpl for example
                                                continue
                                            else:
                                                if not dgLib.isMemberOfASet(sk):
                                                    dgLib.addToSets(sk, getattr(self, setType), exclusive=True)

                                        elif setType == 'ctrlSet':
                                            if not dgLib.isMemberOfASet(cgChildMember):
                                                dgLib.addToSets(cgChildMember, getattr(self, setType), exclusive=True)

                    elif cmds.objExists(inPlug) and (getattr(self, doSetAttribute) is False):
                        objectSet = inPlug.split('.')[0]
                        try:
                            # Before deleting the set, re-parenting the subsets to the parent sets of the sets that is going to be deleted
                            #
                            parentObjectSets = dgLib.listSets(getattr(self, setType))
                            if len(parentObjectSets):
                                childrenObjectSets = dgLib.listMembersOfSet(getattr(self, setType), typ='objectSet')
                                if len(childrenObjectSets):
                                    for childObjectSet in childrenObjectSets:
                                        dgLib.addToSets(childObjectSet, parentObjectSets[0], exclusive=True)

                                # to move the member of the deleted set to the parent set
                                #
                                memberOfSets = dgLib.listMembersOfSet(getattr(self, setType), typ='dagNode')
                                if len(memberOfSets):
                                    for memberOfSet in memberOfSets:
                                        dgLib.addToSets(memberOfSet, parentObjectSets[0], exclusive=True)

                                # get the members of the set that will be deleted and move them in the first existing parent set
                                #
                            # Remove the connection to the controlGroup
                            #
                            cmds.disconnectAttr('{0}.message'.format(objectSet), '{0}.{1}'.format(self.controlGroup, setType))
                            # clean the connections to avoid auto-deletion of controlGroup nodes
                            #
                            otherConnections = cmds.connectionInfo('{0}.message'.format(objectSet), dfs=True) or []
                            if otherConnections:
                                for otherConnection in otherConnections:
                                    cmds.disconnectAttr('{0}.message'.format(objectSet), otherConnection)
                            # Finally delete the set and update the set variable in the ControlGroup object
                            #
                            cmds.delete(objectSet)
                            setattr(self, setType, '')
                        except:
                            raise RuntimeError('[createControlGroupSet] Unable to delete control set')

                # now fill or remove the members
                #
                self.updateSetsMembers(objectSetType)
            else:
                raise RuntimeError('[createControlGroupSet] The node {0} does no more exist'.fomat(self.controlGroup))
        else:
            raise ValueError('[createControlGroupSet] Invalid object type supplied: {0}'.fomat(objectSetType))

    def isMemberOf(self, obj, memberType):
        """check if an object is already a member of the controlGroup's members or templates
        :param str: Maya node name
        :param str: memberType
        :rtype: boolean
        """
        validMemberType = ['members', 'templates']
        isMember = False
        if isinstance(memberType, str) and memberType in validMemberType:
            if cmds.objExists(self.controlGroup):
                if memberType == 'members':
                    if obj in self.members:
                        isMember = True
                elif memberType == 'templates':
                    if obj in self.templates:
                        isMember = True
            else:
                raise RuntimeError('[isMemberOf] The controlGroup {0} does not exist anymore'.format(self.controlGroup))
        else:
            raise RuntimeError('[isMemberOf] The supplied memberType is invalid'.format(memberType))
        return isMember

    def addTemplates(self, nodes):
        """add the supplied nodes to the controlGroup templates, the nodes must be templated before with the Class ControlTemplate
        :param list nodes: The list of templatd nodes
        :return: added nodes
        :rtype: list
        :raises: RuntimeError The nsTpl node is already used by another controlGroup
        :raises: RuntimeError The nsTpl node does not exist anymore
        """
        addedNodes = []
        if cmds.objExists(self.controlGroup):

            if self.isCgASplit():
                raise RuntimeError('[addTemplates] The node {0} is a cg split, and templates must be add to the master cg'.format(self.controlGroup))

            for node in nodes:
                outMessagePlugs = cmds.connectionInfo('{0}.message'.format(node), dfs=True) or []
                alreadyTemplate = False
                if outMessagePlugs:
                    for outMessagePlug in outMessagePlugs:
                        outMessageNode = outMessagePlug.split('.')[0]
                        if outMessageNode == self.controlGroup:
                            alreadyTemplate = True
                            break
                        else:
                            outMessageAttr = attributeLib.baseAttributeName(outMessagePlug)
                            if outMessageAttr == 'templates':  # Check if already templated to another cgGroup
                                if typeLib.ObjectType(outMessageNode).isOfType('controlGroup'):
                                    raise RuntimeError('[addTemplates] The node {0} is already used by another controlGroup {1}'.format(node, outMessageNode))
                                    alreadyTemplate = True
                                    break

                if not alreadyTemplate:
                    idx = attributeLib.getMultiFirstAvailableIndex(self.controlGroup, 'templates')
                    ct = ControlTemplate(node)
                    cmds.connectAttr('{0}.message'.format(node), '{0}.templates[{1}]'.format(self.controlGroup, idx))
                    addedNodes.append(ct)
                else:
                    print('[addTemplates] The node {0} is already a nsTpl of the controlGroup {1}'.format(node, self.controlGroup))
        else:
            raise RuntimeError('[addTemplates] The node {0} does not exist anymore'.format(self.controlGroup))
        # Update the object
        #
        self.updateTemplates()
        return addedNodes

    def removeTemplate(self, template, below=False, removeMember=True, deleteMember=False, progressBar=None):
        """Remove nsTpl nodes from the controlGroup, and optionnaly destroye the corresponding controls
        :param Maya dagNode template: the templates to remove
        :param boolean below: indicate that the hierarchy below the nsTpl as well as the controls will be deleted
        :param boolean removeMember: if the members are built ( root, c, pose, sk) they will be removed from the control group
        :param boolean deleteMember: if the members are built ( root, c, pose, sk) they will be deleted from the Maya scene
        :return: the removed templates
        :rtype: list
        :raises: RuntimeError The controlGroup does not exist anymore
        :raises: RuntimeError Receive index -1 for the control index
        :raises: RuntimeError The root does not exist anymore
        """
        removedTemplates = []
        if cmds.objExists(self.controlGroup) and cmds.objExists(template):
            hierarchyBelow = cmds.listRelatives(template, ad=True, pa=True, type='joint') or []  # Probaly change that if we want to build nsTpl with locators too
            toRemove = [template]
            if below:
                toRemove += hierarchyBelow
            toRemove = dagLib.sortByHierarchyDepth(toRemove, '', True)[::-1]  # sort the hierarchy and reverse it, so from the leaves to the root

            if isinstance(progressBar, QProgressBar):
                progressBar.setMinimum(0)
                progressBar.setMaximum(len(toRemove))
                progressBar.setVisible(True)

            for i, tpl in enumerate(toRemove):  # @UnusedVariable
                if tpl not in removedTemplates:
                    if self.isMemberOf(tpl, 'templates'):
                        index = self.getMemberIndex(tpl, 'templates')
                        if index != -1:
                            ct = ControlTemplate(tpl)
                            controls = ct.getControls(location='all')
                            if removeMember and len(controls):
                                for ctrl in controls:
                                    idx = self.getMemberIndex(ctrl, 'members')
                                    if idx != -1:
                                        memberPlug = '{0}.members[{1}]'.format(self.controlGroup, idx)
                                        if deleteMember:
                                            c = Control(ctrl)
                                            root = c.getNode('root')
                                            if cmds.objExists(root):
                                                if below:
                                                    c.unparentControl(below=below)
                                                else:
                                                    cChildren = c.listRelativesControl(c=True)
                                                    if cChildren:
                                                        cParents = c.listRelativesControl(p=True)
                                                        if cParents:
                                                            for cChild in cChildren:
                                                                cChild.parentControlTo(cParents[0])
                                                        else:  # The control c is directly parented under the rig group
                                                            for cChild in cChildren:
                                                                cChild.unparentControl()

                                                cmds.delete(root)
                                            else:
                                                raise RuntimeError('[removeTemplates] The root {0} does not exist anymore'.format(root))
                                        else:
                                            cmds.disconnectAttr('{0}.message'.format(ctrl), memberPlug)

                                        cmds.removeMultiInstance(memberPlug, b=True)
                                    else:
                                        raise RuntimeError('[removeTemplates] Receive idx -1 for the control {0} index'.format(ctrl))

                            # print 'nsTpl', tpl, (cmds.getAttr('{0}.templates'.format(self), multiIndices=True)), self.getMemberIndex(tpl, 'templates')
                            # re-read the index, because the control group could have been cleanup during the previous iteration, and the indexes are no more valid
                            #
                            index = self.getMemberIndex(tpl, 'templates')
                            templatePlug = '{0}.templates[{1}]'.format(self.controlGroup, index)
                            cmds.disconnectAttr('{0}.message'.format(tpl), templatePlug)
                            cmds.removeMultiInstance(templatePlug, b=True)
                            removedTemplates.append(tpl)

                if isinstance(progressBar, QProgressBar):
                    progressBar.setValue(i)

            if isinstance(progressBar, QProgressBar):
                progressBar.reset()
                progressBar.setVisible(False)
            # reorganize the nsTpl and members multi attributes to avoid hole in the logical indexe
            #
            self.cleanUpMembers('all')
        else:
            raise RuntimeError('[removeTemplates] The controlGroup {0} does not exist anymore'.format(self.controlGroup))

        return removedTemplates

    def removeMember(self, member, below=False, deleteMember=False, removeTemplate=True, progressBar=None):
        """Remove member nodes from the controlGroup, and optionnaly destroye the corresponding nsTpl
        :param maya dagNode member: the member to remove
        :param boolean below: indicate that the hierarchy below the member as well as the nsTpl will be deleted
        :param boolean deleteMember: if the members are built ( root, c, pose, sk) they will be deleted from the Maya scene
        :param boolean removeTemplate: if the member's nsTpl is built, it will be removed from the control group
        :return: the removed templates
        :rtype: list
        :raises: RuntimeError The controlGroup does not exist anymore
        :raises: RuntimeError Receive index -1 for the control index
        :raises: RuntimeError The root does not exist anymore
        :TODO: debug si remove all members, deletion of the last one failed
        """
        removedMembers = []
        if cmds.objExists(self.controlGroup) and cmds.objExists(member) and self.isMemberOf(member, 'members'):
            c = Control(member)
            toRemove = [c]
            if below:
                hierarchyBelow = c.listRelativesControl(ad=True)
                toRemove += hierarchyBelow
            toRemove = dagLib.sortByHierarchyDepth(toRemove, '', True)[::-1]  # sort the hierarchy and reverse it, so from the leaves to the root, here an object is directly use thanx to the __str__ function that return the maya unicode name

            if isinstance(progressBar, QProgressBar):
                progressBar.setMinimum(0)
                progressBar.setMaximum(len(toRemove))
                progressBar.setVisible(True)

            for i, c in enumerate(toRemove):  # @UnusedVariable
                if not isControlObjectInList(c, removedMembers):
                    index = self.getMemberIndex(c.getControl(), 'members')
                    if index != -1:
                        tpl = c.getNode('nsTpl')
                        if removeTemplate and cmds.objExists(tpl):
                            self.removeTemplate(tpl, below=False, removeMember=False, deleteMember=False)
                        # re-read the index, because the control group could have been cleanup during the previous iteration, and the indexes are no more valid
                        #
                        c.unparentControl(below=False)
                        mirrorControl = c.getNode('mirror')
                        if cmds.objExists(mirrorControl):
                            cMirror = Control(mirrorControl)
                            Control.removeNodeIdFromMultis(cMirror.getControl(), 'mirror')
                        index = self.getMemberIndex(c.getControl(), 'members')
                        memberPlug = '{0}.members[{1}]'.format(self.controlGroup, index)
                        cmds.disconnectAttr('{0}.message'.format(c.getControl()), memberPlug)
                        cmds.removeMultiInstance(memberPlug, b=True)
                        # remove from its ctrl and skin sets
                        #
                        ctrlSet = self.getControlSet('ctrlSet')
                        skinSet = self.getControlSet('skinSet')
                        dgLib.removeFromSets(c.getControl(), [ctrlSet, skinSet])
                        root = c.getNode('root')
                        inVis = cmds.connectionInfo(root + '.visibility', sfd=True)
                        if cmds.objExists(inVis):
                            cmds.setAttr(root + '.visibility', lock=False)
                            multdoubleLinear = dgLib.getFirstTypedConnected('multDoubleLinear', '{0}.visibility'.format(root), returnPlug=False, source=True, destination=False, depth=1, verbose=False)
                            if cmds.objExists(multdoubleLinear):
                                cmds.delete(multdoubleLinear)
                            else:
                                cmds.disconnectAttr(inVis, root + '.visibility')
                        elif attributeLib.isPlugConnected('{0}.visibility'.format(member), side=0):
                            inVis = cmds.connectionInfo('{0}.visibility'.format(member), sfd=True)
                            if attributeLib.nodeFromPlug(inVis) == self.controlGroup:  # The controlGroup is connected directly to the control, surely du to a addNodeAsControl
                                cmds.setAttr('{0}.visibility'.format(member), lock=False)
                                cmds.disconnectAttr(inVis, '{0}.visibility'.format(member))

                        if deleteMember:
                            if cmds.objExists(root):
                                try:
                                    cmds.delete(root)
                                except:
                                    raise
                            else:
                                try:
                                    cmds.delete(c.getControl())
                                except:
                                    raise
                        removedMembers.append(c)

                if isinstance(progressBar, QProgressBar):
                    progressBar.setValue(i)

            if isinstance(progressBar, QProgressBar):
                progressBar.reset()
                progressBar.setVisible(False)
            # reorganize the nsTpl and members multi attributes to avoid hole in the logical indexe
            #
            self.cleanUpMembers('all')
        else:
            raise RuntimeError('[removeTemplates] The controlGroup {0} does not exist anymore'.format(self.controlGroup))

        return removedMembers

    def getMemberIndex(self, member, memberType):
        '''
        Retreive the index of a member in the controlGroup
        '''
        validMemberType = ['members', 'templates']
        index = -1
        if isinstance(memberType, str) and memberType in validMemberType:
            if cmds.objExists(self.controlGroup):
                members = []
                if memberType == 'members':
                    members = self.members
                elif memberType == 'templates':
                    members = self.templates

                if member in members:
                    plug = '{0}.{1}'.format(self.controlGroup, memberType)
                    inCx = cmds.listConnections(plug, s=True, d=False, p=True, c=True) or []
                    if inCx:
                        for i in xrange(0, len(inCx), 2):
                            node = attributeLib.nodeFromPlug(inCx[i + 1])
                            if node == member:
                                index = attributeLib.attributeIndexFromPlug(inCx[i], memberType)
                    # index = members.index(member)
            else:
                raise RuntimeError('[getMemberIndex] The controlGroup {0} does not exist anymore'.format(self.controlGroup))
        return index

    def cleanUpMembers(self, memberType):
        '''
        '''
        validMemberType = ['members', 'templates', 'all']
        if cmds.objExists(self.controlGroup):
            if isinstance(memberType, basestring) and memberType in validMemberType:
                attributes = []
                if memberType == 'members':
                    attributes.append('members')
                elif memberType == 'templates':
                    attributes.append('templates')
                elif memberType == 'all':
                    attributes.extend(['members', 'templates'])

                for attribute in attributes:
                    members = cmds.listConnections('{0}.{1}'.format(self.controlGroup, attribute), source=True, destination=False, plugs=True) or []
                    # now break the connections
                    #
                    connections = cmds.listConnections('{0}.{1}'.format(self.controlGroup, attribute), source=True, destination=False, plugs=True, connections=True) or []
                    for i in xrange(0, len(connections), 2):
                        dest = connections[i]
                        source = connections[i + 1]
                        cmds.disconnectAttr(source, dest)

                    indices = cmds.getAttr('{0}.{1}'.format(self.controlGroup, attribute), multiIndices=True) or []
                    # cmds.select(cl=True)
                    for indice in indices:
                        cmds.removeMultiInstance('{0}.{1}[{2}]'.format(self.controlGroup, attribute, indice), b=True)

                    for indice, member in enumerate(members):
                        cmds.connectAttr(member, '{0}.{1}[{2}]'.format(self.controlGroup, attribute, indice))
                # update the object
                #
                self.updateTemplates()
                self.updateMembers()

    @staticmethod
    def createControlAttributes(dagNode):
        """
        create the controls attributes on a dagNode node
        """
        if cmds.objExists(dagNode):
            # Create the attribute to specified that this node is a control
            #
            if not typeLib.ObjectType(dagNode).isOfType('control'):
                typeLib.ObjectType(dagNode).setRigNodeType('control', lockIt=True)

            # Create the description attrs and connect the nsTpl to the first ids
            #
            if not cmds.attributeQuery('nodesId', node=dagNode, exists=True):
                cmds.addAttr(dagNode, ln='nodesId', multi=True, dt='string')

            if not cmds.attributeQuery('nodes', node=dagNode, exists=True):
                cmds.addAttr(dagNode, ln='nodes', multi=True, at='message')
            # Create de bindPose storing attrs
            #
            if not cmds.attributeQuery('bindPoseAttrs', node=dagNode, exists=True):
                cmds.addAttr(dagNode, ln='bindPoseAttrs', multi=True, dt='string')

            if not cmds.attributeQuery('bindPoseValues', node=dagNode, exists=True):
                cmds.addAttr(dagNode, ln='bindPoseValues', multi=True, at='float')

            if cmds.objectType(dagNode, isAType='transform'):
                # if cmds.objectType(dagNode, isAType='joint'):
                if not cmds.attributeQuery('parentScale', node=dagNode, exists=True):
                    parentScaleDefault = True
                    cmds.addAttr(dagNode, ln='parentScale', k=True, at='bool', dv=parentScaleDefault)
                    if not cmds.referenceQuery(dagNode, isNodeReferenced=True) and not cmds.lockNode(dagNode, query=True)[0]:
                        cmds.setAttr('{0}.parentScale'.format(dagNode), cb=True)

                if not cmds.attributeQuery('mirrorSide', node=dagNode, exists=True):
                    cmds.addAttr(dagNode, ln='mirrorSide', at='enum', enumName=':'.join(ControlTemplate.validLocations))
                    defaultSide = ControlTemplate.validLocations.index(getObjectLocation(dagNode, tolerance=.0001))
                    cmds.addAttr(dagNode + '.mirrorSide', edit=True, dv=defaultSide)
                    cmds.setAttr('{0}.mirrorSide'.format(dagNode), defaultSide)
                    if not cmds.referenceQuery(dagNode, isNodeReferenced=True) and not cmds.lockNode(dagNode, query=True)[0]:
                        cmds.setAttr('{0}.mirrorSide'.format(dagNode), lock=True)

                if not cmds.attributeQuery('mirrorType', node=dagNode, exists=True):
                    cmds.addAttr(dagNode, ln='mirrorType', at='enum', enumName=':'.join(ControlTemplate.validMirrorTypes))
                    defaultMirrorType = ControlTemplate.validMirrorTypes.index('none')
                    cmds.addAttr(dagNode + '.mirrorType', edit=True, dv=defaultMirrorType)
                    cmds.setAttr('{0}.mirrorType'.format(dagNode), defaultMirrorType)
                    if not cmds.referenceQuery(dagNode, isNodeReferenced=True) and not cmds.lockNode(dagNode, query=True)[0]:
                        cmds.setAttr('{0}.mirrorType'.format(dagNode), lock=True)

                if not cmds.referenceQuery(dagNode, isNodeReferenced=True) and not cmds.lockNode(dagNode, query=True)[0]:
                    cmds.setAttr('{0}.rotateOrder'.format(dagNode), k=True, cb=True)

            if not cmds.referenceQuery(dagNode, isNodeReferenced=True) and not cmds.lockNode(dagNode, query=True)[0]:
                cmds.setAttr('{0}.visibility'.format(dagNode), cb=True)

    def addControlAttributes(self, obj, ct):
        '''
        '''
        if cmds.objExists(obj) and isinstance(ct, ControlTemplate):
            if cmds.objExists(ct.controlTemplate):

                ControlGroup.createControlAttributes(obj)

                cmds.setAttr('{0}.rotateOrder'.format(obj), cmds.getAttr('{0}.rotateOrder'.format(ct.controlTemplate)))

                parentScaleDefault = True
                if ct.parentScale == 'joint':
                    parentScaleDefault = False
                cmds.setAttr('{0}.parentScale'.format(obj), parentScaleDefault)
                cmds.addAttr(obj + '.parentScale', edit=True, dv=parentScaleDefault)

                cmds.setAttr('{0}.mirrorSide'.format(obj), lock=False)
                cmds.addAttr(obj + '.mirrorSide', edit=True, dv=ControlTemplate.validLocations.index(ct.location))
                cmds.setAttr('{0}.mirrorSide'.format(obj), ControlTemplate.validLocations.index(ct.location), lock=True)

                cmds.setAttr('{0}.mirrorType'.format(obj), lock=False)
                cmds.addAttr(obj + '.mirrorType', edit=True, dv=ControlTemplate.validMirrorTypes.index(ct.mirrorType))
                cmds.setAttr('{0}.mirrorType'.format(obj), ControlTemplate.validMirrorTypes.index(ct.mirrorType), lock=True)

    @staticmethod
    def connectControlToSkin(control, skin):
        '''
        Connect the control object to the skinning joint
        '''
        success = True
        if cmds.objExists(control) and cmds.objExists(skin):
            attributes = ['translate', 'rotate', 'scale', 'shear', 'rotateOrder', 'jointOrient']
            for attr in attributes:
                if cmds.attributeQuery(attr, node=control, exists=True) and cmds.attributeQuery(attr, node=skin, exists=True):
                    pSrc = '{0}.{1}'.format(control, attr)
                    pDst = '{0}.{1}'.format(skin, attr)
                    try:
                        cmds.connectAttr(pSrc, pDst)
                    except:
                        raise
                        success = False
                        continue
        return success

    @staticmethod
    def connectParentScale(control, root):
        '''
        Connect the parentScale attribute (allow a control hierachy to scame or not with its parent) to the segmentScaleCompensate of the root joint
        '''
        success = True
        if cmds.objExists(control) and cmds.objExists(root):
            if cmds.attributeQuery('parentScale', node=control, exists=True):
                if not attributeLib.isPlugConnected('{0}.segmentScaleCompensate'.format(root), 0) and not cmds.getAttr('{0}.segmentScaleCompensate'.format(root), lock=True):
                    reverseNode = cmds.createNode('reverse')
                    cmds.connectAttr('{0}.parentScale'.format(control), '{0}.inputX'.format(reverseNode))
                    cmds.connectAttr('{0}.outputX'.format(reverseNode), '{0}.segmentScaleCompensate'.format(root))
                else:
                    success = False
            else:
                success = False
        else:
            success = False

        return success

    def getFirstBuiltParent(self, obj):
        """From a built control, search its built parent by searching in the nsTpl hierachy
        :param Control or dagNode: the supplied control is of type Control (handle by the class Control) or a Maya transform Node
        :return: The built parent
        :rtype: list
        :raises: ValueError The supplied node does not exist anymore or is not of type control, or a Control object has not been passed
        :raises: RuntimeError Unable to find the matching nsTpl node
        """
        built = []
        if isinstance(obj, Control) and cmds.objExists(obj.control):  # check if a Control has been passed
            c = obj
        elif typeLib.ObjectType(obj).isOfType('control'):  # Check if a maya node has been passed and test its type as well
            c = Control(obj)
        else:
            raise ValueError('[getFirstBuiltParent] The supplied node does not exist anymore or is not of type control, or a Control object has not been passed')

        template = c.getNode('nsTpl')  # Return a Maya node
        if cmds.objExists(template):
            found = False
            while(not found):
                parents = cmds.listRelatives(template, pa=True, p=True, type='transform') or []
                if parents:
                    if typeLib.ObjectType(parents[0]).isOfType('controlTemplate'):
                        ct = ControlTemplate(parents[0])
                        if ct.isBuilt:
                            if ct.isControlBuilt(c.mirrorSide):  # if we found control built on the same side
                                built = ct.getControls(c.mirrorSide)
                                found = True
                            elif ct.isControlBuilt():  # else we take all the locations
                                side = ControlTemplate.validLocations[3]
                                built = ct.getControls(side)
                                if built:
                                    found = True
                                else:
                                    template = parents[0]
                            else:
                                template = parents[0]
                        else:
                            template = parents[0]
                    else:
                        template = parents[0]
                else:
                    break
        else:
            raise RuntimeError('[getFirstBuiltParent] Unable to find the matching nsTpl node')

        if built:
            return built[0]
        return None

    def buildControls(self, verbose=False, progressBar=None):
        '''
        Build all the controls based on the class's templates
        '''
        createdControls = []
        if cmds.objExists(self.controlGroup):

            if self.isCgASplit():
                raise RuntimeError("[buildControls] The node {0} is a cg split, and can't be built".format(self.controlGroup))

            if len(self.templates):
                sortedTemplates = dagLib.sortByHierarchyDepth(self.templates, 'dagNode', traverse=True)
                if isinstance(progressBar, QProgressBar):
                    progressBar.setMinimum(0)
                    progressBar.setMaximum(len(sortedTemplates))
                    progressBar.setVisible(True)
                count = 0
                for template in sortedTemplates:
                    if cmds.objExists(template):
                        ct = ControlTemplate(template)
                        if not ct.isControlBuilt():
                            if ct.isBuilt:
                                print ct, ' -> controls on both sides ', ct.location, ' and ', ct.inverseLocation(ct.location), " doesn't exist"
                                try:
                                    builtControls = self.createControl(template, side='bothSide', verbose=False)
                                    if builtControls:
                                        createdControls.extend(builtControls)
                                except:
                                    raise
                        else:  # The control is already built, we will check the hierarchy to verify it's ok based on the tpl hierarchy
                            existingControls = ct.getControls(ct.location)  # search for the side of the nsTpl
                            if existingControls:
                                if verbose:
                                    print ct, ' -> control on side ', ct.location, ' exists'
                                    print '\tUpdating hierarchy...'

                                c = Control(existingControls[0])
                                parent = self.getFirstBuiltParent(c)
                                if parent:
                                    cParent = Control(parent)
                                    if isinstance(cParent, Control):
                                        c.parentControlTo(cParent)

                                # Update the transformations on the root
                                #
                                if verbose:
                                    print '\tUpdating matrix...'

                                skinClusters = c.getConnectedSkinClusters()
                                riggingLib.setSkinClusterInMoveJointsMode(skinClusters, state=True)

                                root = c.getNode('root')
                                xform = dagLib.getTransformationsInSpace(template, root)
                                try:
                                    cmds.setAttr('{0}.translate'.format(root), xform[0][0], xform[0][1], xform[0][2], type='double3')
                                    cmds.setAttr('{0}.jointOrient'.format(root), .0, .0, .0, type='double3')
                                    cmds.setAttr('{0}.rotate'.format(root), xform[1][0], xform[1][1], xform[1][2], type='double3')
                                    cmds.setAttr('{0}.scale'.format(root), xform[2][0], xform[2][1], xform[2][2], type='double3')
                                    cmds.setAttr('{0}.shear'.format(root), xform[3][0], xform[3][1], xform[3][2], type='double3')

                                    # Write the global direction of the joint
                                    #
                                    dagLib.writeNodeAxis(c.getControl(), verbose=False)

                                    # here transfert rotation to the jointOrient
                                    #
                                    skeletonLib.rotateToJointOrient(root)
                                except:
                                    pass
                                finally:
                                    riggingLib.setSkinClusterInMoveJointsMode(skinClusters, state=False)
                            else:
                                if verbose:
                                    print ct, ' -> control on side ', ct.location, 'does not exist'

                                builtControls = self.createControl(template, side='templateSide', verbose=False)
                                if builtControls:
                                    createdControls.extend(builtControls)

                            isMirrored = ct.isMirrored
                            if isMirrored:
                                existingControls = ct.getControls(ct.inverseLocation(ct.location))
                                if existingControls:
                                    if verbose:
                                        print ct, ' -> control on side ', ct.inverseLocation(ct.location), ' exists'
                                        print '\tUpdating hierarchy...'

                                    cMirror = Control(existingControls[0])
                                    mirrorParent = self.getFirstBuiltParent(cMirror)
                                    if mirrorParent:
                                        cMirrorParent = Control(mirrorParent)
                                        if isinstance(cMirrorParent, Control):
                                            cMirror.parentControlTo(cMirrorParent)

                                    # Update the transformations on the root
                                    #
                                    if verbose:
                                        print '\tUpdating matrix...'

                                    skinClusters = cMirror.getConnectedSkinClusters()
                                    riggingLib.setSkinClusterInMoveJointsMode(skinClusters, state=True)
                                    # Creation of a dummy joint to be sur that the world transform will be retreive especially for the scale with the shear
                                    #
                                    tmpRoot = cmds.createNode('joint')
                                    rotateOrder = cmds.getAttr('{0}.rotateOrder'.format(existingControls[0]))
                                    cmds.setAttr('{0}.rotateOrder'.format(tmpRoot), rotateOrder)
                                    xform = dagLib.getTransformations(template, space='world')

                                    cmds.setAttr('{0}.translate'.format(tmpRoot), xform[0][0], xform[0][1], xform[0][2], type='double3')
                                    cmds.setAttr('{0}.rotate'.format(tmpRoot), xform[1][0], xform[1][1], xform[1][2], type='double3')
                                    cmds.setAttr('{0}.scale'.format(tmpRoot), xform[2][0], xform[2][1], xform[2][2], type='double3')
                                    cmds.setAttr('{0}.shear'.format(tmpRoot), xform[3][0], xform[3][1], xform[3][2], type='double3')

                                    # Write the global direction of the joint
                                    #
                                    dagLib.writeNodeAxis(tmpRoot, verbose=False)

                                    mirrorType = ct.mirrorType
                                    tmpMirrorRoot = ''

                                    if 'transform' == mirrorType:
                                        tmpMirrorRoot = cmds.mirrorJoint(tmpRoot, mirrorYZ=True)[0]
                                        # new method
                                        #
                                        mirrorRootMirrorMatrix = dagLib.rotateMatrixFromNodeAxis(tmpRoot, symetryAxis='x', verbose=False)
                                        mirrorWorldEulerRotation = om.MTransformationMatrix(mirrorRootMirrorMatrix).rotation()
                                        mirrorWorldEulerRotation.reorderIt(rotateOrder)
                                        mirrorWorldRot = [math.degrees(mirrorWorldEulerRotation.x), math.degrees(mirrorWorldEulerRotation.y), math.degrees(mirrorWorldEulerRotation.z)]
                                        skeletonLib.jointOrientToRotate(tmpMirrorRoot)
                                        # cmds.xform(tmpMirrorRoot, a=True, ws=True, ro=[mirrorWorldRot[0], mirrorWorldRot[1], mirrorWorldRot[2]])
                                        cmds.setAttr('{0}.rotate'.format(tmpMirrorRoot), mirrorWorldRot[0], mirrorWorldRot[1], mirrorWorldRot[2], type='double3')
                                        skeletonLib.rotateToJointOrient(tmpMirrorRoot)
                                        # Write the global direction of the joint
                                        #
                                        dagLib.writeNodeAxis(tmpMirrorRoot, verbose=False)
                                        # Mirror the shear
                                        #
                                        mirrorShearMatrix = dagLib.shearMatrixFromNodeAxis(tmpRoot, symetryAxis='x', verbose=False)
                                        mirrorWorldShear = om.MTransformationMatrix(mirrorShearMatrix).shear(om.MSpace.kTransform)
                                        cmds.setAttr('{0}.shear'.format(tmpMirrorRoot), mirrorWorldShear[0], mirrorWorldShear[1], mirrorWorldShear[2], type='double3')
                                        cmds.delete(tmpRoot)
                                    elif 'joint' == mirrorType:
                                        tmpMirrorRoot = cmds.mirrorJoint(tmpRoot, mirrorBehavior=True, mirrorYZ=True)[0]
                                        # Write the global direction of the joint
                                        #
                                        dagLib.writeNodeAxis(tmpMirrorRoot, verbose=False)
                                        cmds.delete(tmpRoot)
                                    elif 'orientation' == mirrorType:  # For the specular by example
                                        # Write the global direction of the joint
                                        #
                                        dagLib.writeNodeAxis(tmpRoot, verbose=False)
                                        tmpMirrorRoot = cmds.mirrorJoint(tmpRoot, mirrorYZ=True)[0]
                                        cmds.delete(tmpRoot)

                                    mirrorRoot = cMirror.getNode('root')
                                    xform = dagLib.getTransformationsInSpace(tmpMirrorRoot, mirrorRoot)
                                    cmds.delete(tmpMirrorRoot)
                                    try:
                                        cmds.setAttr('{0}.translate'.format(mirrorRoot), xform[0][0], xform[0][1], xform[0][2], type='double3')
                                        cmds.setAttr('{0}.jointOrient'.format(mirrorRoot), .0, .0, .0, type='double3')
                                        cmds.setAttr('{0}.rotate'.format(mirrorRoot), xform[1][0], xform[1][1], xform[1][2], type='double3')
                                        cmds.setAttr('{0}.scale'.format(mirrorRoot), xform[2][0], xform[2][1], xform[2][2], type='double3')
                                        cmds.setAttr('{0}.shear'.format(mirrorRoot), xform[3][0], xform[3][1], xform[3][2], type='double3')

                                        # Write the global direction of the joint
                                        #
                                        dagLib.writeNodeAxis(cMirror.getControl(), verbose=False)

                                        # here transfert rotation to the jointOrient
                                        #
                                        skeletonLib.rotateToJointOrient(mirrorRoot)
                                    except:
                                        pass
                                    finally:
                                        riggingLib.setSkinClusterInMoveJointsMode(skinClusters, state=False)
                                else:
                                    if verbose:
                                        print ct, ' -> control on side ', ct.inverseLocation(ct.location), 'does not exist'
                                    builtControls = self.createControl(template, side='oppositeSide', verbose=False)
                                    if builtControls:
                                        createdControls.extend(builtControls)

                    else:
                        raise RuntimeError('[createControls] The controlTemplate {0} does not exist anymore'.format(template))

                    count += 1
                    if isinstance(progressBar, QProgressBar):
                        progressBar.setValue(count)

                if isinstance(progressBar, QProgressBar):
                    progressBar.reset()
                    progressBar.setVisible(False)
                # in case of a partial reconstruction of the controls we need to fix lost mirror connections
                #
                self.restoreMirrorConnections(verbose=verbose)
                # Here clean the hierarchy and create the rig group if necessary
                #
                cmds.hide(self.tplGroup)
                self.updateMembers()
                if self.isCgSplittable() and self.isCgSplitted():
                    self.updateSplits()
                # Update the control sets
                #
                self.updateControlGroupSet('all')
            else:
                raise RuntimeWarning('[createControls] No templates to build for the controlGroup {0}'.format(self.controlGroup))
        else:
            raise RuntimeError('[createControls] The controlGroup {0} does not exist anymore'.format(self.controlGroup))

    def restoreMirrorConnections(self, verbose=False):
        """If only missing controls are rebuilt, we must found their mirror and restore the mirror connections between the two controls so we can have the flip and mirror
        functions available
        """
        members = self.getMembers()
        if len(members):
            for i in xrange(0, len(members)):
                ctrl = Control(members[i])
                controlName = ctrl.getControl()
                mirrorSide = ctrl.mirrorSide
                if mirrorSide != 'middle' and mirrorSide != 'none':
                    mirrorCtrl = ctrl.getNode('mirror')
                    if not cmds.objExists(mirrorCtrl):
                        oppositeSide = ControlTemplate.inverseLocation(mirrorSide)
                        baseName = nameLib.NameParser(controlName).getBaseName()
                        nameIndex = nameLib.NameParser(controlName).getNameIndex()
                        baseName += nameIndex
                        for j in xrange(i, len(members)):
                            otherCtrl = Control(members[j])
                            otherControlName = otherCtrl.getControl()
                            otherBaseName = nameLib.NameParser(otherControlName).getBaseName()
                            otherNameIndex = nameLib.NameParser(otherControlName).getNameIndex()
                            otherBaseName += otherNameIndex
                            if baseName == otherBaseName:
                                otherMirrorSide = otherCtrl.mirrorSide
                                if oppositeSide == otherMirrorSide:
                                    Control.setNodeIdToMultis(ctrl.getControl(), otherControlName, 'mirror')
                                    Control.setNodeIdToMultis(otherCtrl.getControl(), controlName, 'mirror')
                                    if verbose:
                                        print 'Restoring mirror connections between', controlName, 'and', otherControlName

    def createControl(self, controlTemplate, side='bothSide', verbose=False):
        """Create an FK control
        :param Maya DagNode controlTemplate: the joint templated
        :param str side: which side is built, templateSide: the same nsTpl's side, bothSide: the two side, oppositeSide: the opposite side of the nsTpl
        :param boolean varbose: to print debug informations
        :raises: ValueError invalid side supplied
        :TODO: Normalized the scale
        :TODO: Replace attributeLib.getMultiFirstAvailableIndex by static method in Control: Control.setNodeIdToMultis
        """
        validSides = ['templateSide', 'bothSide', 'oppositeSide']

        if not cmds.objExists(controlTemplate):
            raise ValueError('[createControl] Invalid nsTpl {0} supplied'.format(controlTemplate))
            return None

        if side not in validSides:
            raise ValueError('[createControl] Invalid side {0} supplied'.format(side))
            return None

        ct = ControlTemplate(controlTemplate)
        if ct.isBuilt:
            baseName = ct.baseName
            index = ct.index
            rootPrefix = ct.rootPrefix
            controlPrefix = ct.controlPrefix
            skPrefix = ct.skPrefix
            location = ct.locationToSuffix(ct.location)
            inverseLocation = ct.locationToSuffix(ct.inverseLocation(ct.location))
            isMirrored = ct.isMirrored
            mirrorType = ct.mirrorType
            rotateOrder = ct.validRotateOrders.index(ct.rotateOrder)
            addToCtrlSet = ct.addToCtrlSet
            addToSkinSet = ct.addToSkinSet
            iconType = ct.iconType
            mirrorType = ct.mirrorType
            controlTemplate = ct.controlTemplate

            rootName = rootPrefix + '_' + baseName + index + location
            if side == 'oppositeSide':
                rootName = rootPrefix + '_' + baseName + index + inverseLocation
            root = cmds.createNode('joint', name=rootName)

            cmds.setAttr('{0}.drawStyle'.format(root), 2)  # Draw style is None by default
            cmds.setAttr('{0}.radius'.format(root), 0)
            cmds.setAttr('{0}.rotateOrder'.format(root), rotateOrder)
            # Creation of a dummy to be sur that the world transform will be retreive especially for the scale with the shear
            #
            dummy = cmds.createNode('transform', name=('dummy_{0}'.format(ct.controlTemplate)))
            cmds.setAttr('{0}.rotateOrder'.format(dummy), rotateOrder)
            dummy = cmds.parent(dummy, ct.controlTemplate, relative=True)[0]
            dummy = cmds.parent(dummy, world=True, a=True)[0]

            worldPos = cmds.getAttr('{0}.translate'.format(dummy))[0]
            worldRot = cmds.getAttr('{0}.rotate'.format(dummy))[0]
            worldScl = cmds.getAttr('{0}.scale'.format(dummy))[0]
            worldShr = cmds.getAttr('{0}.shear'.format(dummy))[0]

            skeletonLib.rotateToJointOrient(root)

            # here normalize the scale
            # Create the attribute to specified that this node is a control root
            #
            typeLib.ObjectType(root).setRigNodeType('root', lockIt=True)
            # Set the world transformations on the root previously created
            #
            cmds.setAttr('{0}.translate'.format(root), worldPos[0], worldPos[1], worldPos[2], type='double3')
            cmds.setAttr('{0}.rotate'.format(root), worldRot[0], worldRot[1], worldRot[2], type='double3')
            cmds.setAttr('{0}.scale'.format(root), worldScl[0], worldScl[1], worldScl[2], type='double3')
            cmds.setAttr('{0}.shear'.format(root), worldShr[0], worldShr[1], worldShr[2], type='double3')

            if cmds.objExists(dummy):
                cmds.delete(dummy)

            # copy the global direction of the joint
            #
            # dagLib.writeNodeAxis(root, verbose=False)
            dagLib.copyNodeAxis(controlTemplate, root)

            if side == 'oppositeSide':
                if 'transform' == mirrorType:
                    # new method
                    #
                    oppositeSideRoot = cmds.mirrorJoint(root, mirrorYZ=True)[0]
                    oppositeSideRootMatrix = dagLib.rotateMatrixFromNodeAxis(root, symetryAxis='x', verbose=False)
                    oppositeSideRootWorldEulerRotation = om.MTransformationMatrix(oppositeSideRootMatrix).rotation()
                    oppositeSideRootWorldEulerRotation.reorderIt(rotateOrder)
                    oppositeSideRootWorldRot = [math.degrees(oppositeSideRootWorldEulerRotation.x), math.degrees(oppositeSideRootWorldEulerRotation.y), math.degrees(oppositeSideRootWorldEulerRotation.z)]
                    skeletonLib.jointOrientToRotate(oppositeSideRoot)
                    # cmds.xform(oppositeSideRoot, a=True, ws=True, ro=[oppositeSideRootWorldRot[0], oppositeSideRootWorldRot[1], oppositeSideRootWorldRot[2]])
                    cmds.setAttr('{0}.rotate'.format(oppositeSideRoot), oppositeSideRootWorldRot[0], oppositeSideRootWorldRot[1], oppositeSideRootWorldRot[2], type='double3')
                    skeletonLib.rotateToJointOrient(oppositeSideRoot)
                    # Mirror the shear
                    #
                    oppositeSideRootShearMatrix = dagLib.shearMatrixFromNodeAxis(root, symetryAxis='x', verbose=False)
                    oppositeSideRootWorldShear = om.MTransformationMatrix(oppositeSideRootShearMatrix).shear(om.MSpace.kTransform)
                    cmds.setAttr('{0}.shear'.format(oppositeSideRoot), oppositeSideRootWorldShear[0], oppositeSideRootWorldShear[1], oppositeSideRootWorldShear[2], type='double3')
                    cmds.delete(root)
                    root = cmds.rename(oppositeSideRoot, rootName)
                    # Write the global direction of the joint
                    #
                    # dagLib.writeNodeAxis(root, verbose=False)
                    dagLib.copyNodeAxis(controlTemplate, root)
                elif 'joint' == mirrorType:
                    oppositeSideRoot = cmds.mirrorJoint(root, mirrorBehavior=True, mirrorYZ=True, searchReplace=[location, inverseLocation])[0]
                    cmds.delete(root)
                    root = cmds.rename(oppositeSideRoot, rootName)
                    # Write the global direction of the joint
                    #
                    dagLib.writeNodeAxis(root, verbose=False)
                elif 'orientation' == mirrorType:  # For the specular by example
                    oppositeSideRoot = cmds.mirrorJoint(root, mirrorYZ=True, searchReplace=[location, inverseLocation])[0]
                    cmds.delete(root)
                    root = cmds.rename(oppositeSideRoot, rootName)
                    # Write the global direction of the joint
                    #
                    dagLib.writeNodeAxis(root, verbose=False)

            # Here we keep the scale so we can have non uniform deformations like in the eyes
            # By freezing the matrix, we have the rotation transferred to the jointOrient
            #
            cmds.makeIdentity(root, apply=True, t=False, r=True, s=False)
            # connect the cgGroup members visibility attrs to the root joint
            #
            cmds.connectAttr('{0}.membersVisibility'.format(self.controlGroup), '{0}.visibility'.format(root))
            # Creation of the mirror root
            #
            mirroredRoot = ''
            if isMirrored and side == 'bothSide':
                if verbose:
                    print('\tMirrorType: {0}'.format(mirrorType))
                if 'transform' == mirrorType:
                    mirroredRoot = cmds.mirrorJoint(root, mirrorYZ=True, searchReplace=[location, inverseLocation])[0]
                    # new method
                    #
                    mirrorRootMirrorMatrix = dagLib.rotateMatrixFromNodeAxis(root, symetryAxis='x', verbose=False)
                    mirrorWorldEulerRotation = om.MTransformationMatrix(mirrorRootMirrorMatrix).rotation()
                    mirrorWorldEulerRotation.reorderIt(rotateOrder)
                    mirrorWorldRot = [math.degrees(mirrorWorldEulerRotation.x), math.degrees(mirrorWorldEulerRotation.y), math.degrees(mirrorWorldEulerRotation.z)]
                    skeletonLib.jointOrientToRotate(mirroredRoot)
                    # cmds.xform(mirroredRoot, a=True, ws=True, ro=[mirrorWorldRot[0], mirrorWorldRot[1], mirrorWorldRot[2]])
                    cmds.setAttr('{0}.rotate'.format(mirroredRoot), mirrorWorldRot[0], mirrorWorldRot[1], mirrorWorldRot[2], type='double3')

                    ###########################################################
                    # if mirroredRoot == 'root_eyeBall_R':
                    #     print '_DEBUG_:', mirroredRoot, mirrorWorldRot
                    #     return
                    ###########################################################
                    skeletonLib.rotateToJointOrient(mirroredRoot)
                    # Write the global direction of the joint
                    #
                    dagLib.copyNodeAxis(root, mirroredRoot)
                    # Mirror the shear
                    #
                    mirrorShearMatrix = dagLib.shearMatrixFromNodeAxis(root, symetryAxis='x', verbose=False)
                    mirrorWorldShear = om.MTransformationMatrix(mirrorShearMatrix).shear(om.MSpace.kTransform)
                    cmds.setAttr('{0}.shear'.format(mirroredRoot), mirrorWorldShear[0], mirrorWorldShear[1], mirrorWorldShear[2], type='double3')
                elif 'joint' == mirrorType:
                    mirroredRoot = cmds.mirrorJoint(root, mirrorBehavior=True, mirrorYZ=True, searchReplace=[location, inverseLocation])[0]
                    # Write the global direction of the joint
                    #
                    dagLib.writeNodeAxis(mirroredRoot, verbose=False)
                elif 'orientation' == mirrorType:  # For the specular by example
                    mirroredRoot = cmds.mirrorJoint(root, mirrorYZ=True, searchReplace=[location, inverseLocation])[0]
                    # Write the global direction of the joint
                    #
                    dagLib.writeNodeAxis(mirroredRoot, verbose=False)

                cmds.setAttr('{0}.drawStyle'.format(mirroredRoot), 2)
                cmds.setAttr('{0}.radius'.format(mirroredRoot), 0)
                cmds.setAttr('{0}.rotateOrder'.format(mirroredRoot), rotateOrder)
                # Create the attribute to specified that this node is a control root
                #
                typeLib.ObjectType(mirroredRoot).setRigNodeType('root', lockIt=True)
                # connect the cgGroup members visibility attrs to the root joint
                #
                cmds.connectAttr('{0}.membersVisibility'.format(self.controlGroup), '{0}.visibility'.format(mirroredRoot))
            # Creation of the control
            #
            buildType = ct.builtType
            ctrlName = controlPrefix + '_' + baseName + index + location
            if side == 'oppositeSide':
                ctrlName = controlPrefix + '_' + baseName + index + inverseLocation
            control = ''
            mirroredControl = ''
            if 'transform' == buildType:
                control = cmds.createNode('transform', name=ctrlName, parent=root)
            elif 'joint' == buildType:
                control = cmds.createNode('joint', name=ctrlName, parent=root)
                cmds.setAttr('{0}.segmentScaleCompensate'.format(control), False, lock=True)
                cmds.setAttr('{0}.drawStyle'.format(control), 0)
                cmds.setAttr('{0}.radius'.format(control), 0)
            cmds.setAttr('{0}.rotateOrder'.format(control), rotateOrder)

            # Write the global direction of the joint
            #
            dagLib.copyNodeAxis(root, control)

            # Tune the displayOverrides
            #
            if side != 'oppositeSide':
                riggingLib.setDisplayOverrides(control, enable=True, displayType='Normal', levelOfDetail='Full', color=ct.locationsColorIndexes[ct.validLocations.index(ct.location)])
            else:
                riggingLib.setDisplayOverrides(control, enable=True, displayType='Normal', levelOfDetail='Full', color=ct.locationsColorIndexes[ct.validLocations.index(ct.inverseLocation(ct.location))])
            # Add to the controlSet
            # ['ctrlSet', 'skinSet']
            ctrlSet = self.getControlSet('ctrlSet')
            if cmds.objExists(ctrlSet) and self.doCtrlSet and addToCtrlSet:
                cmds.sets(control, forceElement=ctrlSet)
            # Create the attribute to specified that this node is a control
            #
            # Add the attributes
            #
            self.addControlAttributes(control, ct)
            cmds.setAttr('{0}.visibility'.format(control), cb=True)

            if side == 'oppositeSide':
                # This node is on the opposite side, immediatly, we set its mirrorSide to the opposite of the master control
                #
                cmds.setAttr('{0}.mirrorSide'.format(control), lock=False)
                cmds.setAttr('{0}.mirrorSide'.format(control), ControlTemplate.validInverseLocations.index(ct.location))
                cmds.setAttr('{0}.mirrorSide'.format(control), lock=True)

            # Connection to the cgGroup
            #
            idx = attributeLib.getMultiFirstAvailableIndex(self.controlGroup, 'members')
            cmds.connectAttr('{0}.message'.format(control), '{0}.members[{1}]'.format(self.controlGroup, idx))
            # Connect the rotateOrders
            #
            cmds.connectAttr('{0}.rotateOrder'.format(control), '{0}.rotateOrder'.format(root))
            # Handle the display of this control (shape, handle) based on the nsTpl attribute iconType
            #
            if addToCtrlSet:
                if side == 'oppositeSide':
                    ControlGroup.addShapeToControl(control, controlTemplate, iconType, mirrorType, mirror=True)
                else:
                    ControlGroup.addShapeToControl(control, controlTemplate, iconType, mirrorType, mirror=False)

            # search empty index to connect the nsTpl
            #
            idx = attributeLib.getMultiFirstAvailableIndex(control, 'nodesId')
            cmds.setAttr('{0}.nodesId[{1}]'.format(control, idx), 'nsTpl', type='string')
            cmds.connectAttr('{0}.message'.format(ct.controlTemplate), '{0}.nodes[{1}]'.format(control, idx))
            # search empty index to connect the root previously created
            #
            idx = attributeLib.getMultiFirstAvailableIndex(control, 'nodesId')
            cmds.setAttr('{0}.nodesId[{1}]'.format(control, idx), 'root', type='string')
            cmds.connectAttr('{0}.message'.format(root), '{0}.nodes[{1}]'.format(control, idx))
            # connection of the parentScale attribute
            #
            ControlGroup.connectParentScale(control, root)
            if isMirrored and side == 'bothSide':
                if 'transform' == buildType:
                    mirroredControl = cmds.createNode('transform', name=ctrlName.replace(location, inverseLocation), parent=mirroredRoot)
                elif 'joint' == buildType:
                    mirroredControl = cmds.createNode('joint', name=ctrlName.replace(location, inverseLocation), parent=mirroredRoot)
                    cmds.setAttr('{0}.segmentScaleCompensate'.format(mirroredControl), False, lock=True)
                    cmds.setAttr('{0}.drawStyle'.format(mirroredControl), 0)
                    cmds.setAttr('{0}.radius'.format(mirroredControl), 0)
                cmds.setAttr('{0}.rotateOrder'.format(mirroredControl), rotateOrder)

                # Write the global direction of the joint
                #
                dagLib.copyNodeAxis(mirroredRoot, mirroredControl)
                # Tune the displayOverrides
                #
                riggingLib.setDisplayOverrides(mirroredControl, enable=True, displayType='Normal', levelOfDetail='Full', color=ct.locationsColorIndexes[ct.validLocations.index(ct.inverseLocation(ct.location))])
                # Add to the controlSet
                # ['ctrlSet', 'skinSet']
                ctrlSet = self.getControlSet('ctrlSet')
                if cmds.objExists(ctrlSet) and self.doCtrlSet and addToCtrlSet:
                    cmds.sets(mirroredControl, forceElement=ctrlSet)
                # Create the attribute to specified that this node is a control
                #
                # Add the attributes
                #
                self.addControlAttributes(mirroredControl, ct)
                cmds.setAttr('{0}.visibility'.format(mirroredControl), cb=True)
                # This node is a mirror, immediatly, we set its mirrorSide to the opposite of the master control
                #
                cmds.setAttr('{0}.mirrorSide'.format(mirroredControl), lock=False)
                cmds.setAttr('{0}.mirrorSide'.format(mirroredControl), ControlTemplate.validInverseLocations.index(ct.location))
                cmds.setAttr('{0}.mirrorSide'.format(mirroredControl), lock=True)
                # Connect the rotateOrders
                #
                cmds.connectAttr('{0}.rotateOrder'.format(mirroredControl), '{0}.rotateOrder'.format(mirroredRoot))
                # Handle the display of this mirrored control (shape, handle) based on the nsTpl attribute iconType
                #
                if addToCtrlSet:
                    ControlGroup.addShapeToControl(mirroredControl, controlTemplate, iconType, mirrorType, mirror=True)
                # Connections to the control
                #
                # search empty index to connect the nsTpl
                #
                idx = attributeLib.getMultiFirstAvailableIndex(mirroredControl, 'nodesId')
                cmds.setAttr('{0}.nodesId[{1}]'.format(mirroredControl, idx), 'nsTpl', type='string')
                cmds.connectAttr('{0}.message'.format(ct.controlTemplate), '{0}.nodes[{1}]'.format(mirroredControl, idx))
                # search empty index to connect the root
                #
                idx = attributeLib.getMultiFirstAvailableIndex(mirroredControl, 'nodesId')
                cmds.setAttr('{0}.nodesId[{1}]'.format(mirroredControl, idx), 'root', type='string')
                cmds.connectAttr('{0}.message'.format(mirroredRoot), '{0}.nodes[{1}]'.format(mirroredControl, idx))
                # connection of the parentScale attribute
                #
                ControlGroup.connectParentScale(mirroredControl, mirroredRoot)
                # Mirror infos
                #
                idx = attributeLib.getMultiFirstAvailableIndex(control, 'nodesId')
                cmds.setAttr('{0}.nodesId[{1}]'.format(control, idx), 'mirror', type='string')
                cmds.connectAttr('{0}.message'.format(mirroredControl), '{0}.nodes[{1}]'.format(control, idx))

                idx = attributeLib.getMultiFirstAvailableIndex(mirroredControl, 'nodesId')
                cmds.setAttr('{0}.nodesId[{1}]'.format(mirroredControl, idx), 'mirror', type='string')
                cmds.connectAttr('{0}.message'.format(control), '{0}.nodes[{1}]'.format(mirroredControl, idx))
                # Connection to the cgGroup
                #
                idx = attributeLib.getMultiFirstAvailableIndex(self.controlGroup, 'members')
                cmds.connectAttr('{0}.message'.format(mirroredControl), '{0}.members[{1}]'.format(self.controlGroup, idx))

            # Creation of the skin joint
            #
            skinName = skPrefix + '_' + baseName + index + location
            if side == 'oppositeSide':
                skinName = skPrefix + '_' + baseName + index + inverseLocation
            sk = cmds.createNode('joint', name=skinName, parent=root)
            nameLib.setLabelsToJoints([sk])
            cmds.setAttr('{0}.segmentScaleCompensate'.format(sk), False, lock=True)
            if addToSkinSet:
                cmds.setAttr('{0}.drawStyle'.format(sk), 0)
            else:
                cmds.setAttr('{0}.drawStyle'.format(sk), 2)  # Hide the joint

            # Write the global direction of the joint
            #
            dagLib.copyNodeAxis(control, sk)

            # Add to the controlSet
            # ['ctrlSet', 'skinSet']
            #
            skinSet = self.getControlSet('skinSet')
            if cmds.objExists(skinSet) and self.doSkinSet and addToSkinSet:
                cmds.sets(sk, forceElement=skinSet)
            # Create the attribute to specified that this node is a skinjoint
            #
            typeLib.ObjectType(sk).setRigNodeType('skin', lockIt=True)
            ControlGroup.connectControlToSkin(control, sk)
            # Connections of the sk to the control
            #
            idx = attributeLib.getMultiFirstAvailableIndex(control, 'nodesId')
            cmds.setAttr('{0}.nodesId[{1}]'.format(control, idx), 'sk', type='string')
            cmds.connectAttr('{0}.message'.format(sk), '{0}.nodes[{1}]'.format(control, idx))
            mirroredSk = ''
            if isMirrored and side == 'bothSide':
                mirroredSk = cmds.createNode('joint', name=skinName.replace(location, inverseLocation), parent=mirroredRoot)
                nameLib.setLabelsToJoints([mirroredSk])
                cmds.setAttr('{0}.segmentScaleCompensate'.format(mirroredSk), False, lock=True)
                cmds.setAttr('{0}.drawStyle'.format(mirroredSk), 0)
                if addToSkinSet:
                    cmds.setAttr('{0}.drawStyle'.format(mirroredSk), 0)
                else:
                    cmds.setAttr('{0}.drawStyle'.format(mirroredSk), 2)  # Hide the joint

                # Write the global direction of the joint
                #
                dagLib.copyNodeAxis(mirroredControl, mirroredSk)

                # Add to the controlSet
                # ['ctrlSet', 'skinSet']
                #
                skinSet = self.getControlSet('skinSet')
                if cmds.objExists(skinSet) and self.doSkinSet and addToSkinSet:
                    cmds.sets(mirroredSk, forceElement=skinSet)
                # Create the attribute to specified that this node is a skinjoint
                #
                typeLib.ObjectType(mirroredSk).setRigNodeType('skin', lockIt=True)
                ControlGroup.connectControlToSkin(mirroredControl, mirroredSk)
                # Connections of the mirrored sk to the mirrored control
                #
                idx = attributeLib.getMultiFirstAvailableIndex(mirroredControl, 'nodesId')
                cmds.setAttr('{0}.nodesId[{1}]'.format(mirroredControl, idx), 'sk', type='string')
                cmds.connectAttr('{0}.message'.format(mirroredSk), '{0}.nodes[{1}]'.format(mirroredControl, idx))

            # Save the current transformation of the control as bindPose
            #
            Control(control).setBindPose()
            if isMirrored and side == 'bothSide':
                Control(mirroredControl).setBindPose()
            # Creation of the pose node
            #
            if ct.buildPoseNode:
                Control(control).addPoseNode()
                if isMirrored and side == 'bothSide':
                    Control(mirroredControl).addPoseNode()
            # Here, we build the hierarchy the method return a Maya object
            #
            parentControl = self.getFirstBuiltParent(control)  # Can be call with an Object or a Maya node, here call with a node, always return a Control object
            if parentControl:
                parentSkin = Control(parentControl).getNode('sk')
                if verbose:
                    print '\tParent control ', parentControl, ' sk: ', parentSkin
                # Creation of a dummy to be sur that the world transform will be retreive especially for the scale with the shear
                #
                parentingDummy = cmds.createNode('transform', name='parentingDummy_{0}'.format(root))
                cmds.setAttr('{0}.rotateOrder'.format(parentingDummy), rotateOrder)
                parentingDummy = cmds.parent(parentingDummy, root, relative=True)[0]
                parentingDummy = cmds.parent(parentingDummy, parentSkin, a=True)[0]
                # Now parenting the root
                #
                cmds.parent(root, parentSkin, relative=True)
                if not cmds.isConnected('{0}.scale'.format(parentSkin), '{0}.inverseScale'.format(root)):
                    cmds.connectAttr('{0}.scale'.format(parentSkin), '{0}.inverseScale'.format(root), force=True)
                # Replace all the local transformation everything
                #
                pos = cmds.getAttr('{0}.translate'.format(parentingDummy))[0]
                rot = cmds.getAttr('{0}.rotate'.format(parentingDummy))[0]
                scl = cmds.getAttr('{0}.scale'.format(parentingDummy))[0]
                shr = cmds.getAttr('{0}.shear'.format(parentingDummy))[0]

                cmds.setAttr('{0}.translate'.format(root), pos[0], pos[1], pos[2], type='double3')
                cmds.setAttr('{0}.rotate'.format(root), rot[0], rot[1], rot[2], type='double3')
                cmds.setAttr('{0}.scale'.format(root), scl[0], scl[1], scl[2], type='double3')
                cmds.setAttr('{0}.shear'.format(root), shr[0], shr[1], shr[2], type='double3')
                cmds.setAttr('{0}.jointOrient'.format(root), .0, .0, .0, type='double3')

                cmds.delete(parentingDummy)
                # Connections of the parent to the control
                #
                idx = attributeLib.getMultiFirstAvailableIndex(control, 'nodesId')
                cmds.setAttr('{0}.nodesId[{1}]'.format(control, idx), 'parent', type='string')
                cmds.connectAttr('{0}.message'.format(parentControl), '{0}.nodes[{1}]'.format(control, idx))
                if isMirrored and side == 'bothSide':
                    mirroredParentControl = self.getFirstBuiltParent(mirroredControl)
                    if mirroredParentControl:
                        mirroredParentSkin = Control(mirroredParentControl).getNode('sk')
                        if verbose:
                            print '\tParent mirror control ', mirroredParentControl, ' mirror sk: ', mirroredParentSkin
                        # Creation of a dummy to be sur that the world transform will be retreive especially for the scale with the shear
                        #
                        mirrorParentingDummy = cmds.createNode('transform', name='mirrorParentingDummy_{0}'.format(mirroredRoot))
                        cmds.setAttr('{0}.rotateOrder'.format(mirrorParentingDummy), rotateOrder)
                        mirrorParentingDummy = cmds.parent(mirrorParentingDummy, mirroredRoot, relative=True)[0]
                        mirrorParentingDummy = cmds.parent(mirrorParentingDummy, mirroredParentSkin, a=True)[0]
                        # Now parenting the root
                        #
                        cmds.parent(mirroredRoot, mirroredParentSkin, relative=True)
                        if not cmds.isConnected('{0}.scale'.format(mirroredParentSkin), '{0}.inverseScale'.format(mirroredRoot)):
                            cmds.connectAttr('{0}.scale'.format(mirroredParentSkin), '{0}.inverseScale'.format(mirroredRoot), force=True)
                        # Replace all the local transformation everything
                        #
                        pos = cmds.getAttr('{0}.translate'.format(mirrorParentingDummy))[0]
                        rot = cmds.getAttr('{0}.rotate'.format(mirrorParentingDummy))[0]
                        scl = cmds.getAttr('{0}.scale'.format(mirrorParentingDummy))[0]
                        shr = cmds.getAttr('{0}.shear'.format(mirrorParentingDummy))[0]

                        cmds.setAttr('{0}.translate'.format(mirroredRoot), pos[0], pos[1], pos[2], type='double3')
                        cmds.setAttr('{0}.rotate'.format(mirroredRoot), rot[0], rot[1], rot[2], type='double3')
                        cmds.setAttr('{0}.scale'.format(mirroredRoot), scl[0], scl[1], scl[2], type='double3')
                        cmds.setAttr('{0}.shear'.format(mirroredRoot), shr[0], shr[1], shr[2], type='double3')
                        cmds.setAttr('{0}.jointOrient'.format(mirroredRoot), .0, .0, .0, type='double3')

                        cmds.delete(mirrorParentingDummy)
                        # Connections of the parent to the control
                        #
                        idx = attributeLib.getMultiFirstAvailableIndex(mirroredControl, 'nodesId')
                        cmds.setAttr('{0}.nodesId[{1}]'.format(mirroredControl, idx), 'parent', type='string')
                        cmds.connectAttr('{0}.message'.format(mirroredParentControl), '{0}.nodes[{1}]'.format(mirroredControl, idx))

                    return [control, mirroredControl]
            else:
                self.rigGroup = self.getRigGroup()
                if not cmds.objExists(self.rigGroup):
                    self.rigGroup = self.createRigGroup()
                root = cmds.parent(root, self.rigGroup)[0]
                if isMirrored and side == 'bothSide':
                    mirroredRoot = cmds.parent(mirroredRoot, self.rigGroup)[0]
                    return [control, mirroredControl]

            return [control]

    @staticmethod
    def addShapeToControl(control, sourceControl, iconType='handle', mirrorType='joint', mirror=False):
        """
        Add a shape if available to the controls
        :param Maya dagNode control: the control object
        :param ControlTemplate controlTemplate: the control nsTpl object
        :param boolean mirror: if the shape from tpl is mirrored
        """
        if cmds.objExists(control) and dagLib.isDagNode(control):
            if cmds.objExists(sourceControl) and dagLib.isDagNode(sourceControl):
                locationSuffix = nameLib.NameParser(control).getNameSuffix()
                if nameLib.isValidSuffixLocation(locationSuffix):
                    inverseLocationSuffix = nameLib.inverseLocationSuffix(locationSuffix)
                    locationSuffix = nameLib.NameParser.tokensSeparator + locationSuffix
                    inverseLocationSuffix = nameLib.NameParser.tokensSeparator + inverseLocationSuffix
                else:
                    locationSuffix = ''
                    inverseLocationSuffix = ''

                selectHandlePos = om.MPoint([cmds.getAttr('{0}.selectHandleX'.format(sourceControl)), cmds.getAttr('{0}.selectHandleY'.format(sourceControl)), cmds.getAttr('{0}.selectHandleZ'.format(sourceControl)), 1.0])
                if iconType == 'shape' or iconType == 'locator':
                    ctShapes = cmds.listRelatives(sourceControl, s=True, ni=True, pa=True) or []
                    if ctShapes:
                        for ctShape in ctShapes:
                            if dagLib.isAShape(ctShape):
                                if not mirror:
                                    controlShape = riggingLib.addShape(ctShape, control, space='world')
                                else:
                                    if mirrorType != 'orientation':
                                        controlShape = riggingLib.addShape(ctShape, control, space='world', symmetry=[-1, 1, 1])
                                    else:
                                        controlShape = riggingLib.addShape(ctShape, control, space='local')

                                cmds.setAttr('{0}.visibility'.format(controlShape), True)
                    else:
                        loc = cmds.createNode('locator', name=(control + 'Shape'), p=control)
                        if mirror:
                            otherSide = control.replace(locationSuffix, inverseLocationSuffix)
                            selectHandlePos = riggingLib.mirrorLocalPosition(otherSide, control, localPosition=selectHandlePos, symmetryAxis=om.MVector.kXaxisVector)

                        cmds.setAttr('{0}.localPositionX'.format(loc), selectHandlePos.x)
                        cmds.setAttr('{0}.localPositionY'.format(loc), selectHandlePos.y)
                        cmds.setAttr('{0}.localPositionZ'.format(loc), selectHandlePos.z)

                    cShapes = cmds.listRelatives(control, s=True, ni=True, pa=True) or []
                    if cShapes:
                        for cShape in cShapes:
                            cmds.connectAttr(control + '.overrideEnabled', cShape + '.overrideEnabled')
                            cmds.connectAttr(control + '.overrideDisplayType', cShape + '.overrideDisplayType')
                            cmds.connectAttr(control + '.overrideLevelOfDetail', cShape + '.overrideLevelOfDetail')
                            cmds.connectAttr(control + '.overrideShading', cShape + '.overrideShading')
                            cmds.connectAttr(control + '.overrideTexturing', cShape + '.overrideTexturing')
                            cmds.connectAttr(control + '.overridePlayback', cShape + '.overridePlayback')
                            cmds.connectAttr(control + '.overrideVisibility', cShape + '.overrideVisibility')
                            cmds.connectAttr(control + '.overrideColor', cShape + '.overrideColor')

                elif iconType == 'handle':
                    cmds.setAttr('{0}.displayHandle'.format(control), True)
                    ctShape = dagLib.getFirstShape(sourceControl)  # Retreive the first Shape under the controlTemplate and check if it's a locator that will indicate the position of the displayHandle
                    if dagLib.isALocator(ctShape):
                        locatorPos = om.MPoint([cmds.getAttr('{0}.localPositionX'.format(ctShape)), cmds.getAttr('{0}.localPositionY'.format(ctShape)), cmds.getAttr('{0}.localPositionZ'.format(ctShape)), 1.0])
                        if mirror:
                            otherSide = control.replace(locationSuffix, inverseLocationSuffix)
                            locatorPos = riggingLib.mirrorLocalPosition(otherSide, control, localPosition=locatorPos, symmetryAxis=om.MVector.kXaxisVector)

                        cmds.setAttr('{0}.selectHandleX'.format(control), locatorPos.x)
                        cmds.setAttr('{0}.selectHandleY'.format(control), locatorPos.y)
                        cmds.setAttr('{0}.selectHandleZ'.format(control), locatorPos.z)
                    else:
                        if mirror:
                            otherSide = control.replace(locationSuffix, inverseLocationSuffix)
                            selectHandlePos = riggingLib.mirrorLocalPosition(otherSide, control, localPosition=selectHandlePos, symmetryAxis=om.MVector.kXaxisVector)

                        cmds.setAttr('{0}.selectHandleX'.format(control), selectHandlePos.x)
                        cmds.setAttr('{0}.selectHandleY'.format(control), selectHandlePos.y)
                        cmds.setAttr('{0}.selectHandleZ'.format(control), selectHandlePos.z)

    def controlToTipJoint(self, controlTemplate, verbose=False):
        """In the case of a control at the end of a chain, we can decide to transform it in a tip joint, without sk and c
        """
        jnts = []
        ct = ControlTemplate(controlTemplate)
        if ct.isBuilt:
            # Check if there is a child nsTpl
            #
            children = ct.listRelativesTemplate(children=True)
            if not children:
                controls = ct.getControls()
                if controls:
                    for ctrl in controls:
                        c = Control(ctrl)
                        if c.isPoseNodeExists():
                            c.removePoseNode()
                        root = c.getNode('root')
                        sk = c.getNode('sk')
                        cg = c.getControlGroup()  # @UnusedVariable
                        try:
                            cmds.delete(c.control)
                            cmds.delete(sk)
                            prefix = nameLib.NameParser(root).getNamePrefix()
                            rootNewName = root.replace(prefix, 'jnt', 1)
                            jnt = cmds.rename(root, rootNewName)
                            typeLib.ObjectType(jnt).setRigNodeType('joint', lockIt=True)
                            jnts.append(jnt)
                        except:
                            raise

        return jnts

    def addControl(self, obj):
        """Add a control to a cg without any nsTpl, some functionnalities won't be available
        :param Maya dagNode obj
        :return: str new control or None
        :rtyp: str
        """
        if cmds.objExists(obj) and cmds.objectType(obj, isAType='dagNode'):
            self.updateMembers()
            if obj in self.members:
                return None

            ControlGroup.createControlAttributes(obj)

            c = Control(obj)
            ro = c.getNode('root')
            if cmds.objExists(ro):
                ControlGroup.connectParentScale(obj, ro)  # ParentScale is usefull only if the added control is an old templated control, or a joint
            else:
                if cmds.objectType(obj, isAType='transform'):
                    if cmds.objectType(obj, isAType='joint'):
                        if cmds.attributeQuery('parentScale', node=obj, exists=True):
                            parentScaleDefault = True
                            cmds.addAttr(obj + '.parentScale', edit=True, dv=parentScaleDefault)
                            ControlGroup.connectParentScale(obj, obj)
                    else:
                        if cmds.attributeQuery('parentScale', node=obj, exists=True) and not cmds.referenceQuery(obj, isNodeReferenced=True):
                            cmds.deleteAttr(obj, attribute='parentScale')

            # We add mirror attributes only if the added node is a transform
            #
###############################################################################
#             if cmds.objectType(obj, isAType='transform'):
#                 if cmds.attributeQuery('mirrorSide', node=obj, exists=True):
#                     cmds.setAttr('{0}.mirrorSide'.format(obj), lock=False)
#                     defaultSide = ControlTemplate.validLocations.index(getObjectLocation(obj, tolerance=.0001))
#                     cmds.addAttr(obj + '.mirrorSide', edit=True, dv=defaultSide)
#                     try:
#                         cmds.setAttr('{0}.mirrorSide'.format(obj), defaultSide)
#                     except:
#                         pass
#
#                 if cmds.attributeQuery('mirrorType', node=obj, exists=True):
#                     cmds.setAttr('{0}.mirrorType'.format(obj), lock=False)
#                     defaultMirrorType = ControlTemplate.validMirrorTypes.index('none')
#                     cmds.addAttr(obj + '.mirrorType', edit=True, dv=defaultMirrorType)
#                     try:
#                         cmds.setAttr('{0}.mirrorType'.format(obj), defaultMirrorType)
#                     except:
#                         pass
###############################################################################

            # connect the cgGroup members visibility attrs to the root joint
            #
            if not cmds.objExists(ro):
                if not attributeLib.isPlugConnected('{0}.visibility'.format(obj), 0) and cmds.getAttr('{0}.visibility'.format(obj), se=True):
                    try:
                        cmds.connectAttr('{0}.membersVisibility'.format(self.controlGroup), '{0}.visibility'.format(obj))
                        cmds.setAttr('{0}.visibility'.format(obj), lock=True, keyable=False)
                    except:
                        pass
            else:
                if not attributeLib.isPlugConnected('{0}.visibility'.format(ro), 0) and cmds.getAttr('{0}.visibility'.format(obj), se=True):
                    try:
                        cmds.connectAttr('{0}.membersVisibility'.format(self.controlGroup), '{0}.visibility'.format(ro))
                        cmds.setAttr('{0}.visibility'.format(ro), lock=True, keyable=False)
                    except:
                        pass

            # Add to the controlSet
            # ['ctrlSet', 'skinSet']
            ctrlSet = self.getControlSet('ctrlSet')
            if cmds.objExists(ctrlSet) and self.doCtrlSet:
                cmds.sets(obj, forceElement=ctrlSet)

            # Connection to the cgGroup
            #
            idx = attributeLib.getMultiFirstAvailableIndex(self.controlGroup, 'members')
            cmds.connectAttr('{0}.message'.format(obj), '{0}.members[{1}]'.format(self.controlGroup, idx))
            # Save the current transformation of the control as bindPose
            #
            Control(obj).setBindPose()

            if cmds.objectType(obj, isAType='transform'):
                dagLib.writeNodeAxis(obj, False)

            self.updateMembers()

            return obj

        return None

    def goToBindPoseCg(self, progressBar=None):
        """Set the control group to the curent registered pose for all the controls
        """
        if cmds.objExists(self.controlGroup):
            self.updateMembers()

            if isinstance(progressBar, QProgressBar):
                progressBar.setMinimum(0)
                progressBar.setMaximum(len(self.members))
                progressBar.setVisible(True)

            for i, member in enumerate(self.members):
                c = Control(member)
                c.goToBindPose()

                if isinstance(progressBar, QProgressBar):
                    progressBar.setValue(i)

            if isinstance(progressBar, QProgressBar):
                progressBar.reset()
                progressBar.setVisible(False)

    def setBindPoseCg(self, progressBar=None):
        """Set the bindPose of all the controls of the control group
        """
        if cmds.objExists(self.controlGroup):
            self.updateMembers()

            if isinstance(progressBar, QProgressBar):
                progressBar.setMinimum(0)
                progressBar.setMaximum(len(self.members))
                progressBar.setVisible(True)

            for i, member in enumerate(self.members):
                c = Control(member)
                c.setBindPose()

                if isinstance(progressBar, QProgressBar):
                    progressBar.setValue(i)

            if isinstance(progressBar, QProgressBar):
                progressBar.reset()
                progressBar.setVisible(False)

    def resetBindPoseCg(self, progressBar=None):
        """Reset the bindPose to the default attribute values for all the cg controls
        :param QProgressBar progressBar: an optionnal progressBar
        """
        if cmds.objExists(self.controlGroup):
            self.updateMembers()

            if isinstance(progressBar, QProgressBar):
                progressBar.setMinimum(0)
                progressBar.setMaximum(len(self.members))
                progressBar.setVisible(True)

            for i, member in enumerate(self.members):
                c = Control(member)
                c.resetBindPose()

                if isinstance(progressBar, QProgressBar):
                    progressBar.setValue(i)

            if isinstance(progressBar, QProgressBar):
                progressBar.reset()
                progressBar.setVisible(False)

    def createPoseCg(self, driverPlug, relative=False, staticCurves=True, inTangentType='linear', outTangentType='linear', preInfinity='Constant', postInfinity='Constant', progressBar=None, verbose=False):
        """Transfert all the current values of the controls to the pose node, if a driver is specified, a driven key is created
        :param str driverPlug: if specified a driven key is created
        :param str driverValue: if not specified the driven key is created with the current value of the driver
        :param QProgressBar progressBar: an optionnal progressBar
        :param boolean verbose: debug informations
        """
        if cmds.objExists(self.controlGroup):
            if not cmds.objExists(driverPlug):
                om.MGlobal.displayError('[createPoseCg] The supplied driver plug {0} does not exist'.format(driverPlug))

            self.updateMembers()  # To be sure that we are up-to-date with the Maya scene

            if isinstance(progressBar, QProgressBar):
                progressBar.setMinimum(0)
                progressBar.setMaximum(len(self.members))
                progressBar.setVisible(True)

            ctrlSet = self.getControlSet('ctrlSet')

            for i, member in enumerate(self.members):
                c = Control(member)
                ctrl = c.getControl()

                if not dgLib.isMemberOfSets(ctrl, theSets=(ctrlSet,)):
                    continue

                c.controlToPose(forcePoseNode=True, relative=relative, verbose=False)
                poseNode = c.getNode('pose')
                currentValue = cmds.getAttr(driverPlug)
                c.createPose(driverPlug, driverValue=currentValue, driven=poseNode, staticCurves=staticCurves, itt=inTangentType, ott=outTangentType, preInfinity=preInfinity, postInfinity=postInfinity, verbose=False)

                if isinstance(progressBar, QProgressBar):
                    progressBar.setFormat('Create pose for {0} %p%'.format(member))
                    progressBar.setValue(i)

            if isinstance(progressBar, QProgressBar):
                progressBar.reset()
                progressBar.setVisible(False)

    def removePoseCg(self, driverPlug=None, progressBar=None, verbose=False):
        """Remove all the pose created with this driver
        It could be quiet long to execute, because all the down stream graph must be analyze to search for the driven plugs
        :param str driverPlug: if specified a driven key is created
        :param QProgressBar progressBar: an optionnal progressBar
        :param boolean verbose: debug informations
        """
        if cmds.objExists(self.controlGroup):
            if attributeLib.checkPlug(driverPlug):
                driverNode = attributeLib.nodeFromPlug(driverPlug)
                driverAttr = cmds.attributeName(driverPlug, l=True)
                driverPlug = driverNode + '.' + driverAttr
                self.updateMembers()  # To be sure that we are up-to-date with the Maya scene

                if isinstance(progressBar, QProgressBar):
                    progressBar.setMinimum(0)
                    progressBar.setMaximum(len(self.members))
                    progressBar.setVisible(True)

                for i, member in enumerate(self.members):
                    c = Control(member)
                    poseNode = c.getNode('pose')
                    if cmds.objExists(poseNode):
                        poseAttributes = cmds.listAttr(poseNode, v=True, k=True, leaf=True, scalar=True) or []
                        for poseAttribute in poseAttributes:
                            drivenPlug = poseNode + '.' + poseAttribute
                            if attributeLib.isPlugConnected(drivenPlug, side=0):
                                self.removePose(driverPlug, drivenPlug, verbose)

                    if isinstance(progressBar, QProgressBar):
                        progressBar.setValue(i)

                if isinstance(progressBar, QProgressBar):
                    progressBar.reset()
                    progressBar.setVisible(False)

    def removePose(self, driverPlug, drivenPlug, verbose=False):
        """Remove the driving plug from a driven plug
        :param unicode driverPlug: the driver plug
        :param unicode drivenPlug: the driven plug
        :param QProgressBar progressBar: an optionnal progressBar
        :param boolean verbose: debug informations
        """
        if attributeLib.checkPlug(driverPlug) and attributeLib.checkPlug(drivenPlug):
            driverNode = attributeLib.nodeFromPlug(driverPlug)
            driverAttr = cmds.attributeName(driverPlug, l=True)
            driverPlug = driverNode + '.' + driverAttr

            drivenNode = attributeLib.nodeFromPlug(drivenPlug)
            drivenAttr = cmds.attributeName(drivenPlug, l=True)
            graphNodes = dgLib.getGraphBetween(driverNode, driverAttr, drivenNode, drivenAttr, verbose=False)
            # Here more than one case can appeared
            # Case n°1: There is only one driver plug for this driven plug, and obvioulsy, deleting the graph between these plugs will remove the pose,
            #           and a reset of the default value of the driven plug will terminate the operation
            # Case n°2: More than one driver plug for this driven plug, we have to analyze which kind of driven plug it is, again two case
            #   Case 2.1: The driven plug is a plug with a classical blendWeighted graph, the nodes upstream the blendWeighted must be deleted, the blendWeighted optimized/cleaned
            #             If there is only one entry in the input attribute of the blendWeighted, this one must be deleted, and the remaining connection connected to the output of the
            #             blendWeighted node (Usually the driven plug)
            #   Case 2.2: The drivenPlug is driven with a mult network, this one must be analyzed in order to delete only the node
            sdkAnimCurves = animLib.getSdkAnimCurves(drivenPlug, 0, verbose=False)
            if not sdkAnimCurves:
                if verbose:
                    print('[removePose] No sdk animCurves found for plug {0}'.format(drivenPlug))
                return
            if len(sdkAnimCurves) == 1:
                # sdkAnimCurves = animLib.getSdkAnimCurvesBetween(driverPlug, drivenPlug)
                try:
                    if verbose:
                        print 'The nodes ', graphNodes, 'will be deleted and the plug', drivenPlug, 'reset to its default value'
                    if graphNodes:
                        cmds.delete(graphNodes)
                        default = cmds.attributeQuery(drivenAttr, node=drivenNode, listDefault=True)[0]
                        cmds.setAttr(drivenPlug, default)
                    else:
                        cmds.warning('[removePose] No sdk animCurves found between driver plug {0} and drivenPlug {1}'.format(driverPlug, drivenPlug))
                except:
                    raise
            else:
                blendWeighted = cmds.ls(graphNodes, type='blendWeighted') or []
                if blendWeighted:  # Case n°2.1
                    blendWeighted = blendWeighted[0]
                    inputCount = cmds.getAttr('{0}.input'.format(blendWeighted), size=True)
                    if inputCount == 1:
                        try:
                            cmds.delete(blendWeighted)
                        except:
                            raise
                    else:
                        animCurves = dgLib.getPrunedTypedConnected('animCurve', blendWeighted, returnPlug=False, source=True, destination=False, pruneType='dagNode', depth=-1, verbose=False)
                        for sdkAnimCurve in animCurves:
                            if sdkAnimCurve in graphNodes:
                                sdkAnimCurveOutputPlug = sdkAnimCurve + '.output'
                                blendWeightedInputPlug = cmds.listConnections(sdkAnimCurveOutputPlug, s=False, d=True, scn=True, p=True)[0]
                                index = attributeLib.attributeIndexFromPlug(blendWeightedInputPlug, 'input')
                                # In case of a unitConversion on blendWeighted.input[index] (rotate connected for example, we read the input again to retreive the unitConversion node
                                # because we use listConnections with scn argument
                                #
                                upstreamPlug = cmds.connectionInfo(blendWeightedInputPlug, sfd=True)
                                cmds.disconnectAttr(upstreamPlug, blendWeightedInputPlug)
                                cmds.removeMultiInstance(blendWeightedInputPlug, b=True)
                                if cmds.objExists(sdkAnimCurve):  # Still exists? Maya sometimes clean nodes... sometimes NOT!
                                    cmds.delete(sdkAnimCurve)
                                blendWeightedWeightPlug = '{0}.weight'.format(blendWeighted)
                                weightIndices = cmds.getAttr(blendWeightedWeightPlug, multiIndices=True) or []
                                if weightIndices and index in weightIndices:
                                    blendWeightedWeightPlug = '{0}.weight[{1}]'.format(blendWeighted, index)
                                    cmds.removeMultiInstance(blendWeightedWeightPlug, b=True)

                                # Test if the blendWeighted is still necessary
                                #
                                blendWeightedInputPlug = '{0}.input'.format(blendWeighted)
                                inputIndices = cmds.getAttr(blendWeightedInputPlug, multiIndices=True) or []
                                if len(inputIndices) == 1:
                                    if verbose:
                                        print 'The blendWeighted', blendWeighted, ' has only one input and is therefore no more necessary, it will be deleted, and its input redirect to its output'
                                    blendWeightedInputPlug = '{0}[{1}]'.format(blendWeightedInputPlug, inputIndices[0])
                                    upstreamPlug = cmds.listConnections(blendWeightedInputPlug, s=True, d=False, scn=True, p=True)[0]
                                    blendWeightedOutputPlug = '{0}.output'.format(blendWeighted)
                                    downstreamPlug = cmds.listConnections(blendWeightedOutputPlug, s=False, d=True, scn=True, p=True)[0]
                                    # In case of a unitConversion on downstreamPlug (rotate connected for example, we read the plug again to retreive the unitConversion node
                                    # because we use listConnections with scn argument
                                    #
                                    outPlug = cmds.connectionInfo(downstreamPlug, sfd=True)
                                    cmds.disconnectAttr(outPlug, downstreamPlug)
                                    cmds.connectAttr(upstreamPlug, downstreamPlug)
                                    cmds.delete(blendWeighted)  # unitConversion node should be removed automatically
                                break
                else:
                    jobDone = False
                    for sdkAnimCurve in sdkAnimCurves:
                        if sdkAnimCurve in graphNodes:
                            if verbose:
                                print 'sdk animCurve:', sdkAnimCurve
                            sdkAnimCurveOutputPlug = sdkAnimCurve + '.output'
                            downstreamPlug = cmds.listConnections(sdkAnimCurveOutputPlug, s=False, d=True, scn=True, p=True)[0]
                            downstreamNode = attributeLib.nodeFromPlug(downstreamPlug)
                            downstreamAttr = attributeLib.attributeFromPlug(downstreamPlug)
                            if cmds.objExists(downstreamNode) and 'multDoubleLinear' == cmds.nodeType(downstreamNode):
                                multOutputPlug = downstreamNode + '.output'
                                otherInputAttr = 'input2'
                                if downstreamAttr == 'input2':
                                    otherInputAttr = 'input1'

                                otherInputPlug = downstreamNode + '.' + otherInputAttr
                                otherSdkAnimCurveOuputPlug = cmds.connectionInfo(otherInputPlug, sfd=True)
                                otherNode = attributeLib.nodeFromPlug(otherSdkAnimCurveOuputPlug)
                                # Now we check the type connected to the multDoubleLinear's output, if it's an other animCurve
                                # We are in the process of removing the last multDoubleLinear, so we don't need anymore to emulate a passive connection on the
                                # driven plug, because we will connect the last remaining driver directly on this atttr
                                #
                                outputPlug = cmds.connectionInfo(multOutputPlug, dfs=True)[0]
                                outputNode = attributeLib.nodeFromPlug(outputPlug)
                                outputAttr = attributeLib.attributeFromPlug(outputPlug)  # @UnusedVariable

                                cmds.disconnectAttr(multOutputPlug, outputPlug)
                                if cmds.objectType(outputNode, isAType='animCurve') and cmds.objectType(otherNode, isAType='animCurve'):  # The last multDoubleLinear to remove
                                    if verbose:
                                        print 'The node', downstreamNode, 'and', sdkAnimCurve, 'will be deleted, the node', downstreamNode, 'is the last multDoubleLinear to remove, the node', outputNode, 'will be deleted too and the plug', otherSdkAnimCurveOuputPlug, 'reconnected to', drivenPlug
                                    cmds.delete(outputNode)
                                    cmds.connectAttr(otherSdkAnimCurveOuputPlug, drivenPlug)
                                else:  # at least two driver for this driven plug
                                    if verbose:
                                        print 'The nodes', downstreamNode, 'and', sdkAnimCurve, 'will be deleted, the plug', otherSdkAnimCurveOuputPlug, 'will reconnected to', downstreamNode
                                    cmds.connectAttr(otherSdkAnimCurveOuputPlug, outputPlug)
                                cmds.delete(sdkAnimCurve, downstreamNode)
                                jobDone = True
                                break
                    if not jobDone:
                        cmds.warning('[removePose] No sdk animCurves found for plug {0}'.format(drivenPlug))

        return

    def restorePoseCg(self, progressBar=None, verbose=False):
        """Transfert all the current values of the pose nodes to the controls
        :param QProgressBar progressBar: an optionnal progressBar
        :param boolean verbose: debug informations
        """
        if cmds.objExists(self.controlGroup):
            self.updateMembers()  # To be sure that we are up-to-date with the Maya scene

            if isinstance(progressBar, QProgressBar):
                progressBar.setMinimum(0)
                progressBar.setMaximum(len(self.members))
                progressBar.setVisible(True)

            for i, member in enumerate(self.members):
                c = Control(member)
                c.poseToControl(verbose)

                if isinstance(progressBar, QProgressBar):
                    progressBar.setValue(i)

            if isinstance(progressBar, QProgressBar):
                progressBar.reset()
                progressBar.setVisible(False)

    def storePoseCg(self, progressBar=None, verbose=False):
        """Transfert all the current values of the controls to the pose node
        :param boolean verbose: debug informations
        """
        if cmds.objExists(self.controlGroup):
            self.updateMembers()  # To be sure that we are up-to-date with the Maya scene

            if isinstance(progressBar, QProgressBar):
                progressBar.setMinimum(0)
                progressBar.setMaximum(len(self.members))
                progressBar.setVisible(True)

            for i, member in enumerate(self.members):
                c = Control(member)
                c.controlToPose(forcePoseNode=True, relative=False, verbose=verbose)

                if isinstance(progressBar, QProgressBar):
                    progressBar.setValue(i)

            if isinstance(progressBar, QProgressBar):
                progressBar.reset()
                progressBar.setVisible(False)

    def mirrorPoseCg(self, restorePose=False, direction='right', flip=False, progressBar=None, verbose=False):
        """Mirror the current pose of the controlGroup
        :param restorePose: Boolean specify if the transformations stored on the poseNode should be restored on the control
        :param direction: str 'right' or 'left', specify the direction of the mirror/flip
        :param flip: Boolean, False, the values are mirrored, True, the values are flipped
        :param verbose: Boolean, True, print debug informations
        """
        validDirections = ['right', 'left']
        if direction not in validDirections:
            raise ValueError('[mirrorPoseCg] invalid direction "{0}" supplied'.format(direction))

        sideToSearch = {'right': ('left', 'middle', 'none'), 'left': ('right', 'middle', 'none')}
        members = self.getMembers()

        if isinstance(progressBar, QProgressBar):
            progressBar.setMinimum(0)
            progressBar.setMaximum(len(members))
            progressBar.setVisible(True)

        for i, member in enumerate(members):
            c = Control(member)
            mirrorSide = c.mirrorSide
            if mirrorSide in sideToSearch[direction]:
                c.mirrorPose(restorePose, flip, verbose)

            if isinstance(progressBar, QProgressBar):
                progressBar.setValue(i)

        if isinstance(progressBar, QProgressBar):
            progressBar.reset()
            progressBar.setVisible(False)

    @undoable
    def renameCg(self):
        """Rename a cg as well as the rig, tpl, and sets
        """
        controlGroup = self.getControlGroup()
        if cmds.objExists(controlGroup):
            controlGroupName = self.getControlGroupName()
            if not cmds.referenceQuery(controlGroup, isNodeReferenced=True):
                result = cmds.promptDialog(title='Rename Control Group',
                                           message='Enter Name:',
                                           text=controlGroupName,
                                           button=['OK', 'Cancel'],
                                           defaultButton='OK',
                                           cancelButton='Cancel',
                                           dismissString='Cancel')

                if result == 'OK':
                    text = cmds.promptDialog(query=True, text=True)
                    name = nameLib.NameParser(text).getBaseName()
                    index = nameLib.NameParser(text).getNameIndex()
                    suffix = nameLib.NameParser(text).getNameSuffix()
                    name += index
                    if suffix:
                        name += ('_' + suffix)

                    cgName = 'cg_' + name
                    if cmds.objExists(cgName):
                        cmds.confirmDialog(title='Rename ControlGroup', icon='critical', message='The controlGroup {0} already exists'.format(cgName), button='OK', defaultButton='OK')
                        return False
                    cmds.lockNode(controlGroup, lock=False)
                    self.controlGroup = cmds.rename(controlGroup, cgName)
                    cmds.setAttr('{0}.name'.format(self.controlGroup), lock=False)
                    self.name = name
                    cmds.setAttr('{0}.name'.format(self.controlGroup), self.name, type='string', lock=True)
                    cmds.lockNode(self.controlGroup, lock=True)

                    confirm = cmds.confirmDialog(title='Rename ControlGroup', icon='question', messageAlign='center', message='Would you like to rename the tpl and rig groups\nas well as the control sets?', button=['Cancel', 'OK'], defaultButton='OK', dismissString='Cancel')
                    if confirm == 'OK':
                        tplGroup = self.getTplGroup()
                        if cmds.objExists(tplGroup):
                            self.tplGroup = cmds.rename(tplGroup, ('tpl_' + self.name))
                        rigGroup = self.getRigGroup()
                        if cmds.objExists(rigGroup):
                            self.rigGroup = cmds.rename(rigGroup, ('rig_' + self.name))

                        ctrlSet = self.getControlSet('ctrlSet')
                        if cmds.objExists(ctrlSet):
                            self.ctrlSet = cmds.rename(ctrlSet, ('ctrl_' + self.name))
                        skinSet = self.getControlSet('skinSet')
                        if cmds.objExists(skinSet):
                            self.skinSet = cmds.rename(skinSet, ('skin_' + self.name))

                    self.updateControlGroup()
            else:
                cmds.confirmDialog(title='Rename ControlGroup', icon='critical', message='The controlGroup {0} is from a reference file'.format(controlGroup), button='OK', defaultButton='OK')
                return False


class CgPose(object):
    """Class representing a pose for a controlGroup
    """
    prod = 'LLC3'
    ver = '0.1a'

    def __init__(self, controlGroup, production=prod, version=ver, verbose=False):
        self.controlGroup = ''
        self.drivenNodes = []
        self.production = ''
        self.version = ''

        if not isinstance(controlGroup, ControlGroup):
            raise ValueError('[CgPose] Object supplied is not a ControlGroup')

        if cmds.objExists(controlGroup.getControlGroup()):
            self.controlGroup = controlGroup
        else:
            raise ValueError('[CgPose] The supplied controlGroup does not exist anymore')

        if isinstance(production, basestring):
            self.production = production
        else:
            self.production = CgPose.prod

        if isinstance(version, basestring):
            self.version = version
        else:
            self.version = CgPose.ver

    def readCgPose(self, driverPlug=None, fromControls=True, progressBar=None, verbose=False):
        """Read the cg pose from the rig and fill the class
        """
        if driverPlug and attributeLib.checkPlug(driverPlug):
            driverNode = attributeLib.nodeFromPlug(driverPlug)
            attribute = cmds.attributeName(driverPlug, l=True)
            driverPlug = driverNode + '.' + attribute
        else:
            driverPlug = None

        if self.controlGroup:
            members = self.controlGroup.getMembers()
            ctrlSet = self.controlGroup.getControlSet('ctrlSet')

            if isinstance(progressBar, QProgressBar):
                progressBar.setMinimum(0)
                progressBar.setMaximum(len(members))
                progressBar.setVisible(True)

            for i, member in enumerate(members):
                c = Control(member)
                ctrl = c.getControl()
                if not dgLib.isMemberOfSets(ctrl, theSets=(ctrlSet,)):
                    continue

                if not fromControls:
                    poseNode = c.getNode('pose')
                    if not cmds.objExists(poseNode):
                        cmds.warning('[readCgPose] Pose node not present on control {0}'.format(ctrl))
                        if isinstance(progressBar, QProgressBar):
                            progressBar.setValue(i)
                        continue
                else:
                    poseNode = c.getControl()

                keyableAttrs = cmds.listAttr(poseNode, visible=True, keyable=True, scalar=True, leaf=True) or []
                attributes = []
                values = []
                animCurves = []
                for attribute in keyableAttrs:
                    drivenPlug = poseNode + '.' + attribute
                    if cmds.objExists(drivenPlug):  # a dirty test to verify that we are effectively on a simple scalar attribute
                        attributes.append(attribute)
                        values.append(cmds.getAttr(drivenPlug))
                        if attributeLib.isPlugConnected(drivenPlug, 0):
                            driverPlugs = animLib.getDriverPlugs(drivenPlug)
                            if driverPlug and driverPlugs:  # Drivenkeyframe
                                animCurves.append(None)
                                for i in xrange(len(driverPlugs)):
                                    if driverPlugs[i] == driverPlug:
                                        if verbose:
                                            print '\tFound a driver', driverPlugs[i], 'that match the supplied driver plug'
                                        sdkAnimCurves = animLib.getSdkAnimCurvesBetween(driverPlug, drivenPlug)
                                        # Only the first animCurve is handled
                                        # There is only very rare case where more than one downstream sdk curve go to the same driven plug
                                        # And these cases are not  handled by the create and remove cg pose
                                        #
                                        sdkAnimCurve = sdkAnimCurves[0]
                                        animCurves[-1] = animLib.AnimCurve(sdkAnimCurve).getAnimCurveDescription()
                                        break

                            else:  # animCurve TL, TA, TT, TU
                                if verbose:
                                    print '\tNo driver found that match the supplied driver plug', driverPlug, 'searching for potential animCurves TL, TA, TT, TU'
                                inAnimCurves = cmds.ls((cmds.listConnections(drivenPlug, s=True, d=False, scn=True, type='animCurve') or []), exactType=['animCurveTL', 'animCurveTA', 'animCurveTT', 'animCurveTU'])
                                if inAnimCurves:
                                    animCurves.append(animLib.AnimCurve(inAnimCurves[0]).getAnimCurveDescription())
                                else:
                                    animCurves.append(None)
                        else:
                            animCurves.append(None)

                if len(attributes):
                    nodeDict = OrderedDict()
                    nodeDict['node'] = poseNode
                    nodeDict['attributes'] = attributes
                    nodeDict['values'] = values
                    if len(animCurves):
                        nodeDict['animCurves'] = animCurves

                    self.drivenNodes.append(nodeDict)

                if isinstance(progressBar, QProgressBar):
                    progressBar.setValue(i)

            if isinstance(progressBar, QProgressBar):
                progressBar.reset()
                progressBar.setVisible(False)

    def saveCgPose(self, cgPoseFile, verbose=False):
        """
        """
        result = 'Yes'
        if os.path.exists(cgPoseFile):
            result = cmds.confirmDialog(title='Save cg Pose', icon='critical', messageAlign='center', message=('The file {0} already exist,\noverwrite Yes/No'.format(cgPoseFile)), button=('Yes', 'No'), defaultButton='No', cancelButton='No', dismissString='No')

        if result == 'Yes':
            poseDict = OrderedDict()
            poseDict['__class__'] = self.__class__.__name__
            poseDict['__production__'] = self.production
            poseDict['__version__'] = self.version
            poseDict['drivenNodes'] = self.drivenNodes
            with open(cgPoseFile, 'w') as jsonFile:
                json.dump(poseDict, jsonFile, indent=4)

    def writeCgPose(self, driverPlug=None, toControls=True, progressBar=None, verbose=False):
        """Write the cg pose from the object to the rig
        """
        if self.controlGroup:
            members = self.controlGroup.getMembers()
            ctrlSet = self.controlGroup.getControlSet('ctrlSet')
            poseNodes = []
            for i, member in enumerate(members):
                c = Control(member)
                ctrl = c.getControl()
                if dgLib.isMemberOfSets(ctrl, theSets=(ctrlSet,)):
                    if not toControls:
                        pose = c.addPoseNode()
                        poseNodes.append(pose)
                    else:
                        poseNodes = c.getControl()

            if isinstance(progressBar, QProgressBar):
                progressBar.setMinimum(0)
                progressBar.setMaximum(len(self.drivenNodes))
                progressBar.setVisible(True)
            count = 0
            for drivenNode in self.drivenNodes:
                poseNode = drivenNode['node']
                if poseNode not in poseNodes:
                    continue

                attributes = drivenNode['attributes']
                values = drivenNode['values']
                animCurves = drivenNode['animCurves']
                if not attributes or (len(attributes) != len(animCurves)):
                    continue

                for i, attribute in enumerate(attributes):
                    drivenPlug = poseNode + '.' + attribute
                    if cmds.objExists(drivenPlug):
                        animCurveDescription = animCurves[i]
                        if not animCurveDescription:
                            if cmds.getAttr(drivenPlug, se=True) and not attributeLib.isPlugConnected(drivenPlug, 0):
                                try:
                                    cmds.setAttr(drivenPlug, values[i])
                                except:
                                    cmds.warning('[writeCgPose] Unable to write value on plug {0}'.format(drivenPlug))
                        elif isinstance(animCurveDescription, dict):
                            isDrivenKey = animCurveDescription['drivenKey']
                            if not isDrivenKey:  # not a drivenkeyframe, a classical curve wille be recreated
                                if not attributeLib.isPlugConnected(drivenPlug, 0):
                                    animCurve = animLib.AnimCurve()
                                    animCurve.setAnimCurveDescription(animCurveDescription)
                                    animCurve = animCurve.duplicate(verbose=False)
                                    try:
                                        cmds.connectAttr((animCurve.animCurve + '.output'), drivenPlug)
                                    except:
                                        cmds.warning('[writeCgPose] unable to reconnect anim curve to {0}'.format(drivenPlug))
                                else:
                                    cmds.warning('[writeCgPose] Plug {0} is already connected'.format(drivenPlug))
                            elif attributeLib.checkPlug(driverPlug):
                                staticCurves = True
                                createDefaultKey = False
                                blendWeighted = True
                                if attribute.startswith('scale') or attribute.startswith('poseScale'):
                                    blendWeighted = False
                                preInfinity = animLib.curveInfinityToConstant(animCurveDescription['preAndPostInfinity'][0])
                                postInfinity = animLib.curveInfinityToConstant(animCurveDescription['preAndPostInfinity'][1])
                                for j, driverValue in enumerate(animCurveDescription['keyTime']):
                                    drivenValue = animCurveDescription['keyValue'][j]
                                    itt = animCurveDescription['inTangentType'][j]
                                    ott = animCurveDescription['outTangentType'][j]
                                    animLib.setDrivenKey(driverPlug, driverValue, drivenPlug, drivenValue, staticCurves=staticCurves, blendWeighted=blendWeighted, createDefaultKey=createDefaultKey, itt=itt, ott=ott, preInfinity=preInfinity, postInfinity=postInfinity, verbose=verbose)

                count += 1
                if isinstance(progressBar, QProgressBar):
                    progressBar.setValue(count)

            if isinstance(progressBar, QProgressBar):
                progressBar.reset()
                progressBar.setVisible(False)

    def loadCgPose(self, cgPoseFile, verbose=False):
        """
        """
        if os.path.exists(cgPoseFile):
            with open(cgPoseFile, 'r') as jsonFile:
                obj_dict = json.load(jsonFile)
                if '__class__' in obj_dict:
                    if obj_dict['__class__'] == self.__class__.__name__:
                        if '__production__' in obj_dict:
                            self.production = obj_dict['__production__']

                        if '__version__' in obj_dict:
                            self.version = obj_dict['__version__']

                        if 'drivenNodes' in obj_dict:
                            self.drivenNodes = obj_dict['drivenNodes']


class Control(object):

    '''
    Class to handle the rig control objects
    '''
    def __init__(self, obj):
        '''
        '''
        self.apiObject = None
        self.control = ''
        self.nodesId = []
        self.nodes = []
        self.bindPoseAttrs = []
        self.bindPoseValues = []
        self.parentScale = True
        self.rotateOrder = ControlTemplate.validRotateOrders[0]
        self.mirrorSide = ControlTemplate.validLocations[0]
        self.mirrorType = ControlTemplate.validMirrorTypes[0]

        if cmds.objExists(obj):
            self.control = obj
            objType = typeLib.ObjectType(self.control)
            if objType.isOfType('control'):
                self.updateControl()
            else:
                cmds.warning('[Control] The supplied object {0} is not tagged as control object'.format(obj))
                return None
        else:
            raise ValueError('[Control] Invalid object supplied {0}'.format(obj))

    def __str__(self):
        '''
        Method used to print usefull information about the class
        '''
        return ('{0}'.format(self.control))

    def updateControl(self):
        '''
        '''
        if cmds.objExists(self.control):
            self.apiObject = openMayaUtils.getMObject(self.control)
            self.nodesId = []
            self.nodes = []

            # ==================================================================
            # # Collect the nodesIds
            # #
            # indices = cmds.getAttr('{0}.nodesId'.format(self.control), multiIndices=True)
            # for x in indices:
            #     self.nodesId.append(cmds.getAttr('{0}.nodesId[{1}]'.format(self.control, x)))
            # # Collect the nodes
            # #
            # indices = cmds.getAttr('{0}.nodes'.format(self.control), multiIndices=True)
            # for x in indices:
            #     self.nodes.append(cmds.connectionInfo('{0}.nodes[{1}]'.format(self.control, x), sfd=True).split('.')[0])
            # ==================================================================
            # Collect the nodesIds
            #
            indicesToRemove = []
            indices = cmds.getAttr('{0}.nodesId'.format(self.control), multiIndices=True) or []
            for x in indices:
                inCx = cmds.connectionInfo('{0}.nodes[{1}]'.format(self.control, x), sfd=True)
                if inCx:
                    node = inCx.split('.')[0]
                    identification = cmds.getAttr('{0}.nodesId[{1}]'.format(self.control, x))
                    self.nodesId.append(identification)
                    self.nodes.append(node)
                else:
                    indicesToRemove.append(x)
            # Clean the invalid identifications
            #
            for x in indicesToRemove:
                try:
                    cmds.removeMultiInstance('{0}.nodesId[{1}]'.format(self.control, x))
                    cmds.removeMultiInstance('{0}.nodes[{1}]'.format(self.control, x))
                except:
                    continue

            # Collect the bindPoseAttrs
            #
            indices = cmds.getAttr('{0}.bindPoseAttrs'.format(self.control), multiIndices=True) or []
            for x in indices:
                self.bindPoseAttrs.append(cmds.getAttr('{0}.bindPoseAttrs[{1}]'.format(self.control, x)))
            # Collect the bindPoseValues
            #
            indices = cmds.getAttr('{0}.bindPoseValues'.format(self.control), multiIndices=True) or []
            for x in indices:
                self.bindPoseValues.append(cmds.getAttr('{0}.bindPoseValues[{1}]'.format(self.control, x)))

            if cmds.attributeQuery('parentScale', node=self.control, exists=True):
                self.parentScale = cmds.getAttr('{0}.parentScale'.format(self.control), asString=True)

            if cmds.attributeQuery('rotateOrder', node=self.control, exists=True):
                self.rotateOrder = cmds.getAttr('{0}.rotateOrder'.format(self.control), asString=True)

            if cmds.attributeQuery('mirrorSide', node=self.control, exists=True):
                self.mirrorSide = cmds.getAttr('{0}.mirrorSide'.format(self.control), asString=True)

            if cmds.attributeQuery('mirrorType', node=self.control, exists=True):
                self.mirrorType = cmds.getAttr('{0}.mirrorType'.format(self.control), asString=True)

    @staticmethod
    def copyControlSettings(sourceControl, destinationControl):
        """
        Copy the values of the custom attrs from source control and copy them to the destination control, multis are ignored
        work only on none referenced controls because locked attributes can't be unlocked on ref
        :param sourceControl: The source maya node
        :param destinationControl: The destination maya node
        :return: success state
        :rtyp: boolean
        """
        success = True
        if cmds.objExists(sourceControl) and cmds.objExists(destinationControl):
            if cmds.referenceQuery(destinationControl, isNodeReferenced=True):
                raise RuntimeError('[copyControlSettings] The copy can only be done on none referenced destination control')
                return False

            try:
                cmds.setAttr('{0}.rotateOrder'.format(destinationControl), cmds.getAttr('{0}.rotateOrder'.format(sourceControl)))
            except:
                success *= False

            userDefinedAttrs = cmds.listAttr(sourceControl, ud=True, hasData=True, leaf=True) or []
            for userDefinedAttr in userDefinedAttrs:
                try:
                    if cmds.attributeQuery(userDefinedAttr, n=destinationControl, exists=True):
                        if not cmds.attributeQuery(userDefinedAttr, n=destinationControl, multi=True):  # Special case of multi attributes on controls are not copyed, because handled independantly
                            plugSource = sourceControl + '.' + userDefinedAttr
                            plugDestination = destinationControl + '.' + userDefinedAttr

                            unlocked = None
                            if cmds.getAttr(plugDestination, lock=True):
                                cmds.setAttr(plugDestination, lock=False)
                                unlocked = plugDestination

                            attributeType = cmds.getAttr(plugSource, type=True)
                            if cmds.getAttr(plugDestination, settable=True):
                                if attributeType == 'string':
                                    cmds.setAttr(plugDestination, cmds.getAttr(plugSource), type=attributeType)
                                elif attributeType == 'double3':
                                    double3 = cmds.getAttr(plugSource)[0]
                                    cmds.setAttr(plugDestination, double3[0], double3[1], double3[2], type=attributeType)
                                else:
                                    cmds.setAttr(plugDestination, cmds.getAttr(plugSource))

                            if unlocked:
                                cmds.setAttr(plugDestination, lock=True)

                except:
                    raise
                    success *= False
        else:
            success = False

        return success

    def getControlLocation(self):
        """Return the control mirror side
        :return: location
        :rtype: str
        """
        return self.mirrorSide

    def getControl(self):
        """Return the name of the dag representing this control in a maya scene
        :rtype: Maya dag node
        """
        control = ''
        self.control = openMayaUtils.pathFromMObject(self.apiObject)
        if cmds.objExists(self.control):
            control = self.control
        else:
            raise RuntimeError('[getControl] The control {0} does not exist anymore'.format(self.control))

        return control

    def getControlGroup(self):
        """Get the control group that this control belong to
        :return: controlGroup
        :rtype: ControlGroup or None
        :raises: RuntimeError The control does not exist anymore
        """
        controlGroup = None
        if cmds.objExists(self.control):
            networks = cmds.listConnections('{0}.message'.format(self.control), d=True, s=False, type='network') or []
            if networks:
                for node in networks:
                    if typeLib.ObjectType(node).isOfType('controlGroup'):
                        controlGroup = ControlGroup(node)
                        if not controlGroup.isCgASplit():  # Not on a split, so we can return the cg, else iterate
                            break
        else:
            raise RuntimeError('[getControlGroup] The control {0} does not exist anymore')

        return controlGroup

    def isInDescendants(self, otherControl):
        """Test if a control is in the descendants of the current control
        :param Control otherControl: the control to test
        :rtype: boolean
        """
        isInDescendants = False
        cAllDescendants = self.listRelativesControl(ad=True)
        for c in cAllDescendants:
            if c.getControl() == otherControl.getControl():
                isInDescendants = True

        return isInDescendants

    def listRelativesControl(self, **kwargs):
        """List all relatives to a control group
        :param boolean children/c        : children of cg
        :param boolean parent/p          : parent of cg
        :param boolean allParents/ap     : all parents of cg
        :param boolean allDescendants/ad : all descendants of cg
        :param boolean siblings/s        : siblings of cg
        """
        result = None
        validsArgs = ['nodeType', 'nt', 'children', 'c', 'parent', 'p', 'allParents', 'ap', 'allDescendants', 'ad', 'siblings', 's']
        for arg, value in kwargs.iteritems():
            if arg not in validsArgs:
                raise ValueError('[listRelativesCg] Invalid argument/value {0} {1}'.format(arg, value))
                return result

        if 'children' in kwargs or 'c' in kwargs:
            if kwargs.get('children') or kwargs.get('c'):
                result = []
                outCx = cmds.listConnections('{0}.message'.format(self.control), destination=True, p=True) or []
                if outCx:
                    for cx in outCx:
                        attr = attributeLib.baseAttributeName(cx)
                        if attr != 'nodes':
                            continue

                        node = attributeLib.nodeFromPlug(cx)
                        index = attributeLib.attributeIndexFromPlug(cx, 'nodes')
                        plug = '{0}.nodesId[{1}]'.format(node, index)
                        if cmds.getAttr(plug) == 'parent':  # we are on the children
                            result.append(Control(node))

        elif 'parent' in kwargs or 'p' in kwargs:
            if kwargs.get('parent') or kwargs.get('p'):
                result = []
                indices = cmds.getAttr('{0}.nodesId'.format(self.control), multiIndices=True) or []
                if indices:
                    for index in indices:
                        plug = '{0}.nodesId[{1}]'.format(self.control, index)
                        if cmds.getAttr(plug) == 'parent':
                            inCx = cmds.listConnections('{0}.nodes[{1}]'.format(self.control, index), source=True) or []
                            if inCx:
                                result.append(Control(inCx[0]))

        elif 'siblings' in kwargs or 's' in kwargs:
            if kwargs.get('siblings') or kwargs.get('s'):
                result = []
                cParents = self.listRelativesControl(parent=True)
                if cParents:
                    cChildren = cParents[0].listRelativesControl(children=True)
                    for cChild in cChildren:
                        if cChild.control != self.control:
                            result.append(cChild)
                else:  # All the control without parents are a sibling
                    controlGroup = self.getControlGroup()
                    rigGroup = controlGroup.getRigGroup()
                    if cmds.objExists(rigGroup):
                        children = cmds.listRelatives(rigGroup, c=True, pa=True)
                        for child in children:
                            if typeLib.ObjectType(child).isOfType('root'):
                                outCx = cmds.listConnections('{0}.message'.format(child), d=True, s=False, p=True) or []
                                if outCx:
                                    for plug in outCx:
                                        attr = attributeLib.attributeFromPlug(plug)
                                        if attr == 'nodes':
                                            node = attributeLib.nodeFromPlug(plug)
                                            if node != self.control:
                                                result.append(Control(node))
        elif 'allParents' in kwargs or 'ap' in kwargs:
            if kwargs.get('allParents') or kwargs.get('ap'):
                result = []
                cParents = self.listRelativesControl(parent=True)
                for cParent in cParents:
                    result.append(cParent)
                    result += cParent.listRelativesControl(ap=True)
        elif 'allDescendants' in kwargs or 'ad' in kwargs:
            if kwargs.get('allDescendants') or kwargs.get('ad'):
                result = []
                cChildren = self.listRelativesControl(children=True)
                for cChild in cChildren:
                    # print cgChild
                    result.append(cChild)
                    result += cChild.listRelativesControl(ad=True)

        return result

    def getControlMainChildLoop(self, parentAim):
        """
        Find the direction aim of control toward the descendant that is the most aligned with the direction parentAim
        :param parentAim MVector aim direction of the parent
        :rtyp control: the child control the nearest to the parentAim direction
        """
        axisTolerance = cmds.tolerance(q=True, linear=True)
        cMainChild = None

        maxDot = 0.0

        cChildren = self.listRelativesControl(c=True)
        if cChildren:
            ctrl = self.getControl()
            ctrlPos = cmds.xform(ctrl, q=True, ws=True, t=True)
            # We take the first one if we're the impossibility to find a good candidate
            #
            cMainChild = cChildren[0]

            for cChild in cChildren:
                child = cChild.getControl()
                childPos = cmds.xform(child, q=True, ws=True, t=True)
                childDirection = [.0, .0, .0]
                childDirection[0] = childPos[0] - ctrlPos[0]
                childDirection[1] = childPos[1] - ctrlPos[1]
                childDirection[2] = childPos[2] - ctrlPos[2]

                childDirection = om.MVector(childDirection[0], childDirection[1], childDirection[2])
                cNextChild = cChild
                if mathLib.equivalentTol(childDirection.length(), 0.0, axisTolerance):
                    warningString = child + ' is superposed on ' + ctrl + ', '
                    cNextChild = cChild.getControlMainChildLoop(parentAim)
                    if cNextChild is None:
                        warningString += 'and unable to find suitable child for ' + child
                        childDirection = om.MVector.kZeroVector
                    else:
                        ctrlNextChild = cNextChild.getControl()
                        warningString += 'using ' + ctrlNextChild + ' instead'
                        childPos = cmds.xform(ctrlNextChild, q=True, ws=True, t=True)
                        childDirection = [.0, .0, .0]
                        childDirection[0] = childPos[0] - ctrlPos[0]
                        childDirection[1] = childPos[1] - ctrlPos[1]
                        childDirection[2] = childPos[2] - ctrlPos[2]

                        childDirection = om.MVector(childDirection[0], childDirection[1], childDirection[2])

                    print warningString

                if mathLib.equivalentTol(childDirection.length(), 0.0, axisTolerance):
                    cmds.warning('[getControlMainChildLoop] Unable to get valid direction for joint {0}, skipped'.format(child))
                else:
                    curDot = smks_core.src.python.maths.scalars.utils.normalize() * smks_core.src.python.maths.scalars.utils.normalize()
                    curDot = math.fabs(curDot)
                    if curDot > maxDot:
                        maxDot = curDot
                        cMainChild = cNextChild

        return cMainChild

    def getControlMainChild(self):
        """Retreive the nearest control in the aim direction of c (cParent -> c)
        If c hasn't any parent we evaluate the direction [0, 0, 0] toward c as main direction
        :param joint unicode: le joint.
        :param mixed boolean: si true l'exploration traverse les nodes non joints.
        :rtyp unicode: le fils le plus proche dans la direction du aim vector.
        """
        cMainChild = None
        ctrl = self.getControl()
        if cmds.objExists(ctrl):
            parentAim = self.getControlParentAim(space=0)
            cMainChild = self.getControlMainChildLoop(parentAim)
        else:
            raise ValueError('[getControlMainChild] joint {0} does not exist'.format(ctrl))

        return cMainChild

    def getControlParentAim(self, space):
        """This methos retreive the direction aim of the parent control
        Cette proc�dure r�cup�re la direction "aim" du parent du joint.
        space : 0 = world, 1 = local frame of ctrl, 2 = local frame of parent of ctrl
        :param space int: 0, world, 1 local space of the control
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

        ctrl = self.getControl()
        if cmds.objExists(ctrl):
            ctrlPos = cmds.xform(ctrl, q=True, ws=True, t=True)
            parentAim = [.0, .0, .0]

            cParents = self.listRelativesControl(p=True)

            ctrlParent = ''
            if cParents:
                ctrlParent = cParents[0].getControl()

            if cmds.objExists(ctrlParent):
                parentPos = cmds.xform(ctrlParent, q=True, ws=True, t=True)
                parentAim[0] = ctrlPos[0] - parentPos[0]
                parentAim[1] = ctrlPos[1] - parentPos[1]
                parentAim[2] = ctrlPos[2] - parentPos[2]
            else:
                cmds.warning('[getControlParentAim] {0} has no parent, assuming skeletons face "{1}" direction and using "{2}"'.format(ctrl, sceneFront, sceneUp))
                parentAim[0] = up.x
                parentAim[1] = up.y
                parentAim[2] = up.z

            parentAimVector = om.MVector(parentAim[0], parentAim[1], parentAim[2])

            if mathLib.equivalentTol(parentAimVector.length(), 0.0, axisTolerance):
                cmds.warning('[getControlParentAim] {0} is superposed on {1}, using next parent'.format(ctrlParent, ctrl))
                parentAimVector = cParents[0].getJointParentAim(space)
            else:
                smks_core.src.python.maths.scalars.utils.normalize()

            if space == 1:
                ctrlWorldInverseMatrix = om.MMatrix(cmds.getAttr(ctrl + '.worldInverseMatrix'))
                parentAimVector *= ctrlWorldInverseMatrix
                smks_core.src.python.maths.scalars.utils.normalize()
            elif space == 2:
                parentWorldInverseMatrix = om.MMatrix(cmds.getAttr(ctrlParent + '.worldInverseMatrix'))
                parentAimVector *= parentWorldInverseMatrix
                smks_core.src.python.maths.scalars.utils.normalize()

        else:
            raise ValueError('[getControlParentAim] control {0} does not exist'.format(ctrl))

        return parentAimVector

    @staticmethod
    def searchNodeId(control, nodeId):
        """Search an id in the nodesId multi attr of the current control
        :param str nodeId: the node id to search
        :return: the index found
        :rtype: int
        """
        index = -1
        multiIndices = cmds.getAttr('{0}.nodesId'.format(control), multiIndices=True) or []
        for idx in multiIndices:
            if nodeId == cmds.getAttr('{0}.nodesId[{1}]'.format(control, idx)):
                index = idx
                return idx

        return index

    @staticmethod
    def setNodeIdToMultis(control, node, nodeId):
        """Set a node id to the nodeIds multi attr of a control and connect it to the nodes multi attrs,
        if the id already exist, the connection to the nodes multi attr is replaced
        :param Maya object node: the node to add
        :param str nodeId: the id of the node
        """
        if cmds.objExists(control) and cmds.objExists(node):
            nodeOutPlug = '{0}.message'.format(node)
            index = Control.searchNodeId(control, nodeId)
            if index == -1:
                index = attributeLib.getMultiFirstAvailableIndex(control, 'nodesId')

            inNodesIdPlug = '{0}.nodesId[{1}]'.format(control, index)
            inNodesPlug = '{0}.nodes[{1}]'.format(control, index)

            if attributeLib.checkNodeAttribute(control, ('nodes[{0}]'.format(index))):
                outPlug = cmds.connectionInfo(inNodesPlug, sfd=True)
                if outPlug:
                    cmds.disconnectAttr(outPlug, inNodesPlug)

            cmds.setAttr(inNodesIdPlug, nodeId, type='string')
            cmds.connectAttr(nodeOutPlug, inNodesPlug, force=True)

    @staticmethod
    def removeNodeIdFromMultis(control, nodeId):
        """Remove a node id from the nodeIds multi attr of a control and deconnect the node from the nodes multi attrs,
        :param str nodeId: the id of the node
        """
        if cmds.objExists(control):
            index = Control.searchNodeId(control, nodeId)
            if index != -1:
                inNodesIdPlug = '{0}.nodesId[{1}]'.format(control, index)
                inNodesPlug = '{0}.nodes[{1}]'.format(control, index)

                outPlug = cmds.connectionInfo(inNodesPlug, sfd=True)
                if outPlug:
                    cmds.disconnectAttr(outPlug, inNodesPlug)

                cmds.removeMultiInstance(inNodesIdPlug, b=True)
                cmds.removeMultiInstance(inNodesPlug, b=True)

    def isControlInRelatives(self, otherControl=None, direction='parents'):
        """Test if a control is in the relatives of self
        :param Control otherControl: The relatives
        :param str direction: where to search, parent, children, siblings
        :rtyp boolean: if in relatives
        :raises: ValueError unknown direction type
        """
        isInRelatives = False
        if isinstance(otherControl, Control):
            if direction == 'parents':
                controls = self.listRelativesControl(ap=True)
            elif direction == 'descendants':
                controls = self.listRelativesControl(ad=True)
            elif direction == 'siblings':
                controls = self.listRelativesControl(s=True)
            else:
                raise ValueError('[isControlInRelatives] Unknown direction {0}'.format(direction))

            for c in controls:
                if c.apiObject == otherControl.apiObject:
                    isInRelatives = True
                    break

        return isInRelatives

    def isControlParentOf(self, otherControl=None):
        """Check if a control is the parent of the current control
        :param Control otherControl: the control to check
        :return: True if parent
        :rtype: boolean
        """
        isParent = False
        if cmds.objExists(self.control):
            children = self.listRelativesControl(c=True)
            if children:
                for child in children:
                    if child.apiObject == otherControl.apiObject:
                        isParent = True
                        break

        return isParent

    def parentControlTo(self, otherControl=None, below=True):
        """reparent a control in the fk control hierarchy
        :param Control otherControl: the control to parent the current control
        :param boolean below: if the hierarchy below is handled, or re-parented to the father of the current control
        :return: True if everything is ok
        :rtype: boolean
        """
        if isinstance(otherControl, Control):
            if not self.isInDescendants(otherControl) and not otherControl.isControlParentOf(self):
                otherSk = otherControl.getNode('sk')  # the roots are parented under the sk
                currentRoot = self.getNode('root')
                if not currentRoot:  # not a conventionnal control
                    cmds.warning('[parentControlTo] Control {0} is not a classical control, root not detected'.format(self.getControl()))
                    return

                if not otherSk:  # not a conventionnal control
                    cmds.warning('[parentControlTo] Control {0} is not a classical control, sk not detected'.format(otherControl.getControl()))
                    return

                if below:
                    cmds.parent(currentRoot, otherSk)
                    if not cmds.isConnected('{0}.scale'.format(otherSk), '{0}.inverseScale'.format(currentRoot)):
                        cmds.connectAttr('{0}.scale'.format(otherSk), '{0}.inverseScale'.format(currentRoot), force=True)

                    Control.setNodeIdToMultis(self.getControl(), otherControl, 'parent')
                else:
                    cChildren = self.listRelativesControl(c=True)
                    if cChildren:
                        roots = [cChild.getNode('root') for cChild in cChildren]
                        cParents = self.listRelativesControl(p=True)
                        if cParents:
                            cParent = cParents[0]
                            skParent = cParent.getNode('sk')
                            for root in roots:
                                cmds.parent(root, skParent)
                                if not cmds.isConnected('{0}.scale'.format(skParent), '{0}.inverseScale'.format(root)):
                                    cmds.connectAttr('{0}.scale'.format(skParent), '{0}.inverseScale'.format(root), force=True)
                            for cChild in cChildren:
                                Control.setNodeIdToMultis(cChild.getControl(), cParent, 'parent')
                        else:
                            rigGroup = self.getControlGroup().getRigGroup()
                            for root in roots:
                                if not dagLib.isParentOf(rigGroup, root):
                                    cmds.parent(root, rigGroup)

                            for cChild in cChildren:
                                Control.removeNodeIdFromMultis(cChild.getControl(), 'parent')

                    cmds.parent(currentRoot, otherSk)
                    openMayaUtils.pathFromMObject(self.apiObject)
                    if not cmds.isConnected('{0}.scale'.format(otherSk), '{0}.inverseScale'.format(currentRoot)):
                        cmds.connectAttr('{0}.scale'.format(otherSk), '{0}.inverseScale'.format(currentRoot), force=True)

                    Control.setNodeIdToMultis(self.getControl(), otherControl, 'parent')

        elif otherControl is None:
            self.unparentControl(below=below)

    def unparentControl(self, below=True):
        """Unparent current control ( to the rig group of the controlGroup in fact)
        :param boolean below: if the hierarchy below is handled, or re-parented to the father of the current control
        """
        selfRoot = self.getNode('root')
        cg = self.getControlGroup()
        rigGroup = cg.getRigGroup()
        if below:
            if cmds.objExists(selfRoot) and not dagLib.isParentOf(rigGroup, selfRoot):
                cmds.parent(selfRoot, rigGroup)
                openMayaUtils.pathFromMObject(self.apiObject)
                Control.removeNodeIdFromMultis(self.getControl(), 'parent')
        else:
            cChildren = self.listRelativesControl(c=True)
            if cChildren:
                roots = [cChild.getNode('root') for cChild in cChildren]
                cParents = self.listRelativesControl(p=True)
                if cParents:
                    cParent = cParents[0]
                    skParent = cParent.getNode('sk')
                    for root in roots:
                        cmds.parent(root, skParent)
                        if not cmds.isConnected('{0}.scale'.format(skParent), '{0}.inverseScale'.format(root)):
                            cmds.connectAttr('{0}.scale'.format(skParent), '{0}.inverseScale'.format(root), force=True)
                    for cChild in cChildren:
                        Control.setNodeIdToMultis(cChild.getControl(), cParent, 'parent')
                else:
                    for root in roots:
                        if not dagLib.isParentOf(rigGroup, root):
                            cmds.parent(root, rigGroup)

                    for cChild in cChildren:
                        Control.removeNodeIdFromMultis(cChild.getControl(), 'parent')

            if cmds.objExists(selfRoot) and not dagLib.isParentOf(rigGroup, selfRoot):
                cmds.parent(selfRoot, rigGroup)
                openMayaUtils.pathFromMObject(self.apiObject)
                Control.removeNodeIdFromMultis(self.getControl(), 'parent')

    def getControlBranchRoot(self):
        """Get the root of the current controls branch
        :return: Control
        """
        cBranchRoot = self
        cParents = self.listRelativesControl(p=True)
        if cParents:
            cChildren = cParents[0].listRelativesControl(c=True)
            if len(cChildren) > 1:  # root branch Y
                cBranchRoot = cParents[0]
            else:
                cBranchRoot = cParents[0].getControlBranchRoot()

        return cBranchRoot

    def isPoseNodeExists(self):
        '''
        Check if a pose node exists above a control
        '''
        exists = False
        if cmds.objExists(self.control):
            pose = self.getNode('pose')
            exists = cmds.objExists(pose)

        return exists

    def addPoseNode(self):
        """Add a poseNode above the control object, used to applied pre-defigned pose in the rig driven by SDK for example
        """
        pose = ''
        if cmds.objExists(self.control):
            if self.isPoseNodeExists():
                pose = self.getNode('pose')
            else:
                if cmds.referenceQuery(self.control, isNodeReferenced=True):
                    cmds.warning('[addPoseNode] Unable to add a pose node on a control from a referenced file')

                root = self.getNode('root')
                if not cmds.objExists(root):  # Not a classical control
                    cmds.warning('[addPoseNode] Control {0} is not a classical control, no root detected'.format(self.getControl()))
                    return pose
                # Creation of the pose node
                #
                np = nameLib.NameParser(self.control)
                poseName = 'pose' + '_' + np.getBaseName() + np.getNameIndex()
                if np.getNameSuffix() != '':
                    poseName += '_' + np.getNameSuffix()

                pose = cmds.createNode('joint', name=poseName, parent=root)
                cmds.setAttr('{0}.segmentScaleCompensate'.format(pose), False, lock=True)
                cmds.setAttr('{0}.drawStyle'.format(pose), 2)
                # Create the attribute to specified that this node is a pose
                #
                typeLib.ObjectType(pose).setRigNodeType('pose', lockIt=True)
                # Register the pose node in the control
                #
                idx = attributeLib.getMultiFirstAvailableIndex(self.control, 'nodesId')
                cmds.setAttr('{0}.nodesId[{1}]'.format(self.control, idx), 'pose', type='string')
                cmds.connectAttr('{0}.message'.format(pose), '{0}.nodes[{1}]'.format(self.control, idx))
                self.control = cmds.parent(self.control, pose)[0]
                sk = self.getNode('sk')
                sk = cmds.parent(sk, pose)[0]
                # Connect the rotateOrders
                #
                cmds.connectAttr('{0}.rotateOrder'.format(self.control), '{0}.rotateOrder'.format(pose))
                # Creation of the tweak to avoid shear in the hierarchy below the pose when there is non uniform scale on the pose
                #
                cmds.addAttr(pose, keyable=True, ln='poseScale', at='double3')
                cmds.addAttr(pose, keyable=True, ln='poseScaleX', p='poseScale', at='double', dv=1.0)
                cmds.addAttr(pose, keyable=True, ln='poseScaleY', p='poseScale', at='double', dv=1.0)
                cmds.addAttr(pose, keyable=True, ln='poseScaleZ', p='poseScale', at='double', dv=1.0)
                # lock and hide the unused attributes
                #
                attributeLib.lockAttributes(pose, 'scaleX', 'scaleY', 'scaleZ', 'visibility')
                attributeLib.hideAttributes(pose, 'scaleX', 'scaleY', 'scaleZ', 'visibility')
                # Add the multiplyDivide between the pose and the control toward the sk
                #
                sk = self.getNode('sk')
                sourcePlug = cmds.connectionInfo('{0}.scale'.format(sk), sfd=True)
                if attributeLib.checkPlug(sourcePlug):
                    attributeLib.safeDisconnectAttr(sourcePlug, '{0}.scale'.format(sk))

                multiplyDivide = cmds.createNode('multiplyDivide')
                cmds.connectAttr('{0}.poseScale'.format(pose), '{0}.input1'.format(multiplyDivide))
                cmds.connectAttr('{0}.scale'.format(self.control), '{0}.input2'.format(multiplyDivide))
                cmds.connectAttr('{0}.output'.format(multiplyDivide), '{0}.scale'.format(sk))

                self.updateControl()
        else:
            raise RuntimeError('[addPoseNode] The control {0} does not exist anymore'.format(self.control))

        return pose

    def removePoseNode(self, deleteInputs=True, verbose=False):
        """Remove a pose node previously created above the control
        :return: the pose node removed
        :rtype: Maya dagNode
        """
        pose = ''
        if cmds.objExists(self.control):
            root = self.getNode('root')
            if not cmds.objExists(root):  # Not a classical control
                cmds.warning('[removePoseNode] Control {0} is not a classical control, no root detected'.format(self.getControl()))
                return pose

            if cmds.referenceQuery(self.control, isNodeReferenced=True):
                cmds.warning('[removePoseNode] Unable to add a pose node on a control from a referenced file')

            if self.isPoseNodeExists():
                pose = self.getNode('pose')
                # Transfert the pose matrix to the control
                #
                self.poseToControl(verbose=False)
                ctrl = self.getControl()
                sk = self.getNode('sk')
                try:
                    if not dagLib.isParentOf(root, ctrl):
                        ctrl = cmds.parent(ctrl, root)[0]
                    if not dagLib.isParentOf(root, sk):
                        sk = cmds.parent(sk, root)[0]
                    # Remove the multiplyDivide between the pose and the control toward the sk
                    #
                    sourcePlug = cmds.connectionInfo('{0}.scale'.format(sk), sfd=True)
                    if attributeLib.checkPlug(sourcePlug):
                        node = attributeLib.nodeFromPlug(sourcePlug)
                        if node != self.control and node != pose:
                            cmds.delete(node)  # A multiplyDivide usually
                            attributeLib.safeConnectAttr('{0}.scale'.format(self.control), '{0}.scale'.format(sk))

                    Control.removeNodeIdFromMultis(self.getControl(), 'pose')
                    if deleteInputs:
                        # initialize an MItDependencyGraph iterator to traverse the graph until a dagNode is found,
                        # typically, we have a dagNode as driver, so, we will stop the iterator when a shape or a transform is found
                        #
                        toDelete = dgLib.getUpStreamNodes(pose, doNotTraverseNodes=('dagNode',), exactType=False, verbose=False)
                        inPlugs, outPlugs = [], []
                        for i in range(len(toDelete)):
                            node = toDelete[i]
                            if not cmds.objExists(node):
                                if verbose:
                                    cmds.warning('[removePoseNode] Node ' + node + ' does not exist anymore')
                                continue
                            if verbose:
                                print node

                            plugs = cmds.listConnections(node, source=False, destination=True, plugs=True, connections=True) or []
                            if plugs:
                                for i in xrange(0, len(plugs), 2):
                                    plug = plugs[i]
                                    if verbose:
                                        print '\tDisconnect output: ', plug
                                    temp = attributeLib.unPlug(plug, source=False, dest=True, force=True, verbose=False)
                                    outPlugs.extend(temp)

                            plugs = cmds.listConnections(node, source=True, destination=False, plugs=True, connections=True) or []
                            if plugs:
                                for i in xrange(0, len(plugs), 2):
                                    plug = plugs[i]
                                    if verbose:
                                        print '\tDisconnect input: ', plug
                                    temp = attributeLib.unPlug(plug, source=True, dest=False, force=True, verbose=False)
                                    inPlugs.extend(temp)

                            cmds.delete(node)

                    cmds.delete(pose)
                except:
                    raise

    def setControlLabel(self):
        '''
        Set the label to the control if it is a joint
        '''
        success = True
        if cmds.objExists(self.control) and cmds.objectType(self.control, isAType='joint'):
            nameLib.setLabelsToJoints([self.control])
        else:
            success = False
        return success

    def getNode(self, groupName):
        '''
        '''
        group = ''
        if groupName in self.nodesId:
            try:
                idx = self.nodesId.index(groupName)
                group = self.nodes[idx]
            except:
                group = ''
                raise
        return group

    @staticmethod
    def getControlFromNode(node):
        """
        Get the control from a node
        :param Maya dagNode: node
        :rtyp: Maya dagNode
        :return: control
        """
        ctrl = ''
        if cmds.objExists(node):
            if typeLib.ObjectType(node).isOfType('control'):
                ctrl = node
            else:
                plugs = cmds.connectionInfo(node + '.message', dfs=True) or []
                for plug in plugs:
                    nd = attributeLib.nodeFromPlug(plug)
                    if typeLib.ObjectType(nd).isOfType('control'):
                        ctrl = nd
                        break

        return ctrl

    def cleanBindPose(self):
        """Clean the bindPose attributes of the control
        """
        if cmds.objExists(self.control):
            if cmds.attributeQuery('bindPoseAttrs', node=self.control, exists=True):
                indices = cmds.getAttr('{0}.bindPoseAttrs'.format(self.control), multiIndices=True) or []
                if indices:
                    for indice in indices:
                        cmds.removeMultiInstance('{0}.bindPoseAttrs[{1}]'.format(self.control, indice))
            if cmds.attributeQuery('bindPoseValues', node=self.control, exists=True):
                indices = cmds.getAttr('{0}.bindPoseValues'.format(self.control), multiIndices=True) or []
                if indices:
                    for indice in indices:
                        cmds.removeMultiInstance('{0}.bindPoseValues[{1}]'.format(self.control, indice))

    def setBindPose(self):
        """Set the current control values as the default bindPose
        """
        if cmds.objExists(self.control):
            self.cleanBindPose()
            keyableAttrs = cmds.listAttr(self.control, visible=True, keyable=True, scalar=True, leaf=True, shortNames=True) or []
            if keyableAttrs:
                self.bindPoseAttrs = []
                self.bindPoseValues = []
                idx = 0
                for indice in xrange(len(keyableAttrs)):
                    plug = '{0}.{1}'.format(self.control, keyableAttrs[indice])
                    if cmds.objExists(plug):
                        bpAttrsPlug = '{0}.bindPoseAttrs[{1}]'.format(self.control, idx)
                        cmds.setAttr(bpAttrsPlug, keyableAttrs[indice], type='string')
                        self.bindPoseAttrs.append(keyableAttrs[indice])
                        value = cmds.getAttr(plug)
                        bpValuesPlug = '{0}.bindPoseValues[{1}]'.format(self.control, idx)
                        cmds.setAttr(bpValuesPlug, value)
                        self.bindPoseValues.append(value)
                        idx += 1

    def getBindPose(self):
        """Retreive the current bindPose
        """
        bindPose = {}
        self.bindPoseAttrs = []
        self.bindPoseValues = []
        if cmds.objExists(self.control):
            if cmds.attributeQuery('bindPoseAttrs', node=self.control, exists=True):
                indices = cmds.getAttr('{0}.bindPoseAttrs'.format(self.control), multiIndices=True) or []
                if indices:
                    for indice in xrange(len(indices)):
                        attr = cmds.getAttr('{0}.bindPoseAttrs[{1}]'.format(self.control, indice))
                        value = cmds.getAttr('{0}.bindPoseValues[{1}]'.format(self.control, indice))
                        bindPose[attr] = value
                        self.bindPoseAttrs.append(attr)
                        self.bindPoseValues.append(value)
        return bindPose

    def goToBindPose(self):
        """Set the control to the curent registered pose
        """
        if cmds.objExists(self.control):
            if cmds.attributeQuery('bindPoseAttrs', node=self.control, exists=True):
                indices = cmds.getAttr('{0}.bindPoseAttrs'.format(self.control), multiIndices=True) or []
                if indices:
                    for indice in xrange(len(indices)):
                        attr = cmds.getAttr('{0}.bindPoseAttrs[{1}]'.format(self.control, indice))
                        if cmds.attributeQuery(attr, node=self.control, exists=True):
                            value = cmds.getAttr('{0}.bindPoseValues[{1}]'.format(self.control, indice))
                            try:
                                cmds.setAttr('{0}.{1}'.format(self.control, attr), value)
                            except:
                                continue

    def resetBindPose(self):
        """Reset the bindPose to the default attribute values
        """
        if cmds.objExists(self.control):
            self.cleanBindPose()
            keyableAttrs = cmds.listAttr(self.control, visible=True, keyable=True, leaf=True, shortNames=True) or []
            if keyableAttrs:
                self.bindPoseAttrs = []
                self.bindPoseValues = []
                idx = 0
                for indice in xrange(len(keyableAttrs)):
                    plug = '{0}.{1}'.format(self.control, keyableAttrs[indice])
                    if cmds.objExists(plug):
                        bpAttrsPlug = '{0}.bindPoseAttrs[{1}]'.format(self.control, idx)
                        cmds.setAttr(bpAttrsPlug, keyableAttrs[indice], type='string')
                        self.bindPoseAttrs.append(keyableAttrs[indice])
                        defaults = cmds.attributeQuery(keyableAttrs[indice], node=self.control, listDefault=True)
                        value = defaults[0]
                        bpValuesPlug = '{0}.bindPoseValues[{1}]'.format(self.control, idx)
                        cmds.setAttr(bpValuesPlug, value)
                        self.bindPoseValues.append(value)
                        try:
                            cmds.setAttr(plug, value)
                        except:
                            continue

                        idx += 1

    def getRotationBindPose(self):
        """Get the bindPose in rotation of this control
        """
        bindPoseRotation = [.0, .0, .0]
        if cmds.objExists(self.control):
            if cmds.attributeQuery('bindPoseAttrs', node=self.control, exists=True):
                indices = cmds.getAttr('{0}.bindPoseAttrs'.format(self.control), multiIndices=True) or []
                if indices:
                    for indice in xrange(len(indices)):
                        attr = cmds.getAttr('{0}.bindPoseAttrs[{1}]'.format(self.control, indice))
                        if attr == 'rx':
                            bindPoseRotation[0] = cmds.getAttr('{0}.bindPoseValues[{1}]'.format(self.control, indice))
                        elif attr == 'ry':
                            bindPoseRotation[1] = cmds.getAttr('{0}.bindPoseValues[{1}]'.format(self.control, indice))
                        elif attr == 'rz':
                            bindPoseRotation[2] = cmds.getAttr('{0}.bindPoseValues[{1}]'.format(self.control, indice))

        return bindPoseRotation

    def getTranslationBindPose(self):
        """Get the bindPose in translation of this control
        """
        bindPoseTranslation = [.0, .0, .0]
        if cmds.objExists(self.control):
            if cmds.attributeQuery('bindPoseAttrs', node=self.control, exists=True):
                indices = cmds.getAttr('{0}.bindPoseAttrs'.format(self.control), multiIndices=True) or []
                if indices:
                    for indice in xrange(len(indices)):
                        attr = cmds.getAttr('{0}.bindPoseAttrs[{1}]'.format(self.control, indice))
                        if attr == 'tx':
                            bindPoseTranslation[0] = cmds.getAttr('{0}.bindPoseValues[{1}]'.format(self.control, indice))
                        elif attr == 'ty':
                            bindPoseTranslation[1] = cmds.getAttr('{0}.bindPoseValues[{1}]'.format(self.control, indice))
                        elif attr == 'tz':
                            bindPoseTranslation[2] = cmds.getAttr('{0}.bindPoseValues[{1}]'.format(self.control, indice))

        return bindPoseTranslation

    def getScaleBindPose(self):
        """Get the bindPose in scale of this control
        """
        bindPoseScale = [1.0, 1.0, 1.0]
        if cmds.objExists(self.control):
            if cmds.attributeQuery('bindPoseAttrs', node=self.control, exists=True):
                indices = cmds.getAttr('{0}.bindPoseAttrs'.format(self.control), multiIndices=True) or []
                if indices:
                    for indice in xrange(len(indices)):
                        attr = cmds.getAttr('{0}.bindPoseAttrs[{1}]'.format(self.control, indice))
                        if attr == 'sx':
                            bindPoseScale[0] = cmds.getAttr('{0}.bindPoseValues[{1}]'.format(self.control, indice))
                        elif attr == 'sy':
                            bindPoseScale[1] = cmds.getAttr('{0}.bindPoseValues[{1}]'.format(self.control, indice))
                        elif attr == 'sz':
                            bindPoseScale[2] = cmds.getAttr('{0}.bindPoseValues[{1}]'.format(self.control, indice))

        return bindPoseScale

    def rotateOrderToMTransformationRotateOrder(self):
        '''
        '''
        MTransformationRotateOrders = {0: om.MTransformationMatrix.kXYZ, 1: om.MTransformationMatrix.kXZY, 2: om.MTransformationMatrix.kYXZ, 3: om.MTransformationMatrix.kYZX, 4: om.MTransformationMatrix.kZXY, 5: om.MTransformationMatrix.kZYX}
        return MTransformationRotateOrders[ControlTemplate.validRotateOrders.index(self.rotateOrder)]

    def controlToPose(self, forcePoseNode=False, relative=False, verbose=False):
        """Transfert the current matrix from the control to the pose node
        :param boolean forcePoseNode: force the creation of a poseNode if not present
        :param boolean relative: take account of the local matrix of the pose node
        :param str driverPlug: if specified a driven key is created
        :param str driverValue: if not specified the driven key is created with the current value of the driver
        :param str itt: The in tangent type, or the global in tangent type if not specified
        :param str ott: The out tangent type, or the global out tangent type if not specified
        :param boolean verbose: debug informations
        """
        poseNode = self.getNode('pose')
        if not cmds.objExists(poseNode) and forcePoseNode:
            poseNode = self.addPoseNode()

        if cmds.objExists(poseNode):
            skNode = self.getNode('sk')
            skLocalMatrix = om.MMatrix(cmds.getAttr('{0}.matrix'.format(skNode)))  # We take the sk joint because it has the final scale
            rotateOrder = cmds.getAttr('{0}.rotateOrder'.format(skNode))
            skTransformationMatrix = om.MTransformationMatrix(skLocalMatrix)
            if verbose:
                print('Sk Node {0}'.format(poseNode))
                print('\tTranslation: {0}'.format(skTransformationMatrix.translation(om.MSpace.kTransform)))
                rotation = skTransformationMatrix.rotation()
                rotation.reorderIt(rotateOrder)
                rot = [math.degrees(rotation[0]), math.degrees(rotation[1]), math.degrees(rotation[2])]
                print('\tRotation: {0}'.format(rot))
                print('\tScale: {0}'.format(skTransformationMatrix.scale(om.MSpace.kTransform)))
                print('\tShear: {0}'.format(skTransformationMatrix.shear(om.MSpace.kTransform)))

            if verbose:
                print('Pose Node {0}'.format(poseNode))
            # tweak 02/06/2016 test to ignore the jointOrient in the case of a rig where the pose node is not oriented like the root
            # Example: Tongue DODORAPTOR relative to the deformation of the throat
            #
            jointOrient = cmds.getAttr('{0}.jointOrient'.format(poseNode))[0]
            jointOrient = om.MEulerRotation([math.radians(jointOrient[0]), math.radians(jointOrient[1]), math.radians(jointOrient[2])])
            jointOrientInverseMatrix = om.MMatrix.kIdentity
            if not jointOrient.isZero():
                if verbose:
                    print('\tJointOrient: {0}'.format([math.degrees(jointOrient.x), math.degrees(jointOrient.y), math.degrees(jointOrient.z)]))
                    print('\tCanceling jointOrient...')
                jointOrientInverseMatrix = jointOrient.asMatrix().inverse()

            poseLocalMatrix = om.MMatrix(cmds.getAttr('{0}.matrix'.format(poseNode)))
            poseLocalMatrix *= jointOrientInverseMatrix
            poseTransformationMatrix = om.MTransformationMatrix(poseLocalMatrix)
            if verbose:
                print('\tTranslation: {0}'.format(poseTransformationMatrix.translation(om.MSpace.kTransform)))
                rotation = poseTransformationMatrix.rotation()
                rotation.reorderIt(rotateOrder)
                rot = [math.degrees(rotation[0]), math.degrees(rotation[1]), math.degrees(rotation[2])]
                print('\tRotation: {0}'.format(rot))
                print('\tScale: {0}'.format(poseTransformationMatrix.scale(om.MSpace.kTransform)))
                print('\tShear: {0}'.format(poseTransformationMatrix.shear(om.MSpace.kTransform)))

            matrix = skLocalMatrix * poseLocalMatrix
            if relative:
                matrix *= poseLocalMatrix.inverse()

            transformationMatrix = om.MTransformationMatrix(matrix)
            translation = transformationMatrix.translation(om.MSpace.kTransform)
            rotation = transformationMatrix.rotation()
            rotation.reorderIt(rotateOrder)
            scale = transformationMatrix.scale(om.MSpace.kTransform)
            if relative:
                controlLocalMatrix = om.MMatrix(cmds.getAttr('{0}.matrix'.format(self.control)))
                controlTransformationMatrix = om.MTransformationMatrix(controlLocalMatrix)
                scale = controlTransformationMatrix.scale(om.MSpace.kTransform)
            shear = transformationMatrix.shear(om.MSpace.kTransform)
            if verbose:
                print('Pose node {0}'.format(poseNode))
                print('\tTranslation: {0}'.format(translation))
                rot = [math.degrees(rotation[0]), math.degrees(rotation[1]), math.degrees(rotation[2])]
                print('\tRotation: {0}'.format(rot))
                print('\tScale: {0}'.format(scale))
                print('\tShear: {0}'.format(shear))

            try:
                cmds.setAttr('{0}.translate'.format(self.control), .0, .0, .0, type='double3')
                cmds.setAttr('{0}.rotate'.format(self.control), .0, .0, .0, type='double3')
                cmds.setAttr('{0}.scale'.format(self.control), 1.0, 1.0, 1.0, type='double3')
                cmds.setAttr('{0}.shear'.format(self.control), .0, .0, .0, type='double3')

                cmds.setAttr('{0}.translate'.format(poseNode), translation.x, translation.y, translation.z, type='double3')
                cmds.setAttr('{0}.rotate'.format(poseNode), math.degrees(rotation.x), math.degrees(rotation.y), math.degrees(rotation.z), type='double3')
                cmds.setAttr('{0}.poseScale'.format(poseNode), scale[0], scale[1], scale[2], type='double3')
                cmds.setAttr('{0}.shear'.format(poseNode), shear[0], shear[1], shear[2], type='double3')
            except:
                cmds.warning('[controlToPose] Problem during the transfert of the control values to the pose node ({0} -> {1})'.format(self.control, poseNode))

    def createPose(self, driverPlug, driverValue, driven, staticCurves=True, itt='linear', ott='linear', preInfinity='Constant', postInfinity='Constant', verbose=False):
        """Create a pose between driver plug and the driven
        :param unicode driverPlug: the driver plug
        :param float driverValue: the value of the driver plug
        :param unicode driven: the driven node
        :param str itt: The in tangent type
        :param str ott: The out tangent type
        :param str preInfinity: The behaviour of the animCurve before the first key
        :param str postInfinity: The behaviour of the animCurve after the last key
        :param boolean verbose: debug informations
        :raises: ValueError Invalid driver plug
        """
        driverNode = attributeLib.nodeFromPlug(driverPlug)
        driverAttr = cmds.attributeName(driverPlug, l=True)
        driverPlug = driverNode + '.' + driverAttr
        if attributeLib.checkNodeAttribute(driverNode, driverAttr):
            if not isinstance(driverValue, float):
                cmds.warning('[createPose] Invalid driver value {0} supplied, the current value of the driver plug {1} will be used'.format(driverValue, driverPlug))
                driverValue = cmds.getAttr(driverPlug)

            channels = cmds.listAttr(driven, v=True, k=True, s=True) or []
            for channel in channels:
                # Build the driven plug and retreive its current value
                #
                drivenPlug = ('{0}.{1}'.format(driven, channel))
                if not cmds.getAttr(drivenPlug, se=True):
                    cmds.warning('[createPose] Plug {0} is not settable'.format(drivenPlug))
                    continue

                drivenValue = cmds.getAttr(drivenPlug)
                blendWeighted = True
                if channel.startswith('scale') or channel.startswith('poseScale'):
                    blendWeighted = False

                mainChannelBoxName = mel.eval('$gDummyName = $gChannelBoxName')
                cbPrecision = cmds.channelBox(mainChannelBoxName, query=True, precision=True)

                drivenValue = round(drivenValue, cbPrecision)

                createDefaultKey = True
                animLib.setDrivenKey(driverPlug, driverValue, drivenPlug, drivenValue, staticCurves, blendWeighted, createDefaultKey, itt, ott, preInfinity, postInfinity, verbose)
        else:
            raise ValueError('[createPose] Invalid driver plug {0}'.format(driverPlug))

    def poseToControl(self, verbose=False):
        """Transfert the current matrix from the pose node to the control
        :param boolean absolute: take account of the local matrix of the pose node
        :param boolean verbose: debug informations
        """
        poseNode = self.getNode('pose')
        if not cmds.objExists(poseNode):
            cmds.warning('[poseToControl] Pose node does not exist for control {0}'.format(self.control))
            return

        # tweak 03/06/2016 test to ignore the jointOrient in the case of a rig where the pose node is not oriented like the root
        # Example: Tongue DODORAPTOR relative to the deformation of the throat
        #
        jointOrient = cmds.getAttr('{0}.jointOrient'.format(poseNode))[0]
        jointOrient = om.MEulerRotation([math.radians(jointOrient[0]), math.radians(jointOrient[1]), math.radians(jointOrient[2])])
        jointOrientInverseMatrix = om.MMatrix.kIdentity
        if not jointOrient.isZero():
            if verbose:
                print('\tJointOrient: {0}'.format([math.degrees(jointOrient.x), math.degrees(jointOrient.y), math.degrees(jointOrient.z)]))
                print('\tCanceling jointOrient...')
            jointOrientInverseMatrix = jointOrient.asMatrix().inverse()

        poseLocalMatrix = om.MMatrix(cmds.getAttr('{0}.matrix'.format(poseNode)))
        poseLocalMatrix *= jointOrientInverseMatrix
        rotateOrder = cmds.getAttr('{0}.rotateOrder'.format(poseNode))
        if verbose:
            print('Pose Node {0}'.format(poseNode))
            print('\tTranslation: {0}'.format(om.MTransformationMatrix(poseLocalMatrix).translation(om.MSpace.kTransform)))
            rotation = om.MTransformationMatrix(poseLocalMatrix).rotation()
            rotation.reorderIt(rotateOrder)
            rot = [math.degrees(rotation[0]), math.degrees(rotation[1]), math.degrees(rotation[2])]
            print('\tRotation: {0}'.format(rot))
            print('\tScale: {0}'.format(om.MTransformationMatrix(poseLocalMatrix).scale(om.MSpace.kTransform)))
            print('\tShear: {0}'.format(om.MTransformationMatrix(poseLocalMatrix).shear(om.MSpace.kTransform)))

        skNode = self.getNode('sk')
        skLocalMatrix = om.MMatrix(cmds.getAttr('{0}.matrix'.format(skNode)))  # We take the sk joint because it has the final scale
        if verbose:
            print('Sk Node {0}'.format(skNode))
            print('\tTranslation: {0}'.format(om.MTransformationMatrix(skLocalMatrix).translation(om.MSpace.kTransform)))
            rotation = om.MTransformationMatrix(skLocalMatrix).rotation()
            rotation.reorderIt(rotateOrder)
            rot = [math.degrees(rotation[0]), math.degrees(rotation[1]), math.degrees(rotation[2])]
            print('\tRotation: {0}'.format(rot))
            print('\tScale: {0}'.format(om.MTransformationMatrix(skLocalMatrix).scale(om.MSpace.kTransform)))
            print('\tShear: {0}'.format(om.MTransformationMatrix(skLocalMatrix).shear(om.MSpace.kTransform)))

        matrix = skLocalMatrix * poseLocalMatrix

        transformationMatrix = om.MTransformationMatrix(matrix)
        translation = transformationMatrix.translation(om.MSpace.kTransform)
        rotation = transformationMatrix.rotation()
        rotation.reorderIt(rotateOrder)
        scale = transformationMatrix.scale(om.MSpace.kTransform)
        shear = transformationMatrix.shear(om.MSpace.kTransform)

        if verbose:
            print('Control Node {0}'.format(self.control))
            print('\tTranslation: {0}'.format(translation))
            rot = [math.degrees(rotation[0]), math.degrees(rotation[1]), math.degrees(rotation[2])]
            print('\tRotation: {0}'.format(rot))
            print('\tScale: {0}'.format(scale))
            print('\tShear: {0}'.format(shear))

        cmds.setAttr('{0}.translate'.format(poseNode), .0, .0, .0, type='double3')
        cmds.setAttr('{0}.rotate'.format(poseNode), .0, .0, .0, type='double3')
        cmds.setAttr('{0}.poseScale'.format(poseNode), 1.0, 1.0, 1.0, type='double3')
        cmds.setAttr('{0}.shear'.format(poseNode), .0, .0, .0, type='double3')

        cmds.setAttr('{0}.translate'.format(self.control), translation.x, translation.y, translation.z, type='double3')
        cmds.setAttr('{0}.rotate'.format(self.control), math.degrees(rotation.x), math.degrees(rotation.y), math.degrees(rotation.z), type='double3')
        cmds.setAttr('{0}.scale'.format(self.control), scale[0], scale[1], scale[2], type='double3')
        cmds.setAttr('{0}.shear'.format(self.control), shear[0], shear[1], shear[2], type='double3')

    def mutePose(self):
        """Mute the driven channels of the pose
        """
        poseNode = self.getNode('pose')
        if not cmds.objExists(poseNode):
            cmds.warning('[mutePose] Pose node does not exist for control {0}'.format(self.control))
            return

        channels = ['translateX', 'translateY', 'translateZ', 'rotateX', 'rotateY', 'rotateZ', 'poseScaleX', 'poseScaleY', 'poseScaleZ', 'shearXY', 'shearXZ', 'shearYZ']
        for channel in channels:
            if attributeLib.isPlugConnected('{0}.{1}'.format(poseNode, channel), 0) and not cmds.mute('{0}.{1}'.format(poseNode, channel), query=True):
                cmds.mute('{0}.{1}'.format(poseNode, channel))

    def unmutePose(self):
        """Unmute the driven channels of the pose
        """
        poseNode = self.getNode('pose')
        if not cmds.objExists(poseNode):
            cmds.warning('[unmutePose] Pose node does not exist for control {0}'.format(self.control))
            return

        channels = ['translateX', 'translateY', 'translateZ', 'rotateX', 'rotateY', 'rotateZ', 'poseScaleX', 'poseScaleY', 'poseScaleZ', 'shearXY', 'shearXZ', 'shearYZ']
        for channel in channels:
            if attributeLib.isPlugConnected('{0}.{1}'.format(poseNode, channel), 0) and cmds.mute('{0}.{1}'.format(poseNode, channel), query=True):
                cmds.mute('{0}.{1}'.format(poseNode, channel), disable=True)

    def getConnectedSkinClusters(self):
        """get all the skinClusters connected to the skin node of this control
        :return: list of skinClusters
        :rtype: list
        """
        skinClusters = []
        skNode = self.getNode('sk')
        if cmds.objExists(skNode):
            skinClusters = cmds.listConnections(skNode, s=False, d=True, type='skinCluster') or []
            skinClusters = list(set(skinClusters))

        return skinClusters

    def mirrorTranslate(self, flip=False, verbose=False):
        """Mirror the translations from the current control to its mirror
        :param boolean flip: the values are flipped and not mirrored
        :param boolean verbose: debug informations
        """
        axisTolerance = cmds.tolerance(q=True, linear=True)
        mirror = self.getNode('mirror')
        cMirror = None
        if cmds.objExists(mirror):
            cMirror = Control(mirror)

        mirrorType = self.mirrorType

        translateSource = list(cmds.getAttr('{0}.translate'.format(self.getControl()))[0])
        translate = [.0, .0, .0]
        if cMirror:
            translateDest = list(cmds.getAttr('{0}.translate'.format(cMirror.getControl()))[0])
            if mirrorType == 'joint':
                try:
                    translate[0] = -1.0 * translateSource[0]
                    translate[1] = -1.0 * translateSource[1]
                    translate[2] = -1.0 * translateSource[2]

                    cmds.setAttr('{0}.translate'.format(cMirror.getControl()), translate[0], translate[1], translate[2], type='double3')
                    if flip:
                        translate[0] = -1.0 * translateDest[0]
                        translate[1] = -1.0 * translateDest[1]
                        translate[2] = -1.0 * translateDest[2]
                        cmds.setAttr('{0}.translate'.format(self.getControl()), translate[0], translate[1], translate[2], type='double3')
                except:
                    pass

            elif mirrorType == 'transform':
                axis = dagLib.readNodeAxis(self.getControl())
                rightAxis = axis[2]
                mult = (1.0, 1.0, 1.0)
                if rightAxis.isEquivalent(om.MVector.kXaxisVector, axisTolerance) or rightAxis.isEquivalent(om.MVector.kXnegAxisVector, axisTolerance):
                    mult = (-1.0, 1.0, 1.0)
                elif rightAxis.isEquivalent(om.MVector.kYaxisVector, axisTolerance) or rightAxis.isEquivalent(om.MVector.kYnegAxisVector, axisTolerance):
                    mult = (1.0, -1.0, 1.0)
                elif rightAxis.isEquivalent(om.MVector.kZaxisVector, axisTolerance) or rightAxis.isEquivalent(om.MVector.kZnegAxisVector, axisTolerance):
                    mult = (1.0, 1.0, -1.0)

                try:
                    translate[0] = mult[0] * translateSource[0]
                    translate[1] = mult[1] * translateSource[1]
                    translate[2] = mult[2] * translateSource[2]
                    cmds.setAttr('{0}.translate'.format(cMirror.getControl()), translate[0], translate[1], translate[2], type='double3')
                    if flip:
                        translate[0] = mult[0] * translateDest[0]
                        translate[1] = mult[1] * translateDest[1]
                        translate[2] = mult[2] * translateDest[2]
                        cmds.setAttr('{0}.translate'.format(self.getControl()), translate[0], translate[1], translate[2], type='double3')
                except:
                    pass

            elif mirrorType == 'orientation':
                axis = dagLib.readNodeAxis(self.getControl())
                rightAxis = axis[2]
                mult = (1.0, 1.0, 1.0)
                if rightAxis.isEquivalent(om.MVector.kXaxisVector, axisTolerance) or rightAxis.isEquivalent(om.MVector.kXnegAxisVector, axisTolerance):
                    mult = (1.0, 1.0, 1.0)
                elif rightAxis.isEquivalent(om.MVector.kYaxisVector, axisTolerance) or rightAxis.isEquivalent(om.MVector.kYnegAxisVector, axisTolerance):
                    mult = (1.0, 1.0, 1.0)
                elif rightAxis.isEquivalent(om.MVector.kZaxisVector, axisTolerance) or rightAxis.isEquivalent(om.MVector.kZnegAxisVector, axisTolerance):
                    mult = (1.0, 1.0, 1.0)

                try:
                    translate[0] = mult[0] * translateSource[0]
                    translate[1] = mult[1] * translateSource[1]
                    translate[2] = mult[2] * translateSource[2]
                    cmds.setAttr('{0}.translate'.format(cMirror.getControl()), translate[0], translate[1], translate[2], type='double3')
                    if flip:
                        translate[0] = mult[0] * translateDest[0]
                        translate[1] = mult[1] * translateDest[1]
                        translate[2] = mult[2] * translateDest[2]
                        cmds.setAttr('{0}.translate'.format(self.getControl()), translate[0], translate[1], translate[2], type='double3')
                except:
                    pass
        # No mirror control found
        #
        else:
            if mirrorType != 'none':
                axis = dagLib.readNodeAxis(self.getControl())
                rightAxis = axis[2]
                mult = (1.0, 1.0, 1.0)
                if rightAxis.isEquivalent(om.MVector.kXaxisVector, axisTolerance) or rightAxis.isEquivalent(om.MVector.kXnegAxisVector, axisTolerance):
                    if not flip:
                        mult = (.0, 1.0, 1.0)
                    else:
                        mult = (-1.0, 1.0, 1.0)
                elif rightAxis.isEquivalent(om.MVector.kYaxisVector, axisTolerance) or rightAxis.isEquivalent(om.MVector.kYnegAxisVector, axisTolerance):
                    if not flip:
                        mult = (1.0, .0, 1.0)
                    else:
                        mult = (1.0, -1.0, 1.0)
                elif rightAxis.isEquivalent(om.MVector.kZaxisVector, axisTolerance) or rightAxis.isEquivalent(om.MVector.kZnegAxisVector, axisTolerance):
                    if not flip:
                        mult = (1.0, 1.0, 0.0)
                    else:
                        mult = (1.0, 1.0, -1.0)

                try:
                    translate[0] = mult[0] * translateSource[0]
                    translate[1] = mult[1] * translateSource[1]
                    translate[2] = mult[2] * translateSource[2]

                    cmds.setAttr('{0}.translate'.format(self.getControl()), translate[0], translate[1], translate[2], type='double3')
                except:
                    pass

    def mirrorRotate(self, flip=False, verbose=False):
        """Mirror the rotations from the current control to its mirror
        :param boolean restorePose: if the value from the pose node must be transfered on the control before the mirror
        :param boolean flip: the values are flipped and not mirrored
        :param boolean verbose: debug informations
        """
        axisTolerance = cmds.tolerance(q=True, linear=True)
        mirror = self.getNode('mirror')
        cMirror = None
        if cmds.objExists(mirror):
            cMirror = Control(mirror)

        mirrorType = self.mirrorType

        rotateSource = list(cmds.getAttr('{0}.rotate'.format(self.getControl()))[0])
        rotate = [.0, .0, .0]
        if cMirror:
            rotateOrder = cmds.getAttr('{0}.rotateOrder'.format(self.getControl()))
            rotateDest = list(cmds.getAttr('{0}.rotate'.format(cMirror.getControl()))[0])
            if cmds.getAttr('{0}.rotateOrder'.format(cMirror.getControl()), se=True):
                cmds.setAttr('{0}.rotateOrder'.format(cMirror.getControl()), rotateOrder)
            else:
                cmds.warning('[mirrorRotate] source and destination rotateOrders are different, unable to change rotate order destination')

            if mirrorType == 'joint':
                try:
                    rotate[0] = 1.0 * rotateSource[0]
                    rotate[1] = 1.0 * rotateSource[1]
                    rotate[2] = 1.0 * rotateSource[2]

                    cmds.setAttr('{0}.rotate'.format(cMirror.getControl()), rotate[0], rotate[1], rotate[2], type='double3')
                    if flip:
                        rotate[0] = 1.0 * rotateDest[0]
                        rotate[1] = 1.0 * rotateDest[1]
                        rotate[2] = 1.0 * rotateDest[2]
                        cmds.setAttr('{0}.rotate'.format(self.getControl()), rotate[0], rotate[1], rotate[2], type='double3')
                except:
                    pass

            elif mirrorType == 'transform':
                axis = dagLib.readNodeAxis(self.getControl())
                rightAxis = axis[2]
                mult = (1.0, 1.0, 1.0)
                if rightAxis.isEquivalent(om.MVector.kXaxisVector, axisTolerance) or rightAxis.isEquivalent(om.MVector.kXnegAxisVector, axisTolerance):
                    mult = (1.0, -1.0, -1.0)
                elif rightAxis.isEquivalent(om.MVector.kYaxisVector, axisTolerance) or rightAxis.isEquivalent(om.MVector.kYnegAxisVector, axisTolerance):
                    mult = (-1.0, 1.0, -1.0)
                elif rightAxis.isEquivalent(om.MVector.kZaxisVector, axisTolerance) or rightAxis.isEquivalent(om.MVector.kZnegAxisVector, axisTolerance):
                    mult = (-1.0, -1.0, 1.0)

                try:
                    rotate[0] = mult[0] * rotateSource[0]
                    rotate[1] = mult[1] * rotateSource[1]
                    rotate[2] = mult[2] * rotateSource[2]
                    cmds.setAttr('{0}.rotate'.format(cMirror.getControl()), rotate[0], rotate[1], rotate[2], type='double3')
                    if flip:
                        rotate[0] = mult[0] * rotateDest[0]
                        rotate[1] = mult[1] * rotateDest[1]
                        rotate[2] = mult[2] * rotateDest[2]
                        cmds.setAttr('{0}.rotate'.format(self.getControl()), rotate[0], rotate[1], rotate[2], type='double3')
                except:
                    pass

            elif mirrorType == 'orientation':
                axis = dagLib.readNodeAxis(self.getControl())
                rightAxis = axis[2]
                mult = (1.0, 1.0, 1.0)
                if rightAxis.isEquivalent(om.MVector.kXaxisVector, axisTolerance) or rightAxis.isEquivalent(om.MVector.kXnegAxisVector, axisTolerance):
                    mult = (1.0, 1.0, 1.0)
                elif rightAxis.isEquivalent(om.MVector.kYaxisVector, axisTolerance) or rightAxis.isEquivalent(om.MVector.kYnegAxisVector, axisTolerance):
                    mult = (1.0, 1.0, 1.0)
                elif rightAxis.isEquivalent(om.MVector.kZaxisVector, axisTolerance) or rightAxis.isEquivalent(om.MVector.kZnegAxisVector, axisTolerance):
                    mult = (1.0, 1.0, 1.0)

                try:
                    rotate[0] = mult[0] * rotateSource[0]
                    rotate[1] = mult[1] * rotateSource[1]
                    rotate[2] = mult[2] * rotateSource[2]
                    cmds.setAttr('{0}.rotate'.format(cMirror.getControl()), rotate[0], rotate[1], rotate[2], type='double3')
                    if flip:
                        rotate[0] = mult[0] * rotateDest[0]
                        rotate[1] = mult[1] * rotateDest[1]
                        rotate[2] = mult[2] * rotateDest[2]
                        cmds.setAttr('{0}.rotate'.format(self.getControl()), rotate[0], rotate[1], rotate[2], type='double3')
                except:
                    pass

        # No mirror control found
        #
        else:
            if mirrorType != 'none':
                axis = dagLib.readNodeAxis(self.getControl())
                rightAxis = axis[2]
                mult = (1.0, 1.0, 1.0)
                if rightAxis.isEquivalent(om.MVector.kXaxisVector, axisTolerance) or rightAxis.isEquivalent(om.MVector.kXnegAxisVector, axisTolerance):
                    if not flip:
                        mult = (1.0, 0.0, 0.0)
                    else:
                        mult = (1.0, -1.0, -1.0)
                elif rightAxis.isEquivalent(om.MVector.kYaxisVector, axisTolerance) or rightAxis.isEquivalent(om.MVector.kYnegAxisVector, axisTolerance):
                    if not flip:
                        mult = (.0, 1.0, .0)
                    else:
                        mult = (-1.0, 1.0, -1.0)
                elif rightAxis.isEquivalent(om.MVector.kZaxisVector, axisTolerance) or rightAxis.isEquivalent(om.MVector.kZnegAxisVector, axisTolerance):
                    if not flip:
                        mult = (0.0, 0.0, 1.0)
                    else:
                        mult = (-1.0, -1.0, 1.0)

                try:
                    rotate[0] = mult[0] * rotateSource[0]
                    rotate[1] = mult[1] * rotateSource[1]
                    rotate[2] = mult[2] * rotateSource[2]

                    cmds.setAttr('{0}.rotate'.format(self.getControl()), rotate[0], rotate[1], rotate[2], type='double3')
                except:
                    pass

    def mirrorScale(self, flip=False, verbose=False):
        """Mirror the scale from the current control to its mirror
        :param boolean restorePose: if the value from the pose node must be transfered on the control before the mirror
        :param boolean flip: the values are flipped and not mirrored
        :param boolean verbose: debug informations
        """
        mirror = self.getNode('mirror')
        cMirror = None
        if cmds.objExists(mirror):
            cMirror = Control(mirror)

        scaleSource = list(cmds.getAttr('{0}.scale'.format(self.getControl()))[0])
        scale = [1.0, 1.0, 1.0]
        if cMirror:
            scaleDest = list(cmds.getAttr('{0}.scale'.format(cMirror.getControl()))[0])
            try:
                scale[0] = 1.0 * scaleSource[0]
                scale[1] = 1.0 * scaleSource[1]
                scale[2] = 1.0 * scaleSource[2]

                cmds.setAttr('{0}.scale'.format(cMirror.getControl()), scale[0], scale[1], scale[2], type='double3')
                if flip:
                    scale[0] = 1.0 * scaleDest[0]
                    scale[1] = 1.0 * scaleDest[1]
                    scale[2] = 1.0 * scaleDest[2]
                    cmds.setAttr('{0}.scale'.format(self.getControl()), scale[0], scale[1], scale[2], type='double3')
            except:
                pass

    def mirrorPose(self, restorePose=False, flip=False, verbose=False):
        """Mirror the pose from the current control to its mirror, if the control is on the middle, the mirror is applied inplace
        :param boolean restorePose: if the value from the pose node must be transfered on the control before the mirror
        :param boolean flip: the values are flipped and not mirrored
        :param boolean verbose: debug informations
        """
        mirror = self.getNode('mirror')
        cMirror = None
        if cmds.objExists(mirror):
            cMirror = Control(mirror)

        if restorePose:
            self.poseToControl()
            if cMirror:
                cMirror.poseToControl()

        self.mirrorTranslate(flip, verbose)
        self.mirrorRotate(flip, verbose)
        self.mirrorScale(flip, verbose)

    def isDynamicControl(self):
        """
        Check if a control is a control with a dynamique rig attached
        :rtyp: boolean
        """
        isDyn = False
        if cmds.objExists(self.control):
            dyn = self.getNode('dyn')
            if cmds.objExists(dyn):
                isDyn = True

        return isDyn

    def displayHandle(self, state=True):
        """
        Display the handle of the control
        :param state: True, displayed
        """
        if cmds.objExists(self.control):
            plug = '{0}.displayHandle'.format(self.control)
            if cmds.getAttr(plug, settable=True):
                try:
                    cmds.setAttr(plug, state)
                except:
                    pass

    def displaySk(self, state=True):
        """
        Display the sk of the control
        :param state: True, displayed
        """
        if cmds.objExists(self.control):
            sk = self.getNode('sk')
            if cmds.objExists(sk):
                if state:
                    riggingLib.setJointDrawStyle(sk, drawStyle='Bone')
                else:
                    riggingLib.setJointDrawStyle(sk, drawStyle='None')


def getObjectLocation(node, tolerance=.0001):
        '''
        Method to get the location (left, right or middle of a nsTpl node, based on the world position of the node
        '''
        if cmds.objExists(node):
            tolerance = math.fabs(tolerance)
            if cmds.objectType(node, isAType='transform'):  # the supplied object is a transform or a derivated type
                wordlPos = cmds.xform(node, query=True, rp=True, a=True, ws=True)
                xpos = round(wordlPos[0], 10)  # round to 10 digits to avoid floating point imprecision in maya

                if mathLib.equivalentTol(xpos, .0, tolerance):  # if mathLib.almostEqualRelative(xpos, .0, tolerance):
                    return 'middle'
                elif xpos > tolerance:
                    return 'left'
                elif xpos < (tolerance * -1.0):
                    return 'right'
                else:
                    return 'none'
            else:
                raise ValueError('[getObjectLocation] The supplied object {0} is not a transform or a derivated type'.format(node))
                return ''
        else:
            raise ValueError('[getObjectLocation] The supplied object {0} does not exist'.format(node))
            return ''


class Template(object):
    '''
    Class to handle the facial nsTpl
    '''
    __version__ = 1.0

    def __init__(self, templateGrp='', production='', version=__version__):
        self.template = {'__class__': self.__class__.__name__, '__production__': production, '__version__': version}
        self.template['tplJoints'] = self.updateTemplate(templateGrp)

    def updateTemplate(self, templateGrp):
        '''
        '''
        tplJoints = []
        if not cmds.objExists(templateGrp):
            return tplJoints
        # Retreive all the tpl joints and fill the class
        #
        joints = cmds.listRelatives(templateGrp, ad=True, pa=True, type='joint') or []
        joints = dagLib.sortByHierarchyDepth(joints, 'joint', True)
        for joint in joints:
            if typeLib.ObjectType(joint).isOfType('controlTemplate'):
                tplJoint = {}
                tplJoint['tplName'] = joint
                # Fill the nsTpl node attributes
                #
                templateAttributes = list(set((cmds.listAttr(joint, ud=True) or []) + (cmds.listAttr(joint, cb=True) or [])))
                if not templateAttributes:
                    continue
                tplAttributes = {}
                for templateAttribute in templateAttributes:
                    if templateAttribute == 'nodeType':
                        continue
                    tplAttributes[templateAttribute] = cmds.getAttr('{0}.{1}'.format(joint, templateAttribute))
                tplJoint['tplAttributes'] = tplAttributes
                # Fill shapes settings
                #
                shps = cmds.listRelatives(joint, pa=True, shapes=True, noIntermediate=True) or []
                if shps:
                    tplJoint['tplShapes'] = shps
                    tplShapesAttributes = {}
                    for shp in shps:
                        tplShapeAttributes = {}
                        shapeAttributes = list(set((cmds.listAttr(shp, k=True, v=True, scalar=True, multi=True) or []) + (cmds.listAttr(shp, cb=True, v=True, scalar=True, multi=True) or [])))
                        for shapeAttribute in shapeAttributes:
                            tplShapeAttributes[shapeAttribute] = cmds.getAttr('{0}.{1}'.format(shp, shapeAttribute))
                        tplShapesAttributes[shp] = tplShapeAttributes
                    tplJoint['tplShapesAttributes'] = tplShapesAttributes
                # Fill the position settings
                #
                handleObject = joint
                pointConstraint = dgLib.getPrunedFirstTypedConnected('pointConstraint', joint, False, True, False, 'dagNode', -1, False)
                if cmds.objExists(pointConstraint):
                    targets = animLib.getConstraintTargets(pointConstraint, returnType='nodes', verbose=False)  # Retreive adj locator
                    if targets:
                        handleObject = targets[0]
                tplJoint['tplHandle'] = handleObject
                handlePositiong = {}
                handlePositiong['translation'] = cmds.xform(handleObject, query=True, worldSpace=True, translation=True)
                handlePositiong['rotateOrder'] = cmds.getAttr('{0}.rotateOrder'.format(handleObject))
                handlePositiong['rotation'] = cmds.xform(handleObject, query=True, worldSpace=True, rotation=True)
                handlePositiong['scale'] = cmds.xform(handleObject, query=True, objectSpace=True, relative=True, scale=True)
                handlePositiong['shear'] = cmds.xform(handleObject, query=True, objectSpace=True, relative=True, shear=True)

                tplJoint['tplHandlePositiong'] = handlePositiong
                tplJoints.append(tplJoint)

        return tplJoints

    def getHandleName(self, index):
        '''
        '''
        tplHandle = ''
        tplJoints = self.template['tplJoints']
        if index in xrange(len(tplJoints)):
            tplJoint = tplJoints[index]
            tplHandle = tplJoint['tplHandle']
        else:
            raise ValueError('[getHandleName] Invalid index {0}'.format(index))
        return tplHandle

    def getTplName(self, index):
        '''
        '''
        tplName = ''
        tplJoints = self.template['tplJoints']
        if index in xrange(len(tplJoints)):
            tplJoint = tplJoints[index]
            tplName = tplJoint['tplName']
        else:
            raise ValueError('[getTplName] Invalid index {0}'.format(index))
        return tplName

    def saveTemplatePlacement(self, path, force=False):
        '''
        '''
        path = os.path.abspath(path)
        extension = os.path.splitext(path)[1][1:]
        path = path.replace(extension, 'json')  # to be sure extension is .json
        if os.path.isfile(path) and not force:
            raise RuntimeError('[saveTemplatePlacement] Filename {0} already exists'.format(path))
            return False
        if not len(self.template['tplJoints']):
            raise RuntimeError('[saveTemplatePlacement] No nsTpl to save')
        with open(path, "w") as fichier:
            json.dump(self.template, fichier, indent=4, separators=(',', ': '), sort_keys=False)

    def loadTemplatePlacement(self, path):
        '''
        '''
        path = os.path.abspath(path)
        if not os.path.isfile(path):
            raise RuntimeError('[loadTemplatePlacement] Filename {0} does not exist'.format(path))
            return False
        with open(path, "r") as fichier:
            try:
                obj_dict = json.load(fichier)
                if '__class__' in obj_dict:
                    classType = obj_dict['__class__']
                    if not classType == 'Template':
                        cmds.error('[loadTemplatePlacement] The supplied file {0} is not a Template Placement file'.format(path))
                    else:
                        if '__version__' in obj_dict:
                            version = obj_dict['__version__']
                            if version < Template.__version__:
                                print('[loadTemplatePlacement] The file is from an older version')
                        else:
                            print('[loadTemplatePlacement] Unknown file version')
                        self.template = obj_dict
                else:
                    cmds.error('[loadTemplatePlacement] No __class__ key found in file {0}'.format(path))
            except:
                raise RuntimeError('[loadTemplatePlacement] Unable to load json file {0}'.format(path))

    def applyTemplate(self, templateGrp, searchStr='', replaceStr='', addPrefix='', verbose=False):
        '''
        '''
        if not cmds.objExists(templateGrp):
            raise ValueError('[applyTemplate] Invalid nsTpl group supplied: {0}'.format(templateGrp))
        tplJoints = self.template['tplJoints']
        for tplJoint in tplJoints:
            tplObject = addPrefix + tplJoint['tplName'].replace(searchStr, replaceStr)
            if not cmds.objExists(tplObject):
                continue
            # Handle attributes
            #
            if 'tplAttributes' in tplJoint:
                if verbose:
                    print('Applying nsTpl attributes to {0}'.format(tplObject))
                attributes = tplJoint['tplAttributes']
                items = attributes.items()
                for attribute, value in items:
                    if not attributeLib.checkNodeAttribute(tplObject, attribute):
                        continue
                    valueType = type(value).__name__
                    if verbose:
                        print('\tAttribute/value/type: {0}/{1}/{2}'.format(attribute, value, valueType))
                    if valueType != 'unicode' and valueType != 'str':
                        try:
                            cmds.setAttr('{0}.{1}'.format(tplObject, attribute), value)
                        except:
                            if verbose:
                                cmds.warning('Unable to set {0}'.format(attribute))
                            pass
                    else:
                        try:
                            cmds.setAttr('{0}.{1}'.format(tplObject, attribute), value, type='string')
                        except:
                            if verbose:
                                cmds.warning('Unable to set {0}'.format(attribute))
                            pass
            # Handle positionning
            #
            if 'tplHandle' in tplJoint:
                handleObject = addPrefix + tplJoint['tplHandle'].replace(searchStr, replaceStr)
                if not cmds.objExists(handleObject):
                    continue
                if 'tplHandlePositiong' in tplJoint:
                    if verbose:
                        print('Applying handle positiong to {0}'.format(handleObject))
                    handlePositiong = tplJoint['tplHandlePositiong']
                    items = handlePositiong.items()
                    for key, value in items:
                        valueType = type(value).__name__
                        if verbose:
                            print('\tKey/value/type: {0}/{1}/{2}'.format(key, value, valueType))
                        if valueType == 'list':
                            try:
                                if key == 'translation':
                                    cmds.xform(handleObject, worldSpace=True, translation=value)
                                if key == 'rotation':
                                    cmds.xform(handleObject, worldSpace=True, rotation=value)
                                if key == 'scale':
                                    cmds.xform(handleObject, objectSpace=True, scale=value)
                                if key == 'shear':
                                    cmds.xform(handleObject, objectSpace=True, shear=value)
                            except:
                                if verbose:
                                    cmds.warning('Unable to set {0}'.format(key))
                                pass
                        else:
                            attribute = key
                            if not attributeLib.checkNodeAttribute(handleObject, attribute):
                                continue

                            if valueType == 'str' or valueType == 'unicode':  # RotateOrder for example
                                try:
                                    cmds.setAttr('{0}.{1}'.format(handleObject, attribute), value, type='string')
                                except:
                                    if verbose:
                                        cmds.warning('Unable to set attribute {0}'.format(attribute))
                                    pass
                            else:
                                try:
                                    cmds.setAttr('{0}.{1}'.format(handleObject, attribute), value)
                                except:
                                    if verbose:
                                        cmds.warning('Unable to set attribute {0}'.format(attribute))
                                    pass
            # Handle shapes
            #
            if 'tplShapes' in tplJoint:
                tplShapes = tplJoint['tplShapes']
                if 'tplShapesAttributes' in tplJoint:
                    tplShapesAttributes = tplJoint['tplShapesAttributes']
                    for tplShape in tplShapes:
                        tplShapeNode = addPrefix + tplShape.replace(searchStr, replaceStr)
                        if not cmds.objExists(tplShapeNode):
                            continue
                        if verbose:
                            print('Applying shape attributes to {0}'.format(tplShapeNode))
                        shapeAttributes = tplShapesAttributes[tplShape]
                        items = shapeAttributes.items()
                        for shapeAttribute, value in items:
                            if not attributeLib.checkNodeAttribute(tplShapeNode, shapeAttribute):
                                continue

                            valueType = type(value).__name__
                            if verbose:
                                print('\tAttribute/value/type: {0}/{1}/{2}'.format(shapeAttribute, value, valueType))
                            try:
                                cmds.setAttr('{0}.{1}'.format(tplShapeNode, shapeAttribute), value)
                                if verbose:
                                    command = 'cmds.setAttr("{0}.{1}", {2})'.format(tplShape, shapeAttribute, value)
                                    print(command)
                            except:
                                if verbose:
                                    cmds.warning('Unable to set attribute {0}'.format(shapeAttribute))
                                pass

        self.updateTemplate(templateGrp)


def getSceneControlGroups():
    '''
    Get all the control groups in a scene
    '''
    controlGroups = []
    networks = cmds.ls(type='network') or []
    if networks:
        for i, network in enumerate(networks):  # @UnusedVariable
            if typeLib.ObjectType(network).isOfType('controlGroup'):
                controlGroups.append(ControlGroup(network))

    return controlGroups


def getSceneTopLevelControlGroups():
    '''
    Get all the topLevel control group
    '''
    topLevelControlGroups = []
    networks = cmds.ls(type='network') or []
    if networks:
        for i, network in enumerate(networks):  # @UnusedVariable
            if typeLib.ObjectType(network).isOfType('controlGroup'):
                parents = ControlGroup(network).listRelativesCg(p=True)
                if not len(parents):
                    topLevelControlGroups.append(ControlGroup(network))

    return topLevelControlGroups


def getNamedControlGroups(name):
    '''
    Get all the control groups in a scene with name
    '''
    controlGroups = []
    networks = cmds.ls(type='network') or []
    if networks:
        for i, network in enumerate(networks):  # @UnusedVariable i
            if typeLib.ObjectType(network).isOfType('controlGroup'):
                otherName = ControlGroup(network).getControlGroup()
                if name == otherName:
                    controlGroups.append(ControlGroup(network))

    return controlGroups


def isControlGroupExists(cgName):
    '''
    Verify if in a Maya scene, a control group already exists
    '''
    exists = False
    networks = cmds.ls(type='network') or []
    if networks:
        for i, network in enumerate(networks):  # @UnusedVariable i
            if typeLib.ObjectType(network).isOfType('controlGroup'):
                otherCgName = ControlGroup(network).name
                if otherCgName == cgName:
                    exists = True
                    break

    return exists


def isControlGroup(cg):
    '''
    Test if the supplied node is a control group
    '''
    isControlGroup = False
    if cmds.objExists(cg) and typeLib.ObjectType(cg).isOfType('controlGroup'):
        isControlGroup = True

    return isControlGroup


def isControl(ctrl):
    '''
    Test if the supplied node is a control
    '''
    isControl = False
    if cmds.objExists(ctrl) and typeLib.ObjectType(ctrl).isOfType('control'):
        isControl = True

    return isControl


def sortControlGroupsByHierarchyDepth(cgList):
    '''
    '''
    cgSorted = []
    if isinstance(cgList, list) and len(cgList) > 0:
        cgRootList = []
        cgDepthList = []
        for cg in cgList:
            cgRoot = cg.getControlGroupRoot()
            if cgRoot:
                apiObj = cgRoot.apiObject
                if apiObj not in cgRootList:
                    cgRootList.append(apiObj)

        if len(cgRootList) > 1:
            raise RuntimeError('All controlGroup nodes should be in the same hierarchy to be depth sorted')

        for i in range(len(cgList)):
            cgDepthList.append(cgList[i].getControlGroupDepth())

        cgSorted = sortLib.sortIntWeightedArray(cgList, cgDepthList)

    return cgSorted


def objectSetToControlGroup(objectSet):
    """From an objectSet, will return the associated controlGroup
    :param str objectSet: Maya objectSet
    :return: The found ControlGroup
    :rtype: ControlGroup, None if not found
    """
    cg = None
    if cmds.objExists(objectSet) and cmds.objectType(objectSet, isAType='objectSet'):
        outCx = cmds.connectionInfo('{0}.message'.format(objectSet), dfs=True) or []
        if outCx:
            for cx in outCx:
                node = attributeLib.nodeFromPlug(cx)
                if typeLib.ObjectType(node).isOfType('controlGroup'):
                    cg = ControlGroup(node)
                    break

    return cg


def isControlObjectInList(controlObject, controlList=()):
    """Check if the object Control is in a list
    :param Control c : control to check
    :param list controlList: list of Control objects
    :rtype: boolean
    """
    isControlInList = False
    if isinstance(controlObject, (ControlTemplate, ControlGroup, Control)) and hasattr(controlObject, 'apiObject'):
        for ctrl in controlList:
            if isinstance(ctrl, (ControlTemplate, ControlGroup, Control)) and hasattr(ctrl, 'apiObject'):
                if ctrl.apiObject == controlObject.apiObject:  # already stored
                    isControlInList = True
                    break
    else:
        raise ValueError('[isControlObjectInList] Invalid Control supplied')

    return isControlInList


def setControlAimUpTranslation(c=None, axe='up', mode='reverse', verbose=False):
    """
    """
    validAxes = ['aim', 'up', 'T']
    validModes = ['none', 'reverse', 'reset']

    if axe not in validAxes:
        raise ValueError('[setControlAimUpTranslation] Invalid axe {0} supplied, valid axes {1}'.format(axe, mode))

    if mode not in validModes:
        raise ValueError('[setControlAimUpTranslation] Invalid mode {0} supplied, valid validModes {1}'.format(mode, validModes))

    if isinstance(c, Control):
        sk = c.getNode('sk')
        parent = ''
        cParents = c.listRelativesControl(p=True)
        if cParents:
            cParent = cParents[0]
            parent = cParent.getNode('sk')
        else:
            parent = c.getNode('root')

        if verbose:
            print 'Calculate', sk, 'in the aimUp space of', parent

        posAimUp = skeletonLib.extractJointMorphoValues(sk, parent)
        if verbose:
            print 'Translate in parent ', parent, ' aim/up:', posAimUp

        if axe == 'aim':
            if mode == 'reverse':
                posAimUp.x *= -1
            elif mode == 'reset':
                posAimUp.x *= 0
            elif mode == 'none':
                posAimUp.x *= 1
        elif axe == 'up':
            if mode == 'reverse':
                posAimUp.y *= -1
            elif mode == 'reset':
                posAimUp.y *= 0
            elif mode == 'none':
                posAimUp.y *= 1
        elif axe == 'T':
            if mode == 'reverse':
                posAimUp.z *= -1
            elif mode == 'reset':
                posAimUp.z *= 0
            elif mode == 'none':
                posAimUp.z *= 1
        else:
            raise ValueError('[setControlAimUpTranslation] Invalid axe {0} supplied, valid axes {1}'.format(axe, mode))

        parentAimUp = skeletonLib.readAimUpAxis(parent)
        parentAim = parentAimUp[0]
        parentUp = parentAimUp[1]
        parentAim = smks_core.src.python.maths.scalars.utils.normalize()
        parentT = smks_core.src.python.maths.scalars.utils.normalize()
        parentUp = smks_core.src.python.maths.scalars.utils.normalize()
        orig = om.MVector.kZeroVector
        basisMatrix = matrixLib.changeBasisMatrix44(orig, parentAim, parentUp, parentT)
        if verbose:
            print 'basis Matrix:', basisMatrix

        worldMatrix = om.MMatrix(cmds.getAttr(parent + '.worldMatrix'))
        parentInverseMatrix = om.MMatrix(cmds.getAttr(sk + '.parentInverseMatrix'))
        localPos = posAimUp * basisMatrix
        if verbose:
            print 'local translation:', localPos

        worldPos = om.MPoint(localPos) * worldMatrix
        if verbose:
            print 'world translation: ', worldPos

        pos = worldPos * parentInverseMatrix
        if verbose:
            print 'Final translation:', pos

        try:
            ctrl = c.getControl()
            cmds.setAttr(ctrl + '.translate', pos.x, pos.y, pos.z, type='double3')
        except:
            raise RuntimeError('[resetControlUpTranslation] Unable to set the translation values to node {0}'.format(ctrl))


def setControlAimUpRotation(c=None, axe='up', mode='reverse', verbose=False):
    """
    """
    validAxes = ['aim', 'up', 'T']
    validModes = ['none', 'reverse', 'reset']

    if axe not in validAxes:
        raise ValueError('[setControlAimUpRotation] Invalid axe {0} supplied, valid axes {1}'.format(axe, mode))

    if mode not in validModes:
        raise ValueError('[setControlAimUpRotation] Invalid mode {0} supplied, valid validModes {1}'.format(mode, validModes))

    if isinstance(c, Control):
        ctrl = c.getControl()
        sk = c.getNode('sk')
        root = c.getNode('root')
        parent = ''
        cParents = c.listRelativesControl(p=True)
        if cParents:
            cParent = cParents[0]
            parent = cParent.getNode('sk')
        else:
            parent = c.getNode('root')

        if verbose:
            print 'Calculate', sk, 'in the aimUp space of', parent

        # get the bindPose in rotation of this control
        #
        bindPoseRotation = c.getRotationBindPose()
        eulerBindPoseRotation = om.MEulerRotation(bindPoseRotation[0], bindPoseRotation[1], bindPoseRotation[2], cmds.getAttr(ctrl + '.rotateOrder'))
        bindPoseRotationMatrix = om.MTransformationMatrix().setRotation(eulerBindPoseRotation).asRotateMatrix()
        rootRotationMatrix = om.MTransformationMatrix(om.MMatrix(cmds.getAttr(root + '.matrix'))).asRotateMatrix()
        bindPoseRotationMatrix *= rootRotationMatrix
        # read the parent aim/up matrix
        #
        parentAimUpMatrix = skeletonLib.getNodeBaseAimUpMatrix(parent)
        aimUpBindPoseRotationMatrix = bindPoseRotationMatrix * parentAimUpMatrix.inverse()

        bindPoseRotAimUp = om.MTransformationMatrix(aimUpBindPoseRotationMatrix).rotation()

        rotAimUp = skeletonLib.extractJointRotation(sk, parent)  # The rotation is extract as R = RO * JO with XYZ as rotateOrder

        if verbose:
            matrixLib.printMEulerAsDegree(bindPoseRotAimUp, message=('BindPose Rotation in parent before reorder', parent, ' aim/up:'))
            matrixLib.printMEulerAsDegree(rotAimUp, message=('Rotation in parent before reorder', parent, ' aim/up:'))

        orders = {'XYZ': 0, 'XZY': 3, 'YXZ': 4, 'YZX': 1, 'ZXY': 2, 'ZYX': 5}
        if axe == 'aim':
            bindPoseRotAimUp.reorderIt(orders['YZX'])
            rotAimUp.reorderIt(orders['YZX'])
            if verbose:
                matrixLib.printMEulerAsDegree(bindPoseRotAimUp, message=('BindPose Rotation in parent after reorder', parent, ' aim/up:'))
                matrixLib.printMEulerAsDegree(rotAimUp, message=('Rotation in parent after reorder', parent, ' aim/up:'))
            deltaAimUp = rotAimUp - bindPoseRotAimUp
            if verbose:
                matrixLib.printMEulerAsDegree(deltaAimUp, message=('delta: '))
            if mode == 'reverse':
                rotAimUp.x -= (2 * deltaAimUp.x)
            elif mode == 'reset':
                deltaAimUp.y = deltaAimUp.z = 0
                rotAimUp -= deltaAimUp
            elif mode == 'none':
                pass
        elif axe == 'up':
            bindPoseRotAimUp.reorderIt(orders['XZY'])
            rotAimUp.reorderIt(orders['XZY'])
            if verbose:
                matrixLib.printMEulerAsDegree(bindPoseRotAimUp, message=('BindPose Rotation in parent after reorder', parent, ' aim/up:'))
                matrixLib.printMEulerAsDegree(rotAimUp, message=('Rotation in parent after reorder', parent, ' aim/up:'))
            deltaAimUp = rotAimUp - bindPoseRotAimUp
            if verbose:
                matrixLib.printMEulerAsDegree(deltaAimUp, message=('delta: '))
            if mode == 'reverse':
                rotAimUp.y -= (2 * deltaAimUp.y)
            elif mode == 'reset':
                deltaAimUp.x = deltaAimUp.z = 0
                rotAimUp -= deltaAimUp
            elif mode == 'none':
                pass
        elif axe == 'T':
            bindPoseRotAimUp.reorderIt(orders['XYZ'])
            rotAimUp.reorderIt(orders['XYZ'])
            if verbose:
                matrixLib.printMEulerAsDegree(bindPoseRotAimUp, message=('BindPose Rotation in parent after reorder', parent, ' aim/up:'))
                matrixLib.printMEulerAsDegree(rotAimUp, message=('Rotation in parent after reorder', parent, ' aim/up:'))
            deltaAimUp = rotAimUp - bindPoseRotAimUp
            if verbose:
                matrixLib.printMEulerAsDegree(deltaAimUp, message=('delta: '))
            if mode == 'reverse':
                rotAimUp.z -= (2 * deltaAimUp.z)
            elif mode == 'reset':
                deltaAimUp.x = deltaAimUp.y = 0
                rotAimUp -= deltaAimUp
            elif mode == 'none':
                pass
        else:
            raise ValueError('[setControlAimUpRotation] Invalid axe {0} supplied, valid axes {1}'.format(axe, mode))

        if verbose:
            matrixLib.printMEulerAsDegree(rotAimUp, message=('Rotation in parent mode applied', parent, ' aim/up:'))

        parentWorldMatrix = om.MMatrix(cmds.getAttr(parent + '.worldMatrix'))

        rotAimUpMatrix = om.MTransformationMatrix().setRotation(rotAimUp)
        rotAimUpMatrix = rotAimUpMatrix.asRotateMatrix()
        localRotateMatrix = rotAimUpMatrix * parentAimUpMatrix
        eulerlocalRotate = om.MTransformationMatrix(localRotateMatrix).rotation()

        if verbose:
            matrixLib.printMEulerAsDegree(eulerlocalRotate, message='Euler local rotation:')

        worldRotationMatrix = localRotateMatrix * (om.MTransformationMatrix(parentWorldMatrix).asRotateMatrix())
        parentInverseMatrix = om.MMatrix(cmds.getAttr(sk + '.parentInverseMatrix'))
        if verbose:
            matrixLib.printMEulerAsDegree(om.MTransformationMatrix(worldRotationMatrix).rotation(), message='Euler world rotation:')

        rotationMatrix = worldRotationMatrix * (om.MTransformationMatrix(parentInverseMatrix).asRotateMatrix())
        if verbose:
            matrixLib.printMEulerAsDegree(om.MTransformationMatrix(rotationMatrix).rotation(), message='Euler Final rotation:')

        try:
            ctrl = c.getControl()
            rotateOrder = cmds.getAttr(ctrl + '.rotateOrder')
            rotation = om.MTransformationMatrix(rotationMatrix).rotation()
            rotation.reorderIt(rotateOrder).alternateSolution()
            if verbose:
                matrixLib.printMEulerAsDegree(rotation, message='Final local reordered rotation:')
            cmds.setAttr(ctrl + '.rotate', math.degrees(rotation.x), math.degrees(rotation.y), math.degrees(rotation.z), type='double3')
        except:
            raise
            raise RuntimeError('[setControlAimUpRotation] Unable to set the rotation values to node {0}'.format(ctrl))


def convertControlGroup(oldCgNode, deleteOldCg=False, force=False, verbose=False):
    """
    Convert an old fashion control group to the one created with the templates tool
    :param Maya network node oldCgNode: The maya node
    :return Maya network node newCg: The updated node
    """
    from pprint import pprint

    def cgGetParents(oldcgNode):
        """
        Get the parents of the old teamto control groups
        :param Maya network node oldCgNode: The maya node
        :return all the parents of the oldCgNode
        :rtype: list
        """
        parents = []
        if cmds.objExists(oldCgNode):
            nodeType = cmds.nodeType(oldCgNode)
            if 'network' == nodeType:
                if cmds.attributeQuery('parents', node=oldCgNode, exists=True):
                    parentsIndices = cmds.getAttr(oldCgNode + '.parents', multiIndices=True) or []
                    if parentsIndices:
                        for index in parentsIndices:
                            parentCgPlug = cmds.connectionInfo(oldCgNode + '.parents[{0}]'.format(index), sfd=True)
                            if cmds.objExists(parentCgPlug):
                                parentCgNode = attributeLib.nodeFromPlug(parentCgPlug)
                                parents.append(parentCgNode)

        return parents

    def cgAllParents(oldCgNode):
        """
        Get the parents of an old teamTo cg group virtual hierarchy
        :param Maya network node oldCgNode: The maya node
        :return all the parents above the cg group
        :rtype: list of Maya network node
        """
        cgParentNodes = []
        if cmds.objExists(oldCgNode):
            nodeType = cmds.nodeType(oldCgNode)
            if 'network' == nodeType:
                if cmds.attributeQuery('parents', node=oldCgNode, exists=True):
                    stop = False
                    currentCgNode = oldCgNode
                    while not stop:
                        parentsIndices = cmds.getAttr(currentCgNode + '.parents', multiIndices=True) or []
                        if parentsIndices:
                            parentCgPlug = cmds.connectionInfo(currentCgNode + '.parents[{0}]'.format(parentsIndices[0]), sfd=True)
                            if cmds.objExists(parentCgPlug):
                                parentCgNode = attributeLib.nodeFromPlug(parentCgPlug)
                                print 'go to upstream node:', parentCgNode
                                currentCgNode = parentCgNode
                                cgParentNodes.append(currentCgNode)
                            else:
                                stop = True
                        else:
                            stop = True

        return cgParentNodes

    def cgGetChildren(oldCgNode):
        """
        List the children of the old teamto control groups
        :param Maya network node oldCgNode: The maya node
        :return all the children of the oldCgNode
        :rtype: list
        """
        children = []
        if cmds.objExists(oldCgNode):
            nodeType = cmds.nodeType(oldCgNode)
            if 'network' == nodeType:
                if cmds.attributeQuery('children', node=oldCgNode, exists=True):
                    childrenIndices = cmds.getAttr(oldCgNode + '.children', multiIndices=True) or []
                    if childrenIndices:
                        for index in childrenIndices:
                            childCgPlug = cmds.connectionInfo(oldCgNode + '.children[{0}]'.format(index), sfd=True)
                            if cmds.objExists(childCgPlug):
                                childCgNode = attributeLib.nodeFromPlug(childCgPlug)
                                children.append(childCgNode)

        return children

    def cgAllDescentants(oldCgNode):
        """
        List all the descendants of the old teamto control groups
        :param Maya network node oldCgNode: The maya node
        :return all the descendants of the oldCgNode
        :rtype: list
        """
        allDescendants = []
        if cmds.objExists(oldCgNode):
            nodeType = cmds.nodeType(oldCgNode)
            if 'network' == nodeType:
                cgChildren = cgGetChildren(oldCgNode)
                for childCgNode in cgChildren:
                    allDescendants.append(childCgNode)
                    allDescendants += cgAllDescentants(childCgNode)

        return allDescendants

    def renameOldCg(oldCgNode):
        """
        Rename the old cg node bafore creating the new one
        :param Maya network node oldCgNode: The maya node
        """
        renamedCgNode = ''
        if cmds.objExists(oldCgNode) and not cmds.referenceQuery(oldCgNode, isNodeReferenced=True):
            nodeType = cmds.nodeType(oldCgNode)
            if 'network' == nodeType:
                renamedCgNode = cmds.rename(oldCgNode, ('OLD_' + oldCgNode))
                if cmds.attributeQuery('ctrlSet', node=renamedCgNode, exists=True):
                    ctrlSetPlug = cmds.connectionInfo(renamedCgNode + '.ctrlSet', sfd=True)
                    if cmds.objExists(ctrlSetPlug):
                        ctrlSet = attributeLib.nodeFromPlug(ctrlSetPlug)
                        cmds.rename(ctrlSet, ('OLD_' + ctrlSet))

                if cmds.attributeQuery('skinSet', node=renamedCgNode, exists=True):
                    skinSetPlug = cmds.connectionInfo(renamedCgNode + '.skinSet', sfd=True)
                    if cmds.objExists(skinSetPlug):
                        skinSet = attributeLib.nodeFromPlug(skinSetPlug)
                        cmds.rename(skinSet, ('OLD_' + skinSet))

        return renamedCgNode

    # Body of the main function
    #
    newCgNodes = []
    if cmds.objExists(oldCgNode):
        if typeLib.ObjectType(oldCgNode).isOfType('controlGroup'):
            om.MGlobal.displayWarning('[updateControlGroup] The control group {0} is already an updated control group'.format(oldCgNode))
            return oldCgNode
        else:
            if not cmds.referenceQuery(oldCgNode, isNodeReferenced=True):
                nodeType = cmds.nodeType(oldCgNode)
                if 'network' == nodeType:
                    print 'Search cg node root:', oldCgNode
                    allCgParents = cgAllParents(oldCgNode)
                    cgRootNode = None
                    if allCgParents:
                        cgRootNode = allCgParents[-1]
                    else:
                        cgRootNode = oldCgNode

                    print 'cgRoot:', cgRootNode
                    oldCgNodes = cgAllDescentants(cgRootNode)
                    oldCgNodes.insert(0, cgRootNode)
                    dataBase = OrderedDict()
                    if verbose:
                        debugDataBase = {}
                    print 'Searching for all descendants, and building parent -> children relationShip database as well as members and templates'
                    for oldCgNode in oldCgNodes:
                        print '.',

                        name = oldCgNode
                        if cmds.attributeQuery('name', node=oldCgNode, exists=True):
                            name = cmds.getAttr(oldCgNode + '.name')

                        print 'OLD cg :', name
                        parents = []
                        if cmds.attributeQuery('parents', node=oldCgNode, exists=True):
                            parents = cgGetParents(oldCgNode)

                        children = []
                        if cmds.attributeQuery('children', node=oldCgNode, exists=True):
                            children = cgGetChildren(oldCgNode)

                        doCtrlSet = True
                        if cmds.attributeQuery('doCtrlSet', node=oldCgNode, exists=True):
                            doCtrlSet = cmds.getAttr(oldCgNode + '.doCtrlSet')

                        doSkinSet = False
                        if cmds.attributeQuery('doSkinSet', node=oldCgNode, exists=True):
                            doSkinSet = cmds.getAttr(oldCgNode + '.doSkinSet')

                        templates = []
                        if cmds.attributeQuery('templates', node=oldCgNode, exists=True):
                            templates = cmds.listConnections(oldCgNode + '.templates', s=True, d=False, sh=True) or []

                        members = []
                        if cmds.attributeQuery('members', node=oldCgNode, exists=True):
                            members = cmds.listConnections(oldCgNode + '.members', s=True, d=False, sh=True) or []

                        camPanels = []
                        if cmds.attributeQuery('camPanel', node=oldCgNode, exists=True):
                            camPanels = cmds.listConnections(oldCgNode + '.camPanel', s=True, d=False, sh=True) or []

                        dataBase[oldCgNode] = {'name': name, 'parents': parents, 'children': children, 'doCtrlSet': doCtrlSet, 'doSkinSet': doSkinSet, 'templates': templates, 'members': members, 'camPanels': camPanels}
                        if verbose:
                            debugDataBase[oldCgNode] = dataBase[oldCgNode]
                    print ''

                    if verbose:
                        pprint(debugDataBase)

                    renamedCgNodes = []
                    for cgNode in dataBase:
                        cgNodeInfos = dataBase[cgNode]
                        name = cgNodeInfos['name']
                        doCtrlSet = cgNodeInfos['doCtrlSet']
                        doSkinSet = cgNodeInfos['doSkinSet']

                        if cmds.objExists(cgNode) and not cmds.referenceQuery(cgNode, isNodeReferenced=True):
                            renamedCgNode = renameOldCg(cgNode)
                            renamedCgNodes.append(renamedCgNode)

                            oldObjectSets = cmds.listConnections(renamedCgNode, s=True, d=False, type='objectSet') or []
                            if oldObjectSets:
                                for oldObjectSet in oldObjectSets:
                                    if not cmds.referenceQuery(oldObjectSet, isNodeReferenced=True):
                                        try:
                                            cmds.delete(oldObjectSet)
                                        except:
                                            raise RuntimeError("[updateControlGroup] The objectSet {0} is referenced and can't be deleted".format(oldObjectSet))

                            newCgObject = ControlGroup(name, doCtrlSet=doCtrlSet, doSkinSet=doSkinSet)
                            newCgNodes.append(newCgObject.getControlGroup())
                        else:
                            raise RuntimeError("[updateControlGroup] The control group {0} is referenced and can't be updated".format(cgNode))

                    for cgNode in dataBase:
                        cgNodeInfos = dataBase[cgNode]
                        parents = cgNodeInfos['parents']
                        children = cgNodeInfos['children']
                        templates = cgNodeInfos['templates']
                        members = cgNodeInfos['members']
                        camPanels = cgNodeInfos['camPanels']
                        if cmds.objExists(cgNode):
                            cgObject = ControlGroup(cgNode)
                            parentedTo = cgObject.listRelativesCg(p=True)
                            if not parentedTo:
                                if parents:
                                    if cmds.objExists(parents[0]):
                                        cgParent = ControlGroup(parents[0])
                                        cgObject.parentCgTo(cgParent)
                            else:
                                om.MGlobal.displayWarning('Node {0} is already parented to {1}'.format(cgNode, parentedTo[0].getControlGroup()))

                            if templates:
                                cgObject.addTemplates(templates)

                            if members:
                                for member in members:
                                    if cmds.objectType(member) == 'joint':
                                        parentScale = 1 - cmds.getAttr(member + '.segmentScaleCompensate')
                                    if cmds.lockNode(member, query=True)[0]:
                                        if force is True:
                                            cmds.lockNode(member, lock=False)
                                        else:
                                            raise RuntimeError("[updateControlGroup] The control {0} is locked, use force parameter to unlock it".format(member))
                                    cgObject.addControl(member)
                                    if cmds.objectType(member) == 'joint':
                                        cmds.setAttr(member + '.parentScale', parentScale)

                        else:
                            raise RuntimeError("[updateControlGroup] The control group {0} does not exist, or there is a problem to retreive the name from the built database".format(cgNode))

                    if deleteOldCg:
                        try:
                            cmds.delete(renamedCgNodes)
                        except:
                            raise RuntimeError("[updateControlGroup] Unable to delete the old control groups".format(cgNode))

                else:
                    raise RuntimeError('[updateControlGroup] The control group {0} is not of type network'.format(oldCgNode))
            else:
                raise RuntimeError("[updateControlGroup] The control group {0} is referenced and can't be updated".format(oldCgNode))
    else:
        raise RuntimeError("[updateControlGroup] The control group {0} does not exist".format(oldCgNode))

    return newCgNodes



































