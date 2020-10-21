# -*- coding: utf-8 -*-
'''
Created on 1 oct. 2014

@author: ogeorges
'''
import json
import os.path
from foundations import nameLib, curveLib, typeLib

try:
    import maya.cmds as cmds
    from core import control
    from foundations import dgLib, attributeLib, animLib, dagLib, meshLib
except:
    pass

__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2014 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


class FacialDescription(object):
    '''
    The class filled after the parsing of the json description file
    '''
    def __init__(self, sources=None, targets=None, prefix=None, channels=None, production='unknown', version='unknown'):
        if isinstance(sources, (tuple, list)):
            self.sources = sources
        else:
            self.sources = []

        if isinstance(targets, (tuple, list)):
            self.targets = targets
        else:
            self.targets = []

        if isinstance(prefix, dict):
            self.prefix = prefix
        else:
            self.prefix = {}

        if isinstance(channels, (tuple, list)):
            self.channels = [chan for chan in channels if isinstance(chan, (Pose, Separator))]
        else:
            self.channels = []

        self.version = version
        self.production = production

    def getSources(self):
        '''
        '''
        return self.sources

    def getTargets(self):
        '''
        '''
        return self.targets

    def getPrefixes(self):
        '''
        '''
        return self.prefix.keys()

    def getChannels(self):
        '''
        '''
        return self.channels

    def prefixToTarget(self, prefix):
        '''
        '''
        target = ''
        if prefix in self.prefix:
            targetId = self.prefix(prefix)
            target = self.targets[targetId]

        return target

    def targetIdToTarget(self, targetId):
        '''
        '''
        target = ''
        if targetId < len(self.targets):
            target = self.targets[targetId]

        return target

    def addPoseAttributes(self, node, pose):
        '''
        Based on the div and name of a pose add the attributes on a node
        '''
        plugs = []
        if cmds.objExists(node):
            if isinstance(pose, Pose):
                divisions = pose.getDivisions()
                poseName = pose.getPoseName()
                minValue = pose.getPoseMinValue()
                defaultValue = pose.getDefaultValue()
                maxValue = pose.getPoseMaxValue()
                for division in divisions:
                    poseAttr = '{0}{1}'.format(poseName, division)
                    try:
                        cmds.addAttr(node, keyable=True, ln=poseAttr, at='float', dv=defaultValue)
                        plug = '{0}.{1}'.format(node, poseAttr)
                        if minValue:
                            cmds.addAttr(plug, edit=True, min=minValue)
                        if maxValue:
                            cmds.addAttr(plug, edit=True, max=maxValue)
                        plugs.append(plug)
                    except:
                        raise
            else:
                raise ValueError('[addPoseAttributes] Invalid Pose supplied')
        else:
            raise ValueError('[addPoseAttributes] Supplied node {0} does not exist'.format(node))

        return plugs

    def addSeparator(self, node, separator, width=5):
        '''
        '''
        separatorPlug = ''
        if cmds.objExists(node):
            if isinstance(separator, Separator):
                sepChar = separator.getSepChar()
                separators = sepChar.ljust(width, sepChar)
                attrName = separators + separator.getSeparatorName()
                if not cmds.attributeQuery(attrName, n=node, exists=True):
                    cmds.addAttr(node, keyable=True, ln=attrName, at='enum', en='.:')
                    separatorPlug = '{0}.{1}'.format(node, attrName)
                    cmds.setAttr(separatorPlug, channelBox=True)
            else:
                raise ValueError('[addSeparator] Invalid Separator supplied')
        else:
            raise ValueError('[addSeparator] Supplied node {0} does not exist'.format(node))

        return separatorPlug

    def findDrivenPlugsOnSources(self, attribute):
        '''
        '''
        plugs = []
        sources = self.getSources()
        if sources:
            for source in sources:
                plug = '{0}.{1}'.format(source, attribute)
                if cmds.objExists(plug):
                    plugs.append(plug)

        return plugs

    def channelPose(self, pose, channelNode, uiNamespace='', verbose=True):
        '''
        '''
        createdPoses = []
        if cmds.objExists(channelNode) and isinstance(pose, Pose):
            sources = self.getSources()
            name = pose.getPoseName()
            divisions = pose.getPoseDivisions()
            if not divisions:
                divisions = [""]
            minValue = pose.getPoseMinValue()
            defaultValue = pose.getPoseDefaultValue()
            maxValue = pose.getPoseMaxValue()
            targetId = pose.getPoseTargetId()
            target = self.targetIdToTarget(targetId)
            target = nameLib.shortName(target)  # to avoid namespace recorded by error in the description file
            if nameLib.isValidObjectName(uiNamespace):
                if not uiNamespace.endswith(':'):
                    uiNamespace += ':'

                target = uiNamespace + target
            else:
                uiNamespace = ''

            if verbose:
                print('Pose: {0}'.format(name))
                print('Divisions: {0}'.format(divisions))
                print('MinValue: {0}'.format(minValue))
                print('DefaultValue: {0}'.format(defaultValue))
                print('MaxValue: {0}'.format(maxValue))
            for division in divisions:
                driverAttr = '{0}{1}'.format(name, division)
                driverPlug = '{0}.{1}'.format(channelNode, driverAttr)
                if verbose:
                    print('\tdriverAttr: {0}'.format(driverAttr))
                drivens = pose.getPoseDrivens()
                for driven in drivens:
                    drivenAttr = '{0}{1}'.format(driven.getDrivenAttribute(), division)
                    for source in sources:
                        drivenPlug = '{0}.{1}'.format(source, drivenAttr)
                        if cmds.objExists(drivenPlug):
                            if not cmds.objExists(driverPlug):
                                if verbose:
                                    print('\t\tCreate attribute {0}'.format(driverAttr))
                                cmds.addAttr(channelNode, keyable=True, ln=driverAttr, at='float', dv=defaultValue)
                                driverPlug = '{0}.{1}'.format(channelNode, driverAttr)
                                if verbose:
                                    print('\t\t\tdriverPlug: {0}'.format(driverPlug))
                                if minValue is not None:
                                    if verbose:
                                        print('\t\t\t\tSet the min value to {0}'.format(minValue))
                                    cmds.addAttr(driverPlug, edit=True, min=minValue)
                                if maxValue is not None:
                                    if verbose:
                                        print('\t\t\t\tSet the max value to {0}'.format(maxValue))
                                    cmds.addAttr(driverPlug, edit=True, max=maxValue)
                            if verbose:
                                print('\tdrivenPlug: {0}'.format(drivenPlug))
                            keysCount = driven.getDrivenKeysCount()
                            for index in range(keysCount):
                                driverValue = driven.getKeyTimeValue(index)
                                drivenValue = driven.getKeyFloatValue(index)
                                inTanType = driven.getKeyInTanType(index)
                                outTanType = driven.getKeyOutTanType(index)
                                if verbose:
                                    print('\t\tkey {0}: driver {1} driven {2} intan {3} outTan {4}'.format(index, driverValue, drivenValue, inTanType, outTanType))
                                cmds.setDrivenKeyframe(drivenPlug, cd=driverPlug, driverValue=driverValue, value=drivenValue, inTangentType=inTanType, outTangentType=outTanType)
                            inCx = cmds.connectionInfo(drivenPlug, sfd=True)
                            if cmds.objExists(inCx) and cmds.objectType(inCx, isAType='animCurve'):
                                preInfinity = driven.getPreInfinity()
                                postInfinity = driven.getPostInfinity()
                                animCurve = inCx.split('.')[0]
                                cmds.setAttr('{0}.preInfinity'.format(animCurve), Driven.infinity[preInfinity])
                                cmds.setAttr('{0}.postInfinity'.format(animCurve), Driven.infinity[postInfinity])
                                if drivenPlug not in createdPoses:
                                    createdPoses.append(driverPlug)
                        else:
                            if verbose:
                                cmds.warning('[setDrivenPose] Plug does not exist {0}'.format(drivenPlug))
                # Connection of target to shp_chan
                #
                if cmds.objExists(driverPlug) and cmds.objExists(target):
                    if not cmds.attributeQuery(driverAttr, node=target, exists=True):
                        cmds.addAttr(target, keyable=True, ln=driverAttr, at='float', dv=defaultValue)
                        targetPlug = '{0}.{1}'.format(target, driverAttr)
                        if minValue is not None:
                            cmds.addAttr(targetPlug, edit=True, min=minValue)
                        if maxValue is not None:
                            cmds.addAttr(targetPlug, edit=True, max=maxValue)
                    targetPlug = '{0}.{1}'.format(target, driverAttr)
                    cmds.setDrivenKeyframe(driverPlug, cd=targetPlug, driverValue=-10, value=-10, inTangentType='spline', outTangentType='spline')
                    cmds.setDrivenKeyframe(driverPlug, cd=targetPlug, driverValue=0, value=0, inTangentType='auto', outTangentType='auto')
                    cmds.setDrivenKeyframe(driverPlug, cd=targetPlug, driverValue=10, value=10, inTangentType='spline', outTangentType='spline')
                    inCx = cmds.connectionInfo(driverPlug, sfd=True)
                    if cmds.objExists(inCx) and cmds.objectType(inCx, isAType='animCurve'):
                        animCurve = inCx.split('.')[0]
                        cmds.setAttr('{0}.preInfinity'.format(animCurve), Driven.infinity['Linear'])
                        cmds.setAttr('{0}.postInfinity'.format(animCurve), Driven.infinity['Linear'])
        else:
            cmds.warning('[setDrivenPose] Node does not exist {0} or an invalide pose has been supplied'.format(channelNode))

        return createdPoses

    def channelFace(self, channelNode, namespace, verbose=False):
        '''
        '''
        channels = self.getChannels()
        if channels:
            lastCreatedSeparator = ''
            lastCreatedPoses = []
            for channel in channels:
                if isinstance(channel, Separator):
                    if lastCreatedSeparator and not lastCreatedPoses:  # remove separators when no poses are created for this category
                        cmds.deleteAttr(lastCreatedSeparator)

                    separator = channel
                    targetId = separator.getSeparatorTargetId()
                    target = self.targetIdToTarget(targetId)
                    if nameLib.isValidObjectName(namespace):
                        if not namespace.endswith(':'):
                            target = namespace + ':' + target
                        else:
                            target = namespace + target
                    else:
                        namespace = ''

                    if cmds.objExists(target):
                        lastCreatedSeparator = self.addSeparator(target, separator, width=5)
                elif isinstance(channel, Pose):
                    pose = channel
                    lastCreatedPoses = self.channelPose(pose, channelNode, namespace, verbose)


class Separator(object):
    '''
    '''
    sepChar = '_'

    def __init__(self, name='.', targetId=0):
        self.name = name
        self.targetId = targetId

    def getSepChar(self):
        return Separator.sepChar

    def getSeparatorName(self):
        return self.name

    def getSeparatorTargetId(self):
        return self.targetId


class Pose(object):
    '''
    The class that describe how a channel drive some pose
    '''
    initName = ''
    initDiv = ()
    initDefaultValue = 0.0
    initMaxValue = None
    initMinValue = None
    initDrivens = ()
    initTargetId = 0

    def __init__(self, name=initName, div=initDiv, minValue=initMinValue, defaultValue=initDefaultValue, maxValue=initMaxValue, drivens=initDrivens, targetId=initTargetId):
        if isinstance(name, (str, unicode)):
            self.name = name
        else:
            self.name = Pose.initName

        if isinstance(div, (tuple, list)):
            self.div = list(div)
        else:
            self.div = Pose.initDiv

        if isinstance(minValue, (int, float)):
            self.minValue = minValue
        else:
            self.minValue = Pose.initMinValue

        if isinstance(defaultValue, (int, float)):
            self.defaultValue = defaultValue
        else:
            self.defaultValue = Pose.defaultValue

        if isinstance(maxValue, (int, float)):
            self.maxValue = maxValue
        else:
            self.maxValue = Pose.initMaxValue

        if isinstance(drivens, (tuple, list)):
            self.drivens = list(drivens)
        else:
            self.drivens = Pose.initDrivens

        if isinstance(targetId, int):
            self.targetId = targetId
        else:
            self.targetId = Pose.initTargetId

    def getPoseName(self):
        '''
        Retreive the divisions for this pose
        '''
        return self.name

    def getPoseDivisions(self):
        '''
        Retreive the divisions for this pose
        '''
        return self.div

    def getPoseMinValue(self):
        '''
        Retreive the minValue for this pose
        '''
        return self.minValue

    def getPoseDefaultValue(self):
        '''
        Retreive the defaultValue for this pose
        '''
        return self.defaultValue

    def getPoseMaxValue(self):
        '''
        Retreive the maxValue for this pose
        '''
        return self.maxValue

    def getPoseDrivens(self):
        '''
        '''
        return self.drivens

    def getPoseTargetId(self):
        '''
        Retreive the targetId for this pose
        '''
        return self.targetId


class Driven(object):
    '''
    class to represent a driven channel
    '''
    initMinTimeValue = .0
    initMinFloatValue = .0
    initMaxTimeValue = 10.0
    initMaxFloatValue = 10.0
    initInTanType = "Spline"
    initOutTanType = "Spline"
    initPreInfinity = "Linear"
    initPostInfinity = "Linear"

    tangentType = {'Fixed': 1, 'Linear': 2, 'Flat': 3, 'Step': 5, 'Slow': 6, 'Fast': 7, 'Spline': 9, 'Clamped': 10, 'Plateau': 16, 'StepNext': 17, 'Auto': 18}
    infinity = {'Constant': 0, 'Linear': 1, 'Cycle': 3, 'Cycle with offset': 4, 'Oscillate': 5}

    def __init__(self, attribute='', keys=(), infinity=(initPreInfinity, initPostInfinity)):
        if isinstance(attribute, (str, unicode)):
            self.attribute = attribute
        else:
            self.attribute = ''

        if isinstance(keys, (tuple, list)):
            self.keys = list(keys)
        else:
            self.keys = []

        if isinstance(infinity, (tuple, list)):
            self.infinity = infinity
        else:
            self.infinity = []

    def getDrivenAttribute(self):
        '''
        '''
        return self.attribute

    def getDrivenKeysCount(self):
        '''
        Retreive the count of keys
        '''
        return len(self.keys)

    def getDrivenKeys(self):
        '''
        Retreive the lis of keys
        '''
        return self.keys

    def getKeyTimeValue(self, index):
        '''
        Retreive the ith key timeValue
        '''
        timeValue = .0
        if len(self.keys) and index < len(self.keys):
            timeValue = self.keys[index][0]

        return timeValue

    def getKeyFloatValue(self, index):
        '''
        Retreive the ith key floatValue
        '''
        floatValue = .0
        if len(self.keys) and index < len(self.keys):
            floatValue = self.keys[index][1]

        return floatValue

    def getKeyInTanType(self, index):
        '''
        Retreive the ith key in tangent type
        '''
        inTanType = 'Spline'
        if len(self.keys) and index < len(self.keys):
            inTanType = self.keys[index][2]

        return inTanType

    def getKeyOutTanType(self, index):
        '''
        Retreive the ith key out tangent type
        '''
        outTanType = 'Spline'
        if len(self.keys) and index < len(self.keys):
            outTanType = self.keys[index][3]

        return outTanType

    def getPreInfinity(self):
        '''
        Retreive the ith key preInfinity
        '''
        preInfinity = self.infinity[0]
        return preInfinity

    def getPostInfinity(self):
        '''
        Retreive the ith key postInfinity
        '''
        postInfinity = self.infinity[1]

        return postInfinity


def parseFacialDescription(obj_dict, verbose=True):
    '''
    Parse the json facial description file and fill the corresponding objects
    TODO: If no min nor no max the attribute created during the channel face should respect that DONE!
    '''
    # Create empty shapes description object
    #
    facialDescription = FacialDescription()
    if '__class__' in obj_dict:
        if obj_dict['__class__'] == 'FacialDescription':
            print('Parse facial description file.')
            print('Version: "{0}"'.format(obj_dict.get('__version__', 'unknown')))
            print('Production: "{0}"'.format(obj_dict.get('__production__', 'unknown')))
            facialDescription.version = obj_dict.get('__version__', 'unknown')
            facialDescription.production = obj_dict.get('', 'unknown')
            if 'sources' in obj_dict and isinstance(obj_dict['sources'], (list, tuple)) and all(isinstance(source, (str, unicode)) for source in obj_dict['sources']):
                facialDescription.sources = obj_dict['sources']
            if 'targets' in obj_dict and isinstance(obj_dict['targets'], (list, tuple)) and all(isinstance(target, (str, unicode)) for target in obj_dict['targets']):
                facialDescription.targets = obj_dict['targets']
            if 'prefix' in obj_dict and isinstance(obj_dict['prefix'], dict):
                facialDescription.prefix = obj_dict['prefix']
            if 'channels' in obj_dict:
                channels = obj_dict['channels']
                if isinstance(channels, (list, tuple)):
                    for channel in channels:
                        if isinstance(channel, dict):
                            if 'type' not in channel or not isinstance(channel['type'], (str, unicode)):
                                continue

                            channelType = channel['type']
                            if channelType == 'separator':
                                separator = Separator()
                                if 'name' in channel and isinstance(channel['name'], (str, unicode)):
                                    separator.name = str(channel['name'])
                                if 'targetId' in channel and isinstance(channel['targetId'], int):
                                    separator.targetId = channel['targetId']

                                facialDescription.channels.append(separator)
                            if channelType == 'pose':
                                pose = Pose()
                                if 'name' in channel and isinstance(channel['name'], (str, unicode)):
                                    pose.name = str(channel['name'])
                                else:
                                    continue

                                if verbose:
                                    print('Pose: {0}'.format(pose.name))

                                if 'targetId' in channel and isinstance(channel['targetId'], int):
                                    pose.targetId = channel['targetId']
                                if verbose:
                                    print('\tTarget id: {0}'.format(pose.targetId))

                                if 'div' in channel and isinstance(channel['div'], (tuple, list)) and all(isinstance(d, (str, unicode)) for d in channel['div']):
                                    pose.div = channel['div']
                                if verbose:
                                    print('\tDiv: {0}'.format(pose.div))

                                if 'min' in channel and isinstance(channel['min'], (int, float)):
                                    pose.minValue = channel['min']
                                if verbose:
                                    print('\tMin Value: {0}'.format(pose.minValue))

                                if 'default' in channel and isinstance(channel['default'], (int, float)):
                                    pose.defaultValue = channel['default']
                                if verbose:
                                    print('\tDefault Value: {0}'.format(pose.defaultValue))

                                if 'max' in channel and isinstance(channel['max'], (int, float)):
                                    pose.maxValue = channel['max']
                                if verbose:
                                    print('\tMax Value: {0}'.format(pose.maxValue))

                                if 'drivens' in channel and isinstance(channel['drivens'], (tuple, list)) and all(isinstance(dr, (list, tuple)) for dr in channel['drivens']):
                                    drivens = channel['drivens']  # Retreive the different pose
                                    # Process the current keys in the file
                                    # Classic key format:
                                    # [ name, [[timeValue_0, floatValue_0, inTanType_0, outtanType_0], [timeValue_n, floatValue_n, inTanType_n, outtanType_n]], [preInfinity, postInfinity]] or
                                    # [ name, [[timeValue_last, floatValue_last, inTanType_last, outtanType_last]], [preInfinity, postInfinity]] or
                                    # [ name, [[timeValue_last, floatValue_last, inTanType_last, outtanType_last]] or
                                    # [ name, [[timeValue_last, floatValue_last, inTanType_last]] or
                                    # [ name, [[floatValue_last]] or
                                    # [name]
                                    # The smallest information is the name of the driven channel
                                    if not drivens:  # error empty driven list return, a default driven object will be construct with informations collected on the pose and with the default value, there will be two keys
                                        driven = Driven()  # Create an empty class
                                        driven.attribute = pose.name  # The driven channel will be the same than the driver
                                        driven.keys = [[driven.initMinTimeValue, driven.initMinFloatValue, driven.initInTanType, driven.initOutTanType], [driven.initMaxTimeValue, driven.initMaxFloatValue, driven.initInTanType, driven.initOutTanType]]
                                        driven.infinity = [driven.initPreInfinity, driven.initPostInfinity]
                                        # Add the default or read driven keys
                                        #
                                        pose.drivens.append(driven)
                                    else:
                                        for i in xrange(len(drivens)):  # i driven counter
                                            driven = Driven()  # Create an empty class
                                            if len(drivens[i]) >= 1:  # Test if we have at least the name of the driver
                                                if len(drivens[i][0]):
                                                    driven.attribute = drivens[i][0]
                                                else:
                                                    driven.attribute = pose.name  # If not, we use the name of the pose, we suppose that the driven wil have the same name but on another object
                                            if verbose:
                                                print('\tDriven: {0}'.format(driven.attribute))
                                            if len(drivens[i]) >= 2:  # If we have at least on key described
                                                if len(drivens[i][1]) == 1:  # Only the last key has been supplied
                                                    driven.keys.append([driven.initMinTimeValue, driven.initMinFloatValue, driven.initInTanType, driven.initOutTanType])  # The default first key
                                                for j in xrange(len(drivens[i][1])):  # j keys counter, process the keys, if there if more than 1 key, the test above is false and we fill the keys list, otherwise, we will loop only one time and it's the last key
                                                    key = []
                                                    if len(drivens[i][1][j]) == 1:  # Only the maxFloatValue supplied
                                                        key.append(driven.initMinTimeValue)
                                                        key.append(drivens[i][1][j][0])
                                                        key.append(driven.initInTanType)
                                                        key.append(driven.initOutTanType)
                                                    elif len(drivens[i][1][j]) == 2:  # Only the minTimeValue and maxFloatValue supplied
                                                        key.append(drivens[i][1][j][0])
                                                        key.append(drivens[i][1][j][1])
                                                        key.append(driven.initInTanType)
                                                        key.append(driven.initOutTanType)
                                                    elif len(drivens[i][1][j]) == 3:  # Only the minTimeValue maxFloatValue and inTanType supplied
                                                        key.append(drivens[i][1][j][0])
                                                        key.append(drivens[i][1][j][1])
                                                        key.append(drivens[i][1][j][2])
                                                        key.append(driven.initOutTanType)
                                                    elif len(drivens[i][1][j]) == 4:  # all the minTimeValue maxFloatValue, inTanType and outTanTypesupplied
                                                        key.append(drivens[i][1][j][0])
                                                        key.append(drivens[i][1][j][1])
                                                        key.append(drivens[i][1][j][2])
                                                        key.append(drivens[i][1][j][3])
                                                    else:
                                                        raise RuntimeError('[parceFacialDescription] Error reading the keys of the pose')
                                                    # Add the default or read key to the keys
                                                    #
                                                    if verbose:
                                                        print('\t\tAdd key: {0}'.format(key))
                                                    driven.keys.append(key)
                                                # Now test if the pre and post infinity have been supplied
                                                #
                                                infinity = []
                                                if len(drivens[i]) >= 3:
                                                    if not len(drivens[i][2]):
                                                        infinity.append(driven.initPreInfinity)
                                                        infinity.append(driven.initPostInfinity)
                                                    if len(drivens[i][2]) == 1:
                                                        infinity.append(driven.initPreInfinity)
                                                        infinity.append(drivens[i][2][0])
                                                    if len(drivens[i][2]) == 2:
                                                        infinity.append(drivens[i][2][0])
                                                        infinity.append(drivens[i][2][1])
                                                    driven.infinity = infinity
                                                else:
                                                    driven.infinity = [driven.initPreInfinity, driven.initPostInfinity]
                                            else:  # No key in the list, the default ones will be created with the initial values
                                                driven.keys = [[driven.initMinTimeValue, driven.initMinFloatValue, driven.initInTanType, driven.initOutTanType], [driven.initMaxTimeValue, driven.initMaxFloatValue, driven.initInTanType, driven.initOutTanType]]
                                                driven.infinity = [driven.initPreInfinity, driven.initPostInfinity]
                                            if verbose:
                                                print('\tInfinity: {0}'.format(driven.infinity))
                                            # Add the default or read driven keys
                                            #
                                            pose.drivens.append(driven)
                                else:  # The drivens key does not exist, we will construct it
                                    driven = Driven()  # Create an empty class and fill it with informations collected on the pose and with the default value, there will be two keys
                                    driven.attribute = pose.name
                                    driven.keys = [[driven.initMinTimeValue, driven.initMinFloatValue, driven.initInTanType, driven.initOutTanType], [driven.initMaxTimeValue, driven.initMaxFloatValue, driven.initInTanType, driven.initOutTanType]]
                                    driven.infinity = [driven.initPreInfinity, driven.initPostInfinity]
                                    # Add the default or read driven keys
                                    #
                                    pose.drivens.append(driven)

                                facialDescription.channels.append(pose)
                        else:
                            raise RuntimeError('[parseShapeDescription] Invalid type for channel value')
                else:
                    raise RuntimeError('[parceFacialDescription] Invalid type for sdks value')
            else:
                raise RuntimeError('[parceFacialDescription] Unable to retreive the sdks key')
    else:
        raise RuntimeError('[parceFacialDescription] Unable to check the file type, no __class__ description')

    print('Parsing done.')
    print('_____________')
    return facialDescription


def connectFace(chan_face, facialDescriptionFile, namespace='', verbose=False):
    '''
    '''
    if os.path.isfile(facialDescriptionFile):
        with open(facialDescriptionFile, 'r') as fichier:
            facialDescription = parseFacialDescription(json.load(fichier), verbose=verbose)
        print('Connecting Face.')
        print('________________')
        facialDescription.channelFace(chan_face, namespace, verbose=verbose)


def disconnectFace(chan_face, deleteAttrs=True, verbose=False):
    '''
    '''
    success = True
    if cmds.objExists(chan_face):
        keyable = cmds.listAttr(chan_face, ud=True, k=True) or []
        cb = cmds.listAttr(chan_face, ud=True, cb=True) or []
        attributes = keyable + cb
        upstreamTargets = []
        for at in attributes:
            plug = '{0}.{1}'.format(chan_face, at)
            # Search for an upstream target
            #
            upStreamPlug = dgLib.getFirstTypedConnected('transform', plug, True, True, False, -1, verbose)
            if cmds.objExists(upStreamPlug):
                upStreamTransform = attributeLib.nodeFromPlug(upStreamPlug)
                if upStreamTransform not in upstreamTargets:
                    upstreamTargets.append(upStreamTransform)

            inCx = cmds.connectionInfo(plug, sfd=True)
            if cmds.objExists(inCx):
                try:
                    inNode = inCx.split('.')[0]
                    cmds.delete(inNode)
                except:
                    raise
            outCx = cmds.connectionInfo(plug, dfs=True) or []
            if outCx:
                for cx in outCx:
                    outNode = cx.split('.')[0]
                    try:
                        cmds.delete(outNode)
                    except:
                        raise

            try:
                if deleteAttrs:
                    cmds.deleteAttr(plug)
            except:
                raise
        for upStreamTarget in upstreamTargets:
            keyable = cmds.listAttr(upStreamTarget, ud=True, k=True) or []
            cb = cmds.listAttr(upStreamTarget, ud=True, cb=True) or []
            attributes = keyable + cb
            for at in attributes:
                plug = '{0}.{1}'.format(upStreamTarget, at)
                try:
                    if deleteAttrs:
                        cmds.deleteAttr(plug)
                except:
                    raise

    return success


def connectEyeLookAt(lookControl, eyeControlBaseName, divisions=('_R', '_L'), cross=True, crazy=True):
    '''Description de la fonction.

    :param str lookControl: Description de l'argument
    :param str eyeControlBaseName: Description de l'argument

    :returns: bool - If function works
    '''
    success = True
    if not cmds.objExists(lookControl):
        return not success

    try:
        for div in divisions:
            eyeControlName = eyeControlBaseName + div
            eyeControl = control.Control(eyeControlName)
            eyePose = ''
            if not eyeControl.isPoseNodeExists():
                eyePose = eyeControl.addPoseNode()
            else:
                eyePose = eyeControl.getNode('pose')

            driverPlug = '{0}{1}.tx'.format(lookControl, div)
            lookRoot = dagLib.getFirstParentOfType('{0}{1}'.format(lookControl, div), 'transform', False)
            if cmds.objExists(lookRoot):
                driverPlug = '{0}.posX'.format(lookRoot)
            drivenPlug = '{0}.ry'.format(eyePose)
            if attributeLib.checkPlug(driverPlug) and attributeLib.checkPlug(drivenPlug):
                cmds.setDrivenKeyframe(drivenPlug, cd=driverPlug, driverValue=0.0, value=0.0, inTangentType='Spline', outTangentType='Spline')
                cmds.setDrivenKeyframe(drivenPlug, cd=driverPlug, driverValue=1.0, value=60.0, inTangentType='Spline', outTangentType='Spline')
                animLib.setPlugAnimCurveInfinity(drivenPlug, side=0, preInfinity='Linear', postInfinity='Linear', verbose=False)
            else:
                cmds.warning('[connectEyeLookAt] Plug(s) {0} and/or {1} do not exist'.format(driverPlug, drivenPlug))
                success *= False

            driverPlug = '{0}{1}.ty'.format(lookControl, div)
            if cmds.objExists(lookRoot):
                driverPlug = '{0}.posY'.format(lookRoot)
            drivenPlug = '{0}.rx'.format(eyePose)
            if attributeLib.checkPlug(driverPlug) and attributeLib.checkPlug(drivenPlug):
                cmds.setDrivenKeyframe(drivenPlug, cd=driverPlug, driverValue=0.0, value=0.0, inTangentType='Spline', outTangentType='Spline')
                cmds.setDrivenKeyframe(drivenPlug, cd=driverPlug, driverValue=1.0, value=-60.0, inTangentType='Spline', outTangentType='Spline')
                animLib.setPlugAnimCurveInfinity(drivenPlug, side=0, preInfinity='Linear', postInfinity='Linear', verbose=False)
            else:
                cmds.warning('[connectEyeLookAt] Plug(s) {0} and/or {1} do not exist'.format(driverPlug, drivenPlug))
                success *= False

            if cross:
                if not cmds.attributeQuery('cross', node=lookControl, exists=True):
                    cmds.addAttr(lookControl, keyable=True, ln='cross', at='float')

                driverPlug = '{0}.cross'.format(lookControl)
                drivenPlug = '{0}.ry'.format(eyePose)
                cmds.setDrivenKeyframe(drivenPlug, cd=driverPlug, driverValue=0.0, value=0.0, inTangentType='Spline', outTangentType='Spline')
                if '_R' in div:
                    cmds.setDrivenKeyframe(drivenPlug, cd=driverPlug, driverValue=1.0, value=30.0, inTangentType='Spline', outTangentType='Spline')
                elif '_L' in div:
                    # Inverse the rotation for the left eye
                    #
                    cmds.setDrivenKeyframe(drivenPlug, cd=driverPlug, driverValue=1.0, value=-30.0, inTangentType='Spline', outTangentType='Spline')
                animLib.setPlugAnimCurveInfinity(drivenPlug, side=0, preInfinity='Linear', postInfinity='Linear', verbose=False)

            if crazy:
                if not cmds.attributeQuery('crazy', node=lookControl, exists=True):
                    cmds.addAttr(lookControl, keyable=True, ln='crazy', at='float')

                crazyPlug = '{0}.crazy'.format(lookControl)

                plugX = '{0}{1}.tx'.format(lookControl, div)
                plugY = '{0}{1}.ty'.format(lookControl, div)
                if cmds.objExists(lookRoot):
                    plugX = '{0}.posX'.format(lookRoot)
                    plugY = '{0}.posY'.format(lookRoot)

                outPlugsX = cmds.connectionInfo(plugX, dfs=True)
                outPlugsY = cmds.connectionInfo(plugY, dfs=True)
                if outPlugsX and outPlugsY:
                    outPlugX = outPlugsX[0]
                    outPlugY = outPlugsY[0]

                    cmds.disconnectAttr(plugX, outPlugX)
                    cmds.disconnectAttr(plugY, outPlugY)

                    if '_L' in div:
                        expr = '<outPlugX> = <plugX> + (0.1 * (-cos(<crazyPlug>) + 1.0));\n<outPlugY> = <plugY> + ( 0.1 * sin(<crazyPlug>));'
                    elif '_R' in div:
                        expr = '<outPlugX> = <plugX> + (0.1 * (cos(<crazyPlug>) - 1.0));\n<outPlugY> = <plugY> - (0.1 * sin(<crazyPlug>));'

                    for s, r in [('<outPlugX>', outPlugX),
                                 ('<plugX>', plugX),
                                 ('<outPlugY>', outPlugY),
                                 ('<plugY>', plugY),
                                 ('<crazyPlug>', crazyPlug)
                                 ]:
                        expr = expr.replace(s, str(r))

                    cmds.expression(string=expr, object=lookControl, alwaysEvaluate=False)
    except:
        raise

    return success


def connectIrisPupille(poseNode, eyeToon, divisions=('_R', '_L')):
    '''
    '''
    success = True
    if not cmds.objExists(poseNode):
        return not success

    attributesSrc = ['pScale', 'pAperture']
    attributesdest = ['irisScale', 'aperture']
    for index, attributeSrc in enumerate(attributesSrc):
        for div in divisions:
            if not cmds.attributeQuery('{0}{1}'.format(attributeSrc, div), node=poseNode, exists=True):
                cmds.addAttr(poseNode, keyable=True, ln=attributeSrc, at='float')
            driverPlug = '{0}.{1}{2}'.format(poseNode, attributeSrc, div)
            drivenPlug = '{0}{1}.{2}'.format(eyeToon, div, attributesdest[index])
            if attributeLib.checkPlug(driverPlug) and attributeLib.checkPlug(drivenPlug):
                defaultValue = cmds.getAttr(drivenPlug)
                cmds.setDrivenKeyframe(drivenPlug, cd=driverPlug, driverValue=0.0, value=defaultValue, inTangentType='Spline', outTangentType='Spline')
                cmds.setDrivenKeyframe(drivenPlug, cd=driverPlug, driverValue=10.0, value=(10.0 + defaultValue), inTangentType='Spline', outTangentType='Spline')
                animLib.setPlugAnimCurveInfinity(drivenPlug, side=0, preInfinity='Linear', postInfinity='Linear', verbose=False)
            else:
                cmds.warning('[connectIrisPupille] Plug(s) {0} and/or {1} do not exist'.format(driverPlug, drivenPlug))
                success *= False

    return success


# locations = ('', 'Up', 'Dn', 'Ext')
def connectIrisPupille_v002(poseNode, eyeToon, locations=('',), divisions=('_R', '_L')):
    '''
    '''
    success = True
    if not cmds.objExists(poseNode):
        return not success

    attributesSrc = ['pScale', 'pAperture']
    attributesdest = ['irisScale', 'aperture']
    for index, attributeSrc in enumerate(attributesSrc):
        for location in locations:
            location = location.lstrip().rstrip()
            for div in divisions:
                attrName = '{0}{1}{2}'.format(attributeSrc, location, div)
                if not cmds.attributeQuery(attrName, node=poseNode, exists=True):
                    cmds.addAttr(poseNode, keyable=True, ln=attrName, at='float')
                driverPlug = '{0}.{1}'.format(poseNode, attrName)
                eyeToonName = '{0}{1}{2}'.format(eyeToon, location, div)
                drivenPlug = '{0}.{1}'.format(eyeToonName, attributesdest[index])
                if attributeLib.checkPlug(driverPlug) and attributeLib.checkPlug(drivenPlug):
                    defaultValue = cmds.getAttr(drivenPlug)
                    cmds.setDrivenKeyframe(drivenPlug, cd=driverPlug, driverValue=0.0, value=defaultValue, inTangentType='Spline', outTangentType='Spline')
                    cmds.setDrivenKeyframe(drivenPlug, cd=driverPlug, driverValue=10.0, value=(10.0 + defaultValue), inTangentType='Spline', outTangentType='Spline')
                    animLib.setPlugAnimCurveInfinity(drivenPlug, side=0, preInfinity='Linear', postInfinity='Linear', verbose=False)
                else:
                    cmds.warning('[connectIrisPupille] Plug(s) {0} and/or {1} do not exist'.format(driverPlug, drivenPlug))
                    success *= False

    return success


def compensateEyelidsScale(driver='eyeLid', divisions=('_R', '_L')):
    '''
    Based on the rotation of the eyelids controleurs, compensate the scale of the eyelids to avoid penetration
    '''
    locations = ('Up', 'Dn')
    for div in divisions:
        for loc in locations:
            control = 'c_{0}{1}{2}'.format(driver, loc, div)
            pose = 'pose_{0}{1}{2}'.format(driver, loc, div)
            print 'Compensate eyelids scale for: ' + control + ' with pose: ' + pose
            if not cmds.objExists(control) or not cmds.objExists(pose):
                cmds.warning('[compensateEyelidsScale] Node {0} and/or {1} not found'.format(control, pose))
                continue
            add = cmds.createNode('addDoubleLinear')
            cmds.connectAttr(('{0}.rx'.format(control)), ('{0}.input1'.format(add)))
            cmds.connectAttr(('{0}.rx'.format(pose)), ('{0}.input2'.format(add)))
            mult = cmds.createNode('multDoubleLinear')
            cmds.connectAttr(('{0}.output'.format(add)), ('{0}.input1'.format(mult)))
            cmds.setAttr('{0}.input2'.format(mult), 0.001)
            for attr in ('blinkScaleFactorY', 'blinkScaleFactorZ'):
                if not cmds.attributeQuery(attr, node=pose, exists=True):
                    cmds.addAttr(pose, keyable=True, ln=attr, at='float', dv=1.0)
                plug = '{0}.{1}'.format(pose, attr)
                cmds.setAttr(plug, cb=True)
                multFactor = cmds.createNode('multDoubleLinear')
                cmds.connectAttr(('{0}.output'.format(mult)), ('{0}.input1'.format(multFactor)))
                cmds.connectAttr(plug, ('{0}.input2'.format(multFactor)))
                blendWeighted = cmds.createNode('blendWeighted')
                cmds.setAttr('{0}.weight[0]'.format(blendWeighted), 1.0)
                cmds.setAttr('{0}.input[0]'.format(blendWeighted), 1.0)

                cmds.setAttr('{0}.weight[1]'.format(blendWeighted), 1.0)
                cmds.connectAttr(('{0}.output'.format(multFactor)), ('{0}.input[1]'.format(blendWeighted)))
                cmds.setAttr('{0}.current'.format(blendWeighted), 2)
                axe = attr[-1]
                destPlug = '{0}.scale{1}'.format(pose, axe)
                cmds.connectAttr(('{0}.output'.format(blendWeighted)), destPlug)


def connectSpecular(eyeGroup, geoEyeBall, specularControl, specularMesh, edgeBorder=292):
    """
    Create a rig to constraint the specular on the limit of the iris and constraint its size to max half the size of the iris
    :param eyeGroup: The main group of the procedural eye in the modeling
    :param geoEyeBall: The eyeBall of the procedural eye
    :param specularControl: The control of the specular in the facial rig
    :param specularMesh: The mesh of the specular
    :param edgeBorder: The index of one of the border edge on the limit between iris and eyeBall
    :return list: created nodes
    :rtyp: Python list
    """
    result = []
    if not cmds.objExists(eyeGroup):
        raise ValueError('[connectAutoSpecular] eyeGroup {0} does not exist'.format(eyeGroup))

    if not cmds.objExists(geoEyeBall):
        raise ValueError('[connectAutoSpecular] geoEyeBall {0} does not exist'.format(geoEyeBall))

    if not dagLib.isAMesh(dagLib.getFirstShape(geoEyeBall)):
        raise ValueError('[connectAutoSpecular] Node {0} supplied is not a mesh'.format(geoEyeBall))

    if not cmds.objExists(specularControl):
        raise ValueError('[connectAutoSpecular] specularControl {0} does not exist'.format(specularControl))

    if not cmds.objExists(specularMesh):
        raise ValueError('[connectAutoSpecular] specularControl {0} does not exist'.format(specularMesh))

    if not control.isControl(specularControl):
        raise ValueError('[connectAutoSpecular] specularControl {0} is not a Control'.format(specularMesh))

    cSpecular = control.Control(specularControl)
    skSpecular = cSpecular.getNode('sk')
    parentSpecular = dagLib.getFirstParentOfType(specularControl, typ='joint', traverse=False)
    if not cmds.objExists(parentSpecular):
        raise RuntimeError('[connectAutoSpecular] Unable to find a joint parent of {0}'.format(specularControl))

    # Create a locator at the baryCenter of the specular mesh in order to aim the specularRoot en retreive the aim original values
    #
    specularMeshShape = dagLib.getFirstShape(specularMesh)
    if not dagLib.isAMesh(specularMeshShape):
        raise ValueError('[connectAutoSpecular] specular object {0} is not a mesh'.format(specularMesh))

    pointList = cmds.ls('{0}.vtx[*]'.format(specularMeshShape), fl=True)
    transforms = []
    snapResult = meshLib.snapTransformToBarycenter(pointList, transforms, space='world')
    if not snapResult:
        raise RuntimeError('[connectAutoSpecular] snapTransformToBarycenter internal error, unable to create an aim object')

    aimObjectName = nameLib.buildNewName(specularControl, nameVariant='', newPrefix='loc')
    aimObject = cmds.rename(snapResult[0], aimObjectName)
    aimObject = cmds.parent(aimObject, specularControl)[0]
    result.append(aimObject)
    cmds.makeIdentity(aimObject, apply=False, t=False, r=True, s=True)  # reset all the transforms except the translate
    parentCnst = cmds.parentConstraint(specularControl, aimObject, maintainOffset=True)[0]
    result.append(parentCnst)
    cmds.hide(aimObject)
    attributeLib.lockAllAttributes(aimObject)

    edgeBorderLoop = cmds.polySelect(geoEyeBall, edgeBorder=edgeBorder) or []
    if not edgeBorderLoop:
        raise RuntimeError('[connectAutoSpecular] Unable to find an edge loop from border edge {0}'.format(edgeBorder))

    edgeLoopResult = curveLib.edgeLoopCurve(geoEyeBall, edgeBorderLoop, createCurve=True, rebuild=True, rebuildSpans=0, form=2, keepHistory=True)
    curve = edgeLoopResult[0]
    polyEdgeToCurve = edgeLoopResult[1]
    geoCnst = cmds.geometryConstraint(curve, aimObject)[0]
    result.append(polyEdgeToCurve)
    result.append(geoCnst)
    # remove the curve
    #
    cmds.connectAttr('{0}.outputcurve'.format(polyEdgeToCurve), '{0}.target[0].targetGeometry'.format(geoCnst), force=True)
    cmds.delete(curve)

    aimJoint = cmds.createNode('joint', parent=parentSpecular)
    typeLib.ObjectType(aimJoint).setRigNodeType('joint', lockIt=True)
    aimJointName = nameLib.buildNewName(specularControl, nameVariant='', newPrefix='jnt')
    aimJoint = cmds.rename(aimJoint, aimJointName)
    cmds.connectAttr('{0}.rotateOrder'.format(skSpecular), '{0}.rotateOrder'.format(aimJoint), force=True)
    jointAxis = dagLib.readNodeAxis(aimJoint)  # [upAxis, frontAxis, rightAxis]
    aimCnst = cmds.aimConstraint(aimObject, aimJoint, aimVector=[jointAxis[1].x, jointAxis[1].y, jointAxis[1].z], upVector=[jointAxis[0].x, jointAxis[0].y, jointAxis[0].z], worldUpVector=[jointAxis[0].x, jointAxis[0].y, jointAxis[0].z], worldUpType='objectrotation', worldUpObject=specularControl)[0]

    result.append(aimJoint)
    result.append(aimCnst)

    attrsList = [{'longName': 'specularOnIris', 'shortName': 'spcr', 'attributeType': 'float', 'keyable': True, 'minValue': .0, 'maxValue': 10.0, 'defaultValue': .0}]
    attributeLib.createDynAttrs(specularControl, attrsList)

    pairBlend = cmds.createNode('pairBlend')
    cmds.setAttr('{0}.rotInterpolation'.format(pairBlend), 1)  # Quaternion interpolation

    result.append(pairBlend)

    mult = dgLib.insertMultDoubleLinear(inPlugOrValue1='{0}.specularOnIris'.format(specularControl), inPlugOrValue2=0.1, outPlug='{0}.weight'.format(pairBlend))
    result.append(mult)
    cmds.connectAttr('{0}.rotate'.format(specularControl), '{0}.inRotate1'.format(pairBlend), force=True)
    cmds.connectAttr('{0}.rotate'.format(aimJoint), '{0}.inRotate2'.format(pairBlend), force=True)
    cmds.connectAttr('{0}.outRotate'.format(pairBlend), '{0}.rotate'.format(skSpecular), force=True)

    if cmds.attributeQuery('specScale', n=eyeGroup, exists=True) and cmds.attributeQuery('limitSpecuScale', n=eyeGroup, exists=True):
        attrsList = [{'longName': 'specularSize', 'shortName': 'spcrs', 'attributeType': 'float', 'keyable': True, 'minValue': .0, 'maxValue': 10.0, 'defaultValue': 1.0},
                     {'longName': 'limitSpecularSize', 'shortName': 'lmts', 'attributeType': 'float', 'keyable': True, 'minValue': .0, 'maxValue': 10.0, 'defaultValue': .0}
                     ]

        attributeLib.createDynAttrs(specularControl, attrsList)
        cmds.connectAttr('{0}.specularSize'.format(specularControl), '{0}.specScale'.format(eyeGroup), force=True)
        cmds.connectAttr('{0}.limitSpecularSize'.format(specularControl), '{0}.limitSpecuScale'.format(eyeGroup), force=True)

    return result




















