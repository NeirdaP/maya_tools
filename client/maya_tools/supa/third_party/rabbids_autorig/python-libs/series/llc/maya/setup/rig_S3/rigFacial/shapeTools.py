# -*- coding: utf-8 -*-
'''
Created on 9 sept. 2014

@author: ogeorges
'''
import json
import math
import os.path
import re

from uas.common.ui.qt_abstraction import QProgressBar

import maya.cmds as cmds
import maya.mel as mel
from foundations import dagLib, dgLib, nameLib, riggingLib, attributeLib, blendShapeLib, skinClusterLib, referenceLib
from tools import duplicateSkinningSkeleton


__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2014 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


class ShapesDescription(object):
    '''
    Class used to store the facial description of the shape, name, separation
    '''
    def __init__(self, shapes=(), separations=(), production='unknown', version='unknown'):
        self.version = version
        self.production = production
        self.shapes = []
        self.separations = []
        if isinstance(shapes, (list, tuple)):
            for shape in shapes:
                if isinstance(shape, Shape):
                    self.shapes.append(shape)
                else:
                    raise ValueError('[ShapesDescription] Invalid parameter type {0}'.format(type(shape)))
        else:
            raise ValueError('[ShapesDescription] Invalid parameter type {0}'.format(type(shapes)))

        if isinstance(separations, (list, tuple)):
            for separation in separations:
                if isinstance(separation, Separation):
                    self.separations.append(separation)
                else:
                    raise ValueError('[ShapesDescription] Invalid parameter type {0}'.format(type(separation)))
        else:
            raise ValueError('[ShapesDescription] Invalid parameter type {0}'.format(type(separations)))

    def getShapesCount(self):
        '''
        '''
        return len(self.shapes)

    def getShapes(self):
        '''
        Get all the shape object in the description
        '''
        return self.shapes

    def getShapesNames(self):
        '''
        Get all the shape names in the description
        '''
        shapeNames = []
        for sh in self.shapes:
            shapeNames.append(sh.getShape())
        return shapeNames

    def isShapeInDescription(self, shape):
        '''
        Check if a shape is described
        '''
        isShapeInDescription = False
        for sh in self.shapes:
            if shape == sh.getShape():
                isShapeInDescription = True
                break
        return isShapeInDescription

    def getShapeIndex(self, shape):
        '''
        Retreive the shape index in the list
        '''
        index = -1
        if self.isShapeInDescription(shape):
            for i, sh in enumerate(self.shapes):
                if shape == sh.getShape():
                    index = i
                    break
        return index

    def getShapePlacement(self, shape):
        '''
        Retreive the shape position
        '''
        placement = (.0, .0)
        if self.isShapeInDescription(shape):
            index = self.getShapeIndex(shape)
            placement = self.shapes[index].getPlacement()

        return placement

    def getShapeValue(self, shape):
        '''
        Retreive the shape activation value
        '''
        value = 1.0
        if self.isShapeInDescription(shape):
            index = self.getShapeIndex(shape)
            value = self.shapes[index].getValue()

        return value

    def getShapeZones(self, shape):
        '''
        Retreive the shape separation zones
        '''
        zones = []
        if self.isShapeInDescription(shape):
            index = self.getShapeIndex(shape)
            zones = self.shapes[index].getZones()

        return zones

    def getShapeSeparation(self, shape):
        '''
        Retreive the shape separation base name
        '''
        separation = ''
        if self.isShapeInDescription(shape):
            index = self.getShapeIndex(shape)
            separation = self.shapes[index].getSeparation()

        return separation

    def getSeparations(self):
        '''
        Retreive all the separations
        '''
        return self.separations

    def getAllSources(self):
        '''
        '''
        allSources = []
        for sep in self.separations:
            sources = sep.getSources()
            for s in sources:
                if s not in allSources:
                    allSources.append(s)

        return allSources


class Shape(object):
    '''
    Class used to store the shape info
    '''
    def __init__(self, shape='', placement=(.0, .0), value=1.0, zones=(), separation='', isSeparated=True):
        if isinstance(shape, str):
            self.shape = shape
        else:
            raise ValueError('[Shape] Invalid parameter type {0}'.format(type(shape)))

        if isinstance(placement, (list, tuple)) and all(isinstance(x, (float, int)) for x in placement):
            self.placement = list(placement)
        else:
            raise ValueError('[Shape] Invalid parameter type {0}'.format(type(placement)))

        if isinstance(value, (float, int)):
            self.value = value
        else:
            raise ValueError('[Shape] Invalid parameter type {0}'.format(type(value)))

        if isinstance(zones, (list, tuple)):
            self.zones = zones
        else:
            raise ValueError('[Shape] Invalid parameter type {0}'.format(type(zones)))

        if isinstance(separation, str):
            self.separation = separation
        else:
            raise ValueError('[Shape] Invalid parameter type {0}'.format(type(separation)))

        if isinstance(isSeparated, bool):
            self.isSeparated = isSeparated
        else:
            raise ValueError('[Shape] Invalid parameter type {0}'.format(type(isSeparated)))

    def setShape(self, shape):
        '''
        Set the shape name
        '''
        if isinstance(shape, str):
            self.shape = shape
        else:
            raise ValueError('[Shape] Invalid parameter type {0}'.format(type(shape)))

    def getShape(self):
        '''
        Get the shape name
        '''
        return self.shape

    def setPlacement(self, placement=(.0, .0)):
        '''
        Set the shape placement
        '''
        if isinstance(placement, (list, tuple) and all(isinstance(x, (float, int)) for x in placement)):
            self.position = list(placement)
        else:
            raise ValueError('[Shape] Invalid parameter type {0}'.format(type(placement)))

    def getPlacement(self):
        '''
        Get the placement of the shape (the placement describe where the shape is placed in the plane x, y; it's only used to constructed the targets scene for the modelers
        '''
        return self.placement

    def setValue(self, value):
        '''
        Set the shape activation value
        '''
        if isinstance(value, (float, int)):
            self.value = value
        else:
            raise ValueError('[Shape] Invalid parameter type {0}'.format(type(value)))

    def getValue(self):
        '''
        Get value of the weight used on the blendShape on the source to create the separation
        '''
        return self.value

    def setZones(self, zones=()):
        '''
        Set the differents separation zones for this shape
        '''
        if isinstance(zones, (list, tuple)) and all(isinstance(x, str) for x in zones):
            self.separationZones = zones
        else:
            raise ValueError('[Shape] Invalid parameter type {0}'.format(type(zones)))

    def getZones(self):
        '''
        Get the differents separation zones for this shape
        '''
        return self.zones

    def setSeparation(self, separation=''):
        '''
        Set the separation name for this shape
        '''
        if isinstance(separation, (str, unicode)):
            self.separation = separation
        else:
            raise ValueError('[Shape] Invalid parameter type {0}'.format(type(separation)))

    def getSeparation(self):
        '''
        Get the separation base name for this shape
        '''
        return self.separation

    def setIsSeparated(self, isSeparated):
        '''
        Set the shape separation state
        '''
        if isinstance(isSeparated, bool):
            self.isSeparated = isSeparated
        else:
            raise ValueError('[Shape] Invalid parameter type {0}'.format(type(isSeparated)))

    def getIsSeparated(self):
        '''
        Get the shape separation state
        '''
        return self.isSeparated


class Separation(object):
    '''
    Describe a separation
    '''
    def __init__(self, separation='', zones=(), placement=(), sources=()):
        if isinstance(separation, str):
            self.separation = separation
        else:
            raise ValueError('[Shape] Invalid parameter type {0}'.format(type(separation)))

        if isinstance(zones, (list, tuple)) and all(isinstance(x, (str, unicode)) for x in zones):
            self.zones = list(zones)
        else:
            raise ValueError('[Shape] Invalid parameter type {0}'.format(type(zones)))

        if isinstance(placement, (list, tuple)) and all(isinstance(x, (list, tuple)) for x in placement):
            self.placement = list(placement)
        else:
            raise ValueError('[Shape] Invalid parameter type {0}'.format(type(placement)))

        if isinstance(sources, (list, tuple)) and all(isinstance(x, (str, unicode)) for x in sources):
            self.sources = list(sources)
        else:
            raise ValueError('[Shape] Invalid parameter type {0}'.format(type(sources)))

    def setSeparation(self, separation=''):
        '''
        Set the name of the separation
        '''
        self.separation = separation

    def getSeparation(self):
        '''
        Retreive the name of the separation
        '''
        return self.separation

    def setZones(self, zones=()):
        '''
        Set the separation zones
        '''
        if isinstance(zones, (tuple, list)):
            for z in zones:
                if isinstance(z, (str, unicode)):
                    self.zones.append(z)

    def getZones(self):
        '''
        Get the separation zones
        '''
        return self.zones

    def setPlacement(self, placement=()):
        '''
        Set the separation zones placement
        '''
        if isinstance(placement, (tuple, list)):
            for p in placement:
                if isinstance(p, (tuple, list)) and all(isinstance(x, (float, int)) for x in p):
                    self.placement.append(p)

    def getPlacement(self):
        '''
        Retreive the placement for this separation
        '''
        return self.placement

    def setSources(self, sources=()):
        '''
        Set the sources for this separation
        '''
        if isinstance(sources, (tuple, list)):
            for s in sources:
                if isinstance(s, (str, unicode)):
                    self.sources.append(s)

    def getSources(self):
        '''
        Retreive all the sources for the different separations
        '''
        return self.sources

    def isZoneExists(self, zone):
        '''
        Check if zone exists
        '''
        isZoneExists = False
        zones = self.getZones()
        if zone in zones:
            isZoneExists = True

        return isZoneExists

    def getPlacementForZone(self, zone):
        '''
        Retreive the placement for the supplied zone
        '''
        placement = [.0, .0]
        if self.isZoneExists(zone):
            index = self.zones.index(zone)
            placement = self.placement[index]

        return placement

    def getSourceForZone(self, zone):
        '''
        Retreive the source
        '''
        source = ''
        if self.isZoneExists(zone):
            index = self.zones.index(zone)
            source = self.sources[index]

        return source


def parseShapeDescription(obj_dict):
    '''
    Parse the json shape description file and fill the corresponding objects
    '''
    # Create empty shapes description object
    #
    shapesDescription = ShapesDescription()
    if '__class__' in obj_dict:
        if obj_dict['__class__'] == 'ShapeDescription':
            print('Parse shape description file.')
            print('Version: "{0}"'.format(obj_dict.get('__version__', 'unknown')))
            print('Production: "{0}"'.format(obj_dict.get('__production__', 'unknown')))
            shapesDescription.version = obj_dict.get('__version__', 'unknown')
            shapesDescription.production = obj_dict.get('__production__', 'unknown')
            if 'shapes' in obj_dict:
                shapes = obj_dict['shapes']
                if isinstance(shapes, list):
                    for sh in shapes:
                        if isinstance(sh, dict):
                            # Create empty shape object
                            #
                            shape = Shape()
                            if 'shape' in sh and isinstance(sh['shape'], (str, unicode)):
                                shape.shape = str(sh['shape'])

                            if 'placement' in sh and isinstance(sh['placement'], (list, tuple)) and all(isinstance(x, (float, int)) for x in sh['placement']):
                                shape.placement = sh['placement']

                            if 'value' in sh and isinstance(sh['value'], (float, int)):
                                shape.value = sh['value']

                            if 'zones' in sh and isinstance(sh['zones'], (list, tuple)) and all(isinstance(x, (str, unicode)) for x in sh['zones']):
                                shape.zones = sh['zones']

                            if 'separation' in sh and isinstance(sh['separation'], (str, unicode)):
                                shape.separation = sh['separation']

                            if 'isSeparated' in sh and isinstance(sh['isSeparated'], bool):
                                shape.isSeparated = sh['isSeparated']

                            shapesDescription.shapes.append(shape)
                        else:
                            raise RuntimeError('[parseShapeDescription] Invalid type for shape value')
                else:
                    raise RuntimeError('[parseShapeDescription] Invalid type for shapes value')
            else:
                raise RuntimeError('[parseShapeDescription] Unable to retreive the shapes key')
            if 'separations' in obj_dict:
                separations = obj_dict['separations']
                if isinstance(separations, list):
                    for sep in separations:
                        if isinstance(sep, dict):
                            # Create empty shape object
                            #
                            separation = Separation()
                            if 'separation' in sep and isinstance(sep['separation'], (str, unicode)):
                                separation.separation = str(sep['separation'])

                            if 'zones' in sep and isinstance(sep['zones'], (list, tuple)) and all(isinstance(x, (str, unicode)) for x in sep['zones']):
                                separation.zones = sep['zones']

                            if 'placement' in sep and isinstance(sep['placement'], (list, tuple)) and all(isinstance(x, (list, tuple)) for x in sep['placement']):
                                separation.placement = sep['placement']

                            if 'sources' in sep and isinstance(sep['sources'], (list, tuple)) and all(isinstance(x, (str, unicode)) for x in sep['sources']):
                                separation.sources = sep['sources']

                            shapesDescription.separations.append(separation)
                        else:
                            raise RuntimeError('[parseShapeDescription] Invalid type for separation value')
                else:
                    raise RuntimeError('[parseShapeDescription] Invalid type for separationss value')
            else:
                raise RuntimeError('[parseShapeDescription] Unable to retreive the separations key')
    else:
        raise RuntimeError('[parseShapeDescription] Unable to check the file type, no __class__ description')

    print('Parsing done.')
    print('_____________')
    return shapesDescription


def rebuildSkinningHierarchy(sortedInfluences, skGroup, verbose):
    '''
    Based on a dictionnary of branches, a minimum skinning hierarchy is rebuilt
    '''
    recreatedInfluences = []
    tempTransforms = []
    for root in sortedInfluences:
        branch = sortedInfluences[root]
        for sk in branch:
            if verbose:
                print 'sk joint: {0}'.format(sk)
            # Duplicate the source sk joint
            #
            newSk = cmds.duplicate(sk, returnRootsOnly=True, parentOnly=True)[0]
            newSk = cmds.parent(newSk, world=True)[0]
            attributeLib.unlockAllAttributes(newSk)
            riggingLib.setDisplayOverrides(newSk, enable=False)
            riggingLib.setJointDrawStyle(newSk, drawStyle='Bone')
            # Searching for an eventual pose node above the source sk
            #
            pose = dagLib.getFirstParentOfType(sk, 'joint', traverse=False)
            if cmds.objExists(pose):  # There is a joint directly above the current sk joint
                # Duplicate the result and obtain the new root
                #
                newRoot = cmds.duplicate(newSk, name=(newSk.replace('sk', 'root', 1)), returnRootsOnly=True, parentOnly=True)[0]
                newPose = ''
                # If a pose node exists, we recreate it
                #
                if nameLib.NameParser(pose).getShortName().startswith('pose'):
                    newPose = cmds.duplicate(newSk, name=(newSk.replace('sk', 'pose', 1)), returnRootsOnly=True, parentOnly=True)[0]
                # Search above the pose node or root node in the source hierarchy
                #
                if cmds.objExists(newPose):  # A new pose node has been created, so there is a source pose node, we will find the root above it
                    root = dagLib.getFirstParentOfType(pose, 'joint', traverse=False)
                else:
                    root = dagLib.getFirstParentOfType(sk, 'joint', traverse=False)  # Else the root is directly above the sk joint
                rootParent = dagLib.getFirstParentOfType(root, 'joint', traverse=False)  # We search the parent of the root (if everything is ok, it's an sk joint)
                if cmds.objExists(rootParent):
                    rootParentShortName = nameLib.NameParser(rootParent).getShortName()
                    matchingItems = nameLib.filterByName(rootParentShortName, recreatedInfluences)  # And we search in the already created influences where is this sk joint
                    # search for a null parent above newRoot created because the joint scale or shear are not identity and maya automatically create a transform to preserve these informations
                    #
                    nullParent = dagLib.getFirstParentOfType(newRoot, 'transform', False)
                    if cmds.objExists(nullParent):
                        # print 'Null parent: {0}'.format(nullParent)
                        tempTransforms.append(nullParent)
                    if matchingItems:  # If find, we parent or connect the root joint
                        newRoot = cmds.parent(newRoot, matchingItems[0])[0]
                    else:
                        # here search if we can found a compatible parent upper in the hierarchy
                        #
                        rootParentPathNodes = nameLib.NameParser(cmds.ls(rootParent, long=True)[0]).getPath().split('|')[::-1]
                        found = False
                        for rootParentPathNode in rootParentPathNodes:
                            rootParentPathNodeShortName = nameLib.shortName(rootParentPathNode)
                            matchingItems = nameLib.filterByName(rootParentPathNodeShortName, recreatedInfluences)  # And we search in the already created influences where is this sk joint
                            if matchingItems:
                                newRoot = cmds.parent(newRoot, matchingItems[0])[0]
                                found = True
                                break

                        if not found:
                            newRoot = cmds.parent(newRoot, skGroup)[0]  # First iteration on the branch, the root is directly parented in the skGroup
                else:
                    newRoot = cmds.parent(newRoot, skGroup)[0]  # First iteration on the branch, the root is directly parented in the skGroup
                # Now that the root is parented under the right sk joint or under the skGroup, we parent the other elements, sk, and perhaps the pose node
                #
                if cmds.objExists(newPose):
                    # search for a null parent above newPose created because the joint scale or shear are not identity
                    #
                    nullParent = dagLib.getFirstParentOfType(newPose, 'transform', False)
                    if cmds.objExists(nullParent):
                        # print 'Null parent: {0}'.format(nullParent)
                        tempTransforms.append(nullParent)
                    newPose = cmds.parent(newPose, newRoot)[0]
                    # search for a null parent above newSk created because the joint scale or shear are not identity
                    #
                    nullParent = dagLib.getFirstParentOfType(newSk, 'transform', False)
                    if cmds.objExists(nullParent):
                        # print 'Null parent: {0}'.format(nullParent)
                        tempTransforms.append(nullParent)
                    newSk = cmds.parent(newSk, newPose)[0]
                else:
                    # search for a null parent above newSk created because the joint scale or shear are not identity
                    #
                    nullParent = dagLib.getFirstParentOfType(newSk, 'transform', False)
                    if cmds.objExists(nullParent):
                        # print 'Null parent: {0}'.format(nullParent)
                        tempTransforms.append(nullParent)
                    newSk = cmds.parent(newSk, newRoot)[0]
            else:
                # search for a null parent above newSk created because the joint scale or shear are not identity
                #
                nullParent = dagLib.getFirstParentOfType(newSk, 'transform', False)
                if cmds.objExists(nullParent):
                    # print 'Null parent: {0}'.format(nullParent)
                    tempTransforms.append(nullParent)
                newSk = cmds.parent(newSk, skGroup)[0]
            recreatedInfluences.append(newSk)

    if len(tempTransforms):
        try:
            cmds.delete(tempTransforms)
        except:
            raise RuntimeError('[createFacialTargetsScene] Unable to delete the empty transforms')

    return recreatedInfluences


def doCreateHeadGroup(geoHeadGroupName='geo_head', fixGeoBefore=True):
    '''
    '''
    geoHeadGroup, geoHeadObject, geoCombineBodyObject = geoHeadGroupName, '', ''
    faceSelection = cmds.filterExpand(ex=True, sm=34)
    if faceSelection:
        geoHeadGroup, geoHeadObject, geoCombineBodyObject = createHeadGroup(faceSelection, geoHeadGroup, fixGeoBefore)
    else:
        raise ValueError('[doCreateHeadGroup] Select the mesh polygons that corresponds to the head')

    return geoHeadGroup, geoHeadObject, geoCombineBodyObject


def createHeadGroup(faceSelection=(), geoHeadGroup='geo_head', fixGeoBefore=True):
    '''
    Based on a full body geometry, generate a cut head to facilitate the work of the modelers during the shape creation, the head will be add as a shape to the the body
    '''
    geoHeadObject, geoCombineBodyObject = '', ''
    headFaces = cmds.filterExpand(faceSelection, ex=True, sm=34)
    if len(headFaces):
        geoBodyObject = attributeLib.nodeFromPlug(headFaces[0])  # We considere that all the selected faces are on the same object
        geoBodyObjectShape = dagLib.getFirstShape(geoBodyObject)
        if fixGeoBefore:
            # here a fix to be sure that all the vtx have no tweaks
            #
            cmds.deformer(geoBodyObjectShape, type='tweak')
            cmds.delete(geoBodyObjectShape, constructionHistory=True)
        shadingEngines = dgLib.getShadingEngines(geoBodyObjectShape)
        geoBodyGroup = dagLib.getFirstParentOfType(geoBodyObject, typ='transform', traverse=True)
        geoGroup = dagLib.getFirstTransformMatch(geoBodyObject, 'GEO', nodeType='transform', relatives='parent')
        headIndexes, bodyIndexes = [], []
        for headFace in headFaces:
            headFaceIndex = attributeLib.attributeIndexFromPlug(headFace, 'f')
            headIndexes.append('f[{0}]'.format(headFaceIndex))

        allFaces = cmds.ls('{0}.f[*]'.format(geoBodyObject))
        cmds.select(allFaces, toggle=True)
        bodyFaces = cmds.filterExpand(ex=True, sm=34)
        for bodyFace in bodyFaces:
            bodyFaceIndex = attributeLib.attributeIndexFromPlug(bodyFace, 'f')
            bodyIndexes.append('f[{0}]'.format(bodyFaceIndex))

        # Duplicate the object base to generate the head
        #
        geoHeadObject = cmds.duplicate(geoBodyObject, returnRootsOnly=True)
        geoHeadObject = cmds.rename(geoHeadObject, 'msh_head')
        dagLib.cleanShapeOrig(geoHeadObject, fix=True)
        geoHeadObjectShape = dagLib.getFirstShape(geoHeadObject)
        headPolyDelFacet = cmds.createNode('polyDelFacet')
        cmds.connectAttr('{0}.worldMesh'.format(geoBodyObjectShape), '{0}.inputPolymesh'.format(headPolyDelFacet))
        cmds.setAttr('.inputComponents'.format(headPolyDelFacet), len(bodyIndexes), *bodyIndexes, type='componentList')
        cmds.connectAttr('{0}.output'.format(headPolyDelFacet), '{0}.inMesh'.format(geoHeadObjectShape))
        if len(shadingEngines):
            cmds.sets(geoHeadObjectShape, edit=True, forceElement=shadingEngines[0])

        # Generate the head that will be combine to the cut body in that order
        #
        geoHeadToMergeObject = cmds.duplicate(geoBodyObject, returnRootsOnly=True)
        geoHeadToMergeObject = cmds.rename(geoHeadToMergeObject, 'msh_headToMerge')
        dagLib.cleanShapeOrig(geoHeadToMergeObject, fix=True)
        geoHeadToMergeObjectShape = dagLib.getFirstShape(geoHeadToMergeObject)
        cmds.connectAttr('{0}.output'.format(headPolyDelFacet), '{0}.inMesh'.format(geoHeadToMergeObjectShape))

        # Generate the cut body
        #
        geoCutBodyObject = cmds.duplicate(geoBodyObject, returnRootsOnly=True)
        geoCutBodyObject = cmds.rename(geoCutBodyObject, 'msh_cutBody')
        dagLib.cleanShapeOrig(geoCutBodyObject, fix=True)
        geoCutBodyObjectShape = dagLib.getFirstShape(geoCutBodyObject)
        bodyPolyDelFacet = cmds.createNode('polyDelFacet')
        cmds.connectAttr('{0}.worldMesh'.format(geoBodyObjectShape), '{0}.inputPolymesh'.format(bodyPolyDelFacet))
        cmds.setAttr('.inputComponents'.format(headPolyDelFacet), len(headIndexes), *headIndexes, type='componentList')
        cmds.connectAttr('{0}.output'.format(bodyPolyDelFacet), '{0}.inMesh'.format(geoCutBodyObjectShape))
        geoCombineBodyObject = cmds.polyUnite(geoHeadToMergeObjectShape, geoCutBodyObjectShape, constructionHistory=True)[0]
        geoCombineBodyObject = cmds.parent(geoCombineBodyObject, geoBodyGroup)[0]
        geoCombineBodyObjectShape = dagLib.getFirstShape(geoCombineBodyObject)
        cmds.polyMergeVertex(geoCombineBodyObjectShape, d=0.0001, am=True, ch=True)
        if len(shadingEngines):
            cmds.sets(geoCombineBodyObjectShape, edit=True, forceElement=shadingEngines[0])

        cmds.delete(geoHeadObjectShape, geoCombineBodyObjectShape, constructionHistory=True)
        cmds.delete(geoBodyObject)
        geoCombineBodyObject = cmds.rename(geoCombineBodyObject, geoBodyObject)
        # check if there is already a head group
        #
        potentialHeadGroups = cmds.ls(geoHeadGroup, r=True)
        if not potentialHeadGroups:
            geoHeadGroup = cmds.createNode('transform', name=geoHeadGroup, parent=geoGroup)
        else:
            geoHeadGroup = potentialHeadGroups[0]
        geoHeadObject = cmds.parent(geoHeadObject, geoHeadGroup)[0]

        if not cmds.attributeQuery('showHead', node=geoHeadGroup, exists=True):
            cmds.addAttr(geoHeadGroup, at='bool', ln='showHead', k=False)

        if not cmds.isConnected('{0}.showHead'.format(geoHeadGroup), '{0}.visibility'.format(geoHeadObject)):
            cmds.connectAttr('{0}.showHead'.format(geoHeadGroup), '{0}.visibility'.format(geoHeadObject))

        cmds.hide(geoHeadObject)
    else:
        raise ValueError('[createHeadGroup] No face selected on the body')

    return geoHeadGroup, geoHeadObject, geoCombineBodyObject


def createFacialTargetsScene(geoHeadGroup, geoHead, bodyHead, shapesDescriptionFile, targetsGroupBaseName='TARGETS', items=None, combineItems=True, removeReference=True, verbose=False):
    '''
    Create the work scene for the modelers used to sculpt the targets, the build scene have to be referenced in an empty scene, so it's
    simpler to clean everything when the minimum targets scene has been created
    '''
    newTargets = []
    if not os.path.isfile(shapesDescriptionFile):
        raise ValueError('[createTargetsScene] The supplied description file {0} is invalid'.format(shapesDescriptionFile))

    if cmds.objExists(geoHeadGroup) and cmds.objExists(geoHead) and cmds.objExists(bodyHead):
        if not cmds.referenceQuery(geoHeadGroup, isNodeReferenced=True):
            raise RuntimeError('[createTargetsScene] The supplied head group {0} is not from a referenced scene, a build scene must be referenced to create the facial targets scene'.format(geoHeadGroup))

        if not nameLib.isValidObjectName(targetsGroupBaseName):
            targetsGroupBaseName = 'TARGETS'

        np = nameLib.NameParser(geoHead)
        geoHeadShortName = np.getShortName()

        np.setName(bodyHead)
        geoBodyShortName = np.getShortName()

        # Get the referenced filename
        #
        # referenceNode = cmds.referenceQuery(geoHeadGroup, referenceNode=True)
        # referencedFile = cmds.referenceQuery(referenceNode, filename=True)
        # List all the non intermediate mesh under geoHeadGroup
        #
        shapes = cmds.ls(geoHeadGroup, dag=True, type='mesh', ni=True)
        # duplicate the geoHeadGroup
        #
        newGeoHeadGroup = cmds.duplicate(geoHeadGroup, returnRootsOnly=True)
        geoGroup = cmds.createNode('transform', name='GEO')
        newGeoHeadGroup = cmds.parent(newGeoHeadGroup, geoGroup)[0]
        newGeoHeadGroup = cmds.rename(newGeoHeadGroup, nameLib.NameParser(newGeoHeadGroup).getShortName())
        # clean up the objects under this new hierarchy
        #
        newShapes = cmds.ls(newGeoHeadGroup, dag=True, type='mesh', ni=True)
        headObject = ''
        shadingGrpsDuplicated = {}
        additiveItems = []
        for i, newShape in enumerate(newShapes):
            transform = dagLib.getFirstTransform(newShape)
            dagLib.cleanShapeOrig(transform, fix=True)
            newShape = cmds.rename(newShape, newShape.replace('Deformed', ''))
            newShapes[i] = newShape
            filtered = nameLib.filterByName(geoHeadShortName, [newShape])
            if filtered and not cmds.objExists(headObject):
                headObject = transform
            attributeLib.unlockAllAttributes(transform)

            # Search the additive duplicated items to store them later in the set
            #
            if items:
                for item in items:
                    otherTransform = nameLib.nameWithoutNamespace(
                        nameLib.nameWithoutPath(item))
                    if transform == otherTransform:
                        additiveItems.append(transform)

            # Assign the initialShadingGroup
            #
            # get the shading group
            #
            shaders = []
            shadingGrps = cmds.listConnections(newShape, type='shadingEngine') or []
            shadingGrp = 'initialShadingGroup'
            if shadingGrps:
                if shadingGrps[0] in shadingGrpsDuplicated:  # No assignment on face level
                    shadingGrp = shadingGrpsDuplicated[shadingGrps[0]]
                else:
                    # get the shaders
                    #
                    cx = cmds.listConnections(shadingGrps) or []
                    if cx:
                        shaders = cmds.ls(cx, materials=True) or []
                        if shaders:
                            result = cmds.duplicate(shaders[0], upstreamNodes=True)
                            shader = result[0]
                            shadingGrp = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name=(shader + 'SG'))
                            shadingGrpsDuplicated[shadingGrps[0]] = shadingGrp
                            cmds.connectAttr('{0}.outColor'.format(shader), '{0}.surfaceShader'.format(shadingGrp), force=True)

            cmds.sets(newShape, edit=True, forceElement=shadingGrp)

        # Retreive all the influences
        #
        # skGroup = cmds.createNode('transform', name='SK')
        influences = []
        skinClusters = []
        headFound = False
        headSourceShape = ''
        for shape in shapes:
            if verbose:
                print('Searching skinCluster on {0}'.format(shape))
            skinCluster = dgLib.getPrunedFirstTypedConnected('skinCluster', shape, returnPlug=False, source=True, destination=False, pruneType='dagNode', depth=-1, verbose=False)
            if cmds.objExists(skinCluster):
                skinClusters.append(skinCluster)
            else:
                if verbose:
                    print('\tSkinCluster not found on: {0}'.format(shape))
                filtered = nameLib.filterByName(geoHeadShortName, [shape])
                if filtered and not headFound:  # We are on the source head shape, we will try if we can transfert the skinCluster from the body on this shape
                    headSourceShape = filtered[0]
                    sourceGeoGroup = cmds.listRelatives(
                        dagLib.getFirstTransform(headSourceShape), p=True, fullPath=True)[0].split('|')[1]
                    dagsUnderSourceGeo = cmds.ls(sourceGeoGroup, dag=True, type='mesh', ni=True)
                    filtered = nameLib.filterByName(geoBodyShortName, dagsUnderSourceGeo)
                    if len(filtered):
                        bodyObjectShape = dagLib.getFirstShape(filtered[0])
                        skinClusterBody = dgLib.getFirstTypedConnected('skinCluster', bodyObjectShape, False, True, False, -1, False)
                        if cmds.objExists(skinClusterBody):
                            if verbose:
                                print('\tFound skinCluster on the {0}'.format(bodyObjectShape))
                            skinCluster = skinClusterLib.fastCopySkinOneToMany(bodyObjectShape, [headSourceShape], infAssociation='label')[0]
                            if verbose:
                                print('\tSkinCluster {0} created on object {1}'.format(skinCluster, headSourceShape))
                            skinClusters.append(skinCluster)
                            headFound = True
                        else:
                            cmds.warning('[createTargetsScene] Unable to find the skinCluster on the body')
                    else:
                        cmds.warning('[createTargetsScene] Unable to find the body object')
                else:  # No possibility to find what kind of shape this object is
                    skinClusters.append(None)

            if cmds.objExists(skinCluster):
                skinClusterLib.removeUnusedForSkin(skinCluster)
                wtInfs = cmds.skinCluster(skinCluster, q=True, wi=True)
                influences.extend(wtInfs)
                influences = list(set(influences))

        # nameLib.setLabelsToJoints(influences)  # to be sure that the copySkin will be ok
        # sortedInfluences = dagLib.sortBranchesByHierarchyDepth(influences)
        # Here we rebuild the minimum skinning hierarchy
        #
        if influences:
            rigRoot = dagLib.getHierarchyRoot(influences[0], nodeType='all', traverse=True)
            recreatedInfluences = duplicateSkinningSkeleton.duplicateSkinningSkeleton(rigRoot)
            # recreatedInfluences = rebuildSkinningHierarchy(sortedInfluences, skGroup, False)
            for i, newShape in enumerate(newShapes):
                # print('Copying skin between {0} and {1}'.format(shapes[i], newShape))
                if skinClusters[i] and cmds.objExists(skinClusters[i]):
                    newSkinCluster = cmds.skinCluster(recreatedInfluences, newShape, toSelectedBones=True, bindMethod=0, removeUnusedInfluence=False, skinMethod=0)[0]
                    cmds.copySkinWeights(sourceSkin=skinClusters[i], destinationSkin=newSkinCluster, influenceAssociation='label', mirrorInverse=False, noBlendWeight=True, noMirror=True, normalize=True, sampleSpace=1, smooth=True, surfaceAssociation='closestPoint')
                    # print('\tCopying {0} ({1})to {2} ({3})'.format(skinClusters[i], shapes[i], newSkinCluster, newShape))
                    skinClusterLib.removeUnusedForSkin(newSkinCluster)
                # else:
                #    print('\tNO SKINCLUSTER!!')

        # Clean the head object from the reference file to avoid history waste in the reference file
        #
        try:
            if cmds.objExists(headSourceShape):
                cmds.delete(headSourceShape, constructionHistory=True)
                headSource = dagLib.getFirstTransform(headSourceShape)
                headShapes = cmds.listRelatives(headSource, s=True, pa=True) or []
                if headShapes:
                    for headShape in headShapes:
                        if not cmds.lockNode(headShape, query=True)[0]:
                            if not cmds.referenceQuery(headShape, isNodeReferenced=True):
                                cmds.delete(headShape)
                            else:
                                cmds.setAttr('{0}.intermediateObject'.format(headShape), False)
        except:
            cmds.warning('[createTargetsScene] Unable to clean the source head')
            pass

        # Read the supplie json file to obtain the shapes description for the project
        #
        if os.path.isfile(shapesDescriptionFile):
            with open(shapesDescriptionFile, 'r') as fichier:
                shapeDescription = parseShapeDescription(json.load(fichier))

            if cmds.objExists(headObject):
                cmds.showHidden(headObject, above=True, below=True)
                bbSize = cmds.getAttr('{0}.boundingBoxSize'.format(headObject))
                offsetX = math.ceil(bbSize[0][0])
                offsetY = math.ceil(bbSize[0][1])
                posX = cmds.getAttr('{0}.translateX'.format(headObject))
                posY = cmds.getAttr('{0}.translateY'.format(headObject))

                np = nameLib.NameParser(headObject)
                targetsGroupName = targetsGroupBaseName + '_' + np.getBaseName()
                targetsGroupName += np.getNameIndex()
                suffix = np.getNameSuffix()
                if suffix:
                    targetsGroupName += '_' + suffix

                if not cmds.objExists(targetsGroupName):
                    targetsGroup = cmds.createNode('transform', name=targetsGroupName)
                else:
                    targetsGroup = targetsGroupName

                newTargetsItems = {}
                shapes = shapeDescription.getShapes()

                progressBar = QProgressBar()
                progressBar.setWindowTitle('Creating The targets')
                progressBar.setMinimum(0)
                progressBar.setMaximum(len(shapes))
                progressBar.setVisible(True)
                count = 0
                for sh in shapes:
                    count += 1
                    if isinstance(progressBar, QProgressBar):
                        progressBar.setValue(count)
                    shPos = sh.getPlacement()
                    if not sh.getIsSeparated():
                        continue
                    newPosX = posX + (shPos[0] * offsetX)
                    newPosY = posY + (shPos[1] * offsetY)
                    if verbose:
                        print('Target: {0}'.format(sh.getShape()))
                        print('\tposX: {0}, offsetMultiplierX: {1}, offsetX: {2}, newPosX: {3}'.format(posX, shPos[0], offsetX, newPosX))
                        print('\tposY: {0}, offsetMultiplierY: {1}, offsetY: {2}, newPosY: {3}'.format(posY, shPos[1], offsetY, newPosY))

                    target = cmds.duplicate(headObject, name=sh.getShape(), returnRootsOnly=True, parentOnly=False)[0]
                    attributeLib.unlockAllAttributes(target)
                    attributeLib.deleteAllUserDefinedAttributes(target)
                    cmds.setAttr('{0}.translateX'.format(target), newPosX)
                    cmds.setAttr('{0}.translateY'.format(target), newPosY)
                    target = cmds.parent(target, targetsGroup)[0]
                    dagLib.cleanShapeOrig([target], fix=True)
                    targetShape = dagLib.getFirstShape(target)
                    targetShape = cmds.rename(targetShape, ('{0}Shape'.format(sh.getShape())))
                    newTargets.append(target)

                    if items:
                        if combineItems:
                            sourceTargetShape = cmds.createNode('mesh', name=('source_' + nameLib.shortName(targetShape)), p=target)
                            sourceTargetShape = cmds.ls(sourceTargetShape, l=True)[0]
                            cmds.connectAttr('{0}.outMesh'.format(targetShape), '{0}.inMesh'.format(sourceTargetShape), force=True)
                            cmds.getAttr('{0}.outMesh'.format(sourceTargetShape), type=True)
                            cmds.disconnectAttr('{0}.outMesh'.format(targetShape), '{0}.inMesh'.format(sourceTargetShape))
                            toCombine = []
                            toCombine.append(sourceTargetShape)
                            cmds.hide(targetsGroup)

                        for item in items:
                            np.setName(item)
                            shortName = np.getShortName()
                            if shortName == headObject:
                                cmds.warning('[createTargetsScene] The head object has been added to the items list, skipped')
                                continue

                            if not cmds.objExists(shortName):
                                continue

                            itemTargetsGroupName = targetsGroupBaseName + '_' + np.getBaseName()
                            itemTargetsGroupName += np.getNameIndex()
                            suffix = np.getNameSuffix()
                            if suffix:
                                itemTargetsGroupName += '_' + suffix

                            if not cmds.objExists(itemTargetsGroupName):
                                itemTargetsGroup = cmds.createNode('transform', name=itemTargetsGroupName)
                            else:
                                itemTargetsGroup = itemTargetsGroupName

                            if combineItems:
                                cmds.hide(itemTargetsGroup)

                            itemTarget = cmds.duplicate(item, name=sh.getShape(), returnRootsOnly=True, parentOnly=False)[0]
                            itemTarget = cmds.ls(itemTarget, l=True)[0]
                            itemTarget = cmds.rename(itemTarget, sh.getShape())
                            attributeLib.unlockAllAttributes(itemTarget)
                            attributeLib.deleteAllUserDefinedAttributes(itemTarget)
                            cmds.setAttr('{0}.translateX'.format(itemTarget), newPosX)
                            cmds.setAttr('{0}.translateY'.format(itemTarget), newPosY)
                            itemTarget = cmds.parent(itemTarget, itemTargetsGroup)[0]
                            dagLib.cleanShapeOrig([itemTarget], fix=True)
                            itemTargetShape = dagLib.getFirstShape(itemTarget)
                            itemTargetShape = cmds.rename(itemTargetShape, ('{0}Shape'.format(sh.getShape())))

                            newTargetsItems.setdefault(shortName, []).append(itemTarget)

                            if combineItems:
                                sourceItemTargetShape = cmds.createNode('mesh', name=('source_' + nameLib.shortName(itemTargetShape)), p=itemTarget)
                                sourceItemTargetShape = cmds.listRelatives(itemTarget, s=True, fullPath=True, ni=True)[-1]
                                cmds.connectAttr('{0}.outMesh'.format(itemTargetShape), '{0}.inMesh'.format(sourceItemTargetShape), force=True)
                                cmds.getAttr('{0}.outMesh'.format(sourceItemTargetShape), type=True)
                                cmds.disconnectAttr('{0}.outMesh'.format(itemTargetShape), '{0}.inMesh'.format(sourceItemTargetShape))
                                toCombine.append(sourceItemTargetShape)

                        if combineItems and toCombine:
                            polyUnite = cmds.createNode('polyUnite')
                            transforms = []
                            for shape in toCombine:
                                transform = dagLib.getFirstTransform(shape)
                                transforms.append(transform)
                                inputMatIndex = attributeLib.getMultiFirstAvailableIndex(polyUnite, 'inputMat')
                                inputPolyIndex = attributeLib.getMultiFirstAvailableIndex(polyUnite, 'inputPoly')
                                cmds.connectAttr('{0}.matrix'.format(shape), '{0}.inputMat[{1}]'.format(polyUnite, inputMatIndex), force=True)
                                cmds.connectAttr('{0}.outMesh'.format(shape), '{0}.inputPoly[{1}]'.format(polyUnite, inputPolyIndex), force=True)
                                cmds.setAttr('{0}.intermediateObject'.format(shape), True)

                            if not cmds.objExists(targetsGroupBaseName):
                                cmds.createNode('transform', name=targetsGroupBaseName)

                            mergedTarget = cmds.createNode('transform', n=target, parent=targetsGroupBaseName)
                            cmds.setAttr('{0}.translateX'.format(mergedTarget), newPosX)
                            cmds.setAttr('{0}.translateY'.format(mergedTarget), newPosY)
                            mergedTarget = cmds.ls(mergedTarget, l=True)[0]
                            mergedTarget = cmds.rename(mergedTarget, sh.getShape())
                            mergedTargetShape = cmds.createNode('mesh', n=targetShape, p=mergedTarget)
                            mergedTargetShape = cmds.ls(mergedTargetShape, l=True)[0]
                            mergedTargetShape = cmds.rename(mergedTargetShape, ('{0}Shape'.format(sh.getShape())))
                            cmds.sets(mergedTargetShape, edit=True, forceElement='initialShadingGroup')
                            cmds.setAttr('{0}.displayBorders'.format(mergedTargetShape), True)
                            cmds.setAttr('{0}.borderWidth'.format(mergedTargetShape), 5.0)
                            cmds.connectAttr('{0}.output'.format(polyUnite), '{0}.inMesh'.format(mergedTargetShape), force=True)

                            polySeparate = cmds.createNode('polySeparate')
                            cmds.setAttr('{0}.icount'.format(polySeparate), (len(items) + 1))  # The items + the head
                            cmds.connectAttr('{0}.outMesh'.format(mergedTargetShape), '{0}.inputPoly'.format(polySeparate), force=True)
                            for transform in transforms:
                                shape = dagLib.getFirstShape(transform)
                                outputIndex = attributeLib.getMultiFirstAvailableIndex(polySeparate, 'output')
                                cmds.connectAttr('{0}.output[{1}]'.format(polySeparate, outputIndex), '{0}.inMesh'.format(shape), force=True)

                if isinstance(progressBar, QProgressBar):
                    progressBar.reset()
                    progressBar.setVisible(False)

                newTargets = cmds.listRelatives(targetsGroup, c=True, pa=True) or []
                newTargetsItems[headObject] = newTargets
                headBlendShape = ''
                otherBlendShapeNodes = []

                progressBar.setWindowTitle('Creating BlendShapes')
                progressBar.setMinimum(0)
                progressBar.setMaximum(len(newTargetsItems))
                progressBar.setVisible(True)
                count = 0
                for deformedNode in newTargetsItems:
                    count += 1
                    if isinstance(progressBar, QProgressBar):
                        progressBar.setValue(count)
                    blendShapeNode = cmds.blendShape(deformedNode, frontOfChain=True)[0]
                    if deformedNode == headObject:
                        headBlendShape = blendShapeNode
                    else:
                        otherBlendShapeNodes.append(blendShapeNode)
                    nodeTargets = newTargetsItems[deformedNode]
                    i = 0
                    for target in nodeTargets:
                        if verbose:
                            print('Target: {0}'.format(target))
                        targetNameTokens = nameLib.shortName(target).split('_')
                        if len(targetNameTokens) == 1:  # not an inbetween
                            blendShapeLib.addBlendShapeTargets(blendShapeNode, 0, target, inputTargetGroupIndex=i, inbetween=False, inbetweenWeight=1.0)
                        elif len(targetNameTokens) == 2:
                            if targetNameTokens[1].startswith('ibw'):  # an inbetween
                                targetBase = targetNameTokens[0]
                                weight = float(re.findall('\d+', target.split('_')[-1])[0]) / 100.0
                                if verbose:
                                    print('\tTarget base: {0}'.format(targetBase))
                                    print('\tInbetween weight: {0}'.format(weight))
                                targetInfos = blendShapeLib.getBlendShapeTargetInfos(blendShapeNode, targetBase)
                                blendShapeLib.addBlendShapeTargets(blendShapeNode, 0, target, inputTargetGroupIndex=targetInfos[0][1], inbetween=True, inbetweenWeight=weight)
                            else:
                                blendShapeLib.addBlendShapeTargets(blendShapeNode, 0, target, inputTargetGroupIndex=i, inbetween=False, inbetweenWeight=1.0)

                        i += 1

                if isinstance(progressBar, QProgressBar):
                    progressBar.reset()
                    progressBar.setVisible(False)

                sourceAliasAttrs = blendShapeLib.getBlendShapeAliasAttrs(headBlendShape)
                for blendShapeNode in otherBlendShapeNodes:
                    destAliasAttrs = blendShapeLib.getBlendShapeAliasAttrs(blendShapeNode)
                    for sourceAliasAttr in sourceAliasAttrs:
                        if sourceAliasAttr in destAliasAttrs:
                            cmds.connectAttr('{0}.{1}'.format(headBlendShape, sourceAliasAttr), '{0}.{1}'.format(blendShapeNode, sourceAliasAttr), force=True)

        else:
            raise ValueError('[createFacialTargetsScene] The shape description file "{0}" supplied does not exist'.format(shapesDescriptionFile))

        # creation of selection sets for the objects to separate
        #
        toSeparateObjectSetName = 'toSeparateObjects'
        if not cmds.objExists(toSeparateObjectSetName):
            toSeparateObjectSetName = cmds.sets(name=toSeparateObjectSetName, empty=True)

        cmds.sets(headObject, forceElement=toSeparateObjectSetName)
        if additiveItems:
            cmds.sets(additiveItems, forceElement=toSeparateObjectSetName)

        # Remove the referenced build scene to leave a clean target scene file
        #
        if removeReference:
            referenceLib.removeAllReferences(cleanBefore=True)
            # cmds.file(referencedFile, force=True, removeReference=True)

        return newTargets


def getWrapBases(wrapNode):
    '''
    Retreive all the base shape for the wrap node
    '''
    bases = []
    if cmds.objExists(wrapNode) and 'wrap' == cmds.nodeType(wrapNode):
        bases = cmds.listConnections('{0}.basePoints'.format(wrapNode), source=True, destination=False) or []

    return bases


def doLocallyWrapItems(falloffType='Surface', onlyOneBase=False):
    '''
    '''
    validfalloffModes = {'Volume': 0, 'Surface': 1}
    falloffMode = validfalloffModes.get(falloffType, 1)
    selection = cmds.ls(sl=True)
    if len(selection) > 1:
        locallyWrapItems(selection[-1], selection[:-1], falloffMode, onlyOneBase)
    else:
        raise ValueError('[doLocallyWrapItems] Select at least two deformable objects')


def locallyWrapItems(wrapper, items, falloffMode=1, onlyOneBase=False):
    '''
    On a face, all the items that are sticked to the surface will be locally deformed with the difference between the ((skincluster+blendShape) - skinCluster)
    '''
    wrapNodes = []
    if cmds.objExists(wrapper):
        wrapperShape = dagLib.getFirstShape(wrapper)
        if dagLib.isDeformable(wrapperShape):
            wrapperShapeNodeType = cmds.nodeType(wrapperShape)
            if wrapperShapeNodeType == 'mesh' or wrapperShapeNodeType == 'nurbsCurve' or wrapperShapeNodeType == 'nurbsSurface':
                baseShape = ''
                if items:
                    # creation of selection sets for the objects to separate
                    #
                    toSeparateObjectSetName = 'toSeparateObjects'
                    if not cmds.objExists(toSeparateObjectSetName):
                        toSeparateObjectSetName = cmds.sets(name=toSeparateObjectSetName, empty=True)
                    for item in items:
                        if cmds.objExists(item):
                            cmds.sets(item, forceElement=toSeparateObjectSetName)
                            itemShape = dagLib.getFirstShape(item)
                            if dagLib.isDeformable(itemShape):
                                itemNodeType = cmds.nodeType(itemShape)
                                if itemNodeType == 'mesh' or itemNodeType == 'nurbsCurve' or itemNodeType == 'nurbsSurface':
                                    cmds.select(itemShape, wrapperShape)
                                    # Et oui, pas de commande propre pour faire ça... Du MEL degueulasse
                                    #
                                    wrapCmd = 'doWrapArgList("7", {"1", "0.0", "1.0", "2", "0", "1", "0", "%s"})' % falloffMode
                                    # print(wrapCmd)
                                    wraps = mel.eval(wrapCmd)
                                    if wraps:
                                        wrapNode = wraps[0]
                                        wrapNodes.append(wrapNode)
                                        if not onlyOneBase:
                                            baseShape = getWrapBases(wrapNode)[0]
                                            dgLib.removeFromSets(baseShape)
                                            skinClusterLib.fastCopySkinOneToMany(wrapperShape, [baseShape], srfAssociation='closestPoint', infAssociation='label')
                                        elif onlyOneBase:
                                            if not cmds.objExists(baseShape):
                                                baseShape = getWrapBases(wrapNode)[0]
                                                skinClusterLib.fastCopySkinOneToMany(wrapperShape, [baseShape], srfAssociation='closestPoint', infAssociation='label')
                                                dgLib.removeFromSets(baseShape)
                                            else:
                                                currentBaseShape = getWrapBases(wrapNode)[0]
                                                destPlug = cmds.listConnections('{0}.worldMesh'.format(currentBaseShape), source=False, destination=True, plugs=True, type='wrap')[0]
                                                cmds.disconnectAttr('{0}.worldMesh'.format(currentBaseShape), destPlug)
                                                cmds.connectAttr('{0}.worldMesh'.format(baseShape), destPlug)
                                                currentBase = dagLib.getFirstTransform(currentBaseShape)
                                                cmds.delete(currentBase)
                                    else:
                                        raise RuntimeError('[locallyWrapItems] Problem during wrap creation')
                                else:
                                    raise ValueError('[locallyWrapItems] Invalid node type {0} for object {1}'.format(itemNodeType, itemShape))
                            else:
                                raise ValueError('[locallyWrapItems] Object {0} is not deformable'.format(itemShape))
                        else:
                            raise ValueError('[locallyWrapItems] Object {0} does not exist'.format(item))
            else:
                raise ValueError('[locallyWrapItems] Invalid node type {0} for object {1}'.format(wrapperShapeNodeType, wrapperShape))
        else:
            raise ValueError('[locallyWrapItems] Object {0} is not deformable'.format(wrapperShape))
    else:
        raise ValueError('[locallyWrapItems] Object {0} does not exist'.format(wrapper))

    return wrapNodes


def createSeparationScene(headObject, objectToSeparate, targetGroup, shapesDescriptionFile, referenceGroupName, separationGroupBaseName='SEPARATION', otherObjects=None, verbose=False):
    '''
    Create the separation scene file, the target scene is referenced in this scenes so each time the targets are updated, the separation will be dynamically regenerated
    '''
    createdSeparations = []
    if not cmds.objExists(headObject) or not cmds.objExists(objectToSeparate) or not cmds.objExists(targetGroup):
        raise ValueError('[createSeparationScene] The head object "{0}", the object to separate "{1}" or the target group "{2}" does not exist in the target scene'.format(headObject, objectToSeparate, targetGroup))

    if not os.path.isfile(shapesDescriptionFile):
        raise ValueError('[createSeparationScene] The supplied shape description file does not exist')

    with open(shapesDescriptionFile, 'r') as fichier:
        shapeDescription = parseShapeDescription(json.load(fichier))

    # creation of the neutral object that will take the targets
    #
    neutralObject = cmds.duplicate(objectToSeparate, returnRootsOnly=True)
    attributeLib.unlockAllAttributes(neutralObject)
    # unparent the neutral from the geo_head to the world root
    #
    neutralObject = cmds.parent(neutralObject, world=True)[0]
    dagLib.cleanShapeOrig(neutralObject, fix=True)

    np = nameLib.NameParser(neutralObject)
    neutralObjectBaseName = np.getBaseName()
    neutralObjectBaseName += np.getNameIndex()
    suffix = np.getNameSuffix()
    if suffix:
        neutralObjectBaseName += np.getTokensSeparator() + suffix

    neutralObject = cmds.rename(neutralObject, ('neutral' + np.getTokensSeparator() + neutralObjectBaseName))
    neutralObjectShape = dagLib.getFirstShape(neutralObject)

    # Creation of the separation group
    #
    neutralSeparationGroupName = '{0}{1}{2}'.format(separationGroupBaseName, np.getTokensSeparator(), neutralObjectBaseName.upper())
    neutralSeparationGroup = cmds.createNode('transform', name=neutralSeparationGroupName)
    # Retreive the shape object list
    #
    shapes = shapeDescription.getShapes()
    if len(shapes):
        blendShapeNeutralNode = cmds.blendShape(neutralObjectShape, name=('blend' + np.getTokensSeparator() + neutralObjectBaseName), frontOfChain=True)[0]
        for i, sh in enumerate(shapes):
            shName = sh.getShape()
            children = cmds.listRelatives(targetGroup, c=True, pa=True) or []
            if not children:
                raise('[createSeparationScene] No target found under target group {0}'.format(targetGroup))
            filtered = nameLib.filterByName(shName, children)
            if filtered:
                target = filtered[0]
                blendShapeLib.addBlendShapeTargets(blendShapeNeutralNode, 0, target, inputTargetGroupIndex=i, inbetween=False, inbetweenWeight=1.0)
    else:
        raise RuntimeError('[createSeparationScene] No targets description found in the file {0}'.format(shapesDescriptionFile))

    # Now build the separations
    #
    cmds.showHidden(headObject, above=True, below=True)
    bbSize = cmds.getAttr('{0}.boundingBoxSize'.format(headObject))
    cmds.hide(headObject)
    offsetX = math.ceil(bbSize[0][0])
    offsetY = math.ceil(bbSize[0][1])
    posX = cmds.getAttr('{0}.translateX'.format(neutralObject))
    posY = cmds.getAttr('{0}.translateY'.format(neutralObject))

    cmds.hide(objectToSeparate)
    cmds.hide(neutralObject)
    # Retreive the separation object list
    #
    separations = shapeDescription.getSeparations()
    if verbose:
        print('Separation count: {0}'.format(len(separations)))
    for separation in separations:
        separationName = separation.getSeparation()
        zones = separation.getZones()
        placements = separation.getPlacement()
        sources = separation.getSources()
        if verbose:
            print('Separation: {0}'.format(separationName))
            print('Zones: {0}'.format(zones))
            print('sources: {0}'.format(sources))
        if len(zones):
            # Build the zones
            #
            for j, zone in enumerate(zones):
                zoneName = separationName + zone
                placement = placements[j]
                if verbose:
                    print('\tZone name: {0}, {1}'.format(zoneName, placement))
                newPosX = posX + (placement[0] * offsetX)
                newPosY = posY + (placement[1] * offsetY)
                sep = cmds.duplicate(neutralObject, name=zoneName, returnRootsOnly=True)[0]
                cmds.showHidden(sep, above=True, below=True)
                dagLib.cleanShapeOrig([sep], fix=True)
                attributeLib.unlockAllAttributes(sep)
                attributeLib.deleteAllUserDefinedAttributes(sep)
                cmds.setAttr('{0}.translateX'.format(sep), newPosX)
                cmds.setAttr('{0}.translateY'.format(sep), newPosY)
                sep = cmds.parent(sep, neutralSeparationGroup)[0]
                # generate a long name and rename it
                #
                sep = cmds.ls(sep, l=True)[0]
                sep = cmds.rename(sep, zoneName)
                sepShape = dagLib.getFirstShape(sep)
                sepShape = cmds.rename(sepShape, ('{0}Shape'.format(zoneName)))
                if zoneName:
                    blendShapeName = 'blend_{0}'.format(zoneName)
                else:
                    blendShapeName = 'blend' + (np.getTokensSeparator() + 'neutral' + np.getTokensSeparator() + neutralObjectBaseName)
                if len(sources) and sources[j]:  # if there is sources and a source for that separation is specified
                    source = sources[j]
                    # here add a search in the separation group with a listrelatives
                    #
                    children = cmds.listRelatives(neutralSeparationGroup, c=True, pa=True) or []
                    if children:
                        filtered = nameLib.filterByName(source, children)
                        if filtered:
                            source = filtered[0]
                            if cmds.objExists(source):
                                if verbose:
                                    print('\t\tSource name: {0}'.format(source))
                                blendShapeZoneNode = cmds.blendShape(sepShape, frontOfChain=True, name=blendShapeName)[0]
                                blendShapeLib.addBlendShapeTargets(blendShapeZoneNode, 0, source, inputTargetGroupIndex=0, inbetween=False, inbetweenWeight=1.0)
                                aliasAttr = blendShapeLib.getAliasAttrFromWeightAttr(blendShapeZoneNode, 'weight[0]')
                                plug = '{0}.{1}'.format(blendShapeZoneNode, aliasAttr)
                                cmds.setAttr(plug, 1.0, lock=True)
                            else:
                                raise RuntimeError('[createSeparationScene] The source {0} does not exist'.format(source))
                        else:
                            raise RuntimeError('[createSeparationScene] The source {0} does not exist'.format(source))
                    else:
                        raise RuntimeError('[createSeparationScene] The source {0} does not exist'.format(source))
                else:
                    blendShapeZoneNode = cmds.blendShape(sepShape, frontOfChain=True, name=blendShapeName)[0]
                    blendShapeLib.addBlendShapeTargets(blendShapeZoneNode, 0, neutralObject, inputTargetGroupIndex=0, inbetween=False, inbetweenWeight=1.0)
                    aliasAttr = blendShapeLib.getAliasAttrFromWeightAttr(blendShapeZoneNode, 'weight[0]')
                    plug = '{0}.{1}'.format(blendShapeZoneNode, aliasAttr)
                    cmds.setAttr(plug, 1.0, lock=True)
                createdSeparations.append(sep)
        else:  # No sources, we use the neutral head as input
            if cmds.objExists(neutralObject):
                zoneName = separationName
                placement = (.0, .0)
                newPosX = posX + (placement[0] * offsetX)
                newPosY = posY + (placement[1] * offsetY)
                sep = cmds.duplicate(neutralObject, name=zoneName, returnRootsOnly=True)[0]
                cmds.showHidden(sep, above=True, below=True)
                dagLib.cleanShapeOrig([sep], fix=True)
                attributeLib.unlockAllAttributes(sep)
                attributeLib.deleteAllUserDefinedAttributes(sep)
                cmds.setAttr('{0}.translateX'.format(sep), newPosX)
                cmds.setAttr('{0}.translateY'.format(sep), newPosY)
                sep = cmds.parent(sep, neutralSeparationGroup)[0]
                sepShape = dagLib.getFirstShape(sep)
                sepShape = cmds.rename(sepShape, ('{0}Shape'.format(zoneName)))
                blendShapeZoneNode = cmds.blendShape(sepShape, frontOfChain=True, name='blend_'.format(zoneName))[0]
                blendShapeLib.addBlendShapeTargets(blendShapeZoneNode, 0, neutralObject, inputTargetGroupIndex=0, inbetween=False, inbetweenWeight=1.0)
                aliasAttr = blendShapeLib.getAliasAttrFromWeightAttr(blendShapeZoneNode, 'weight[0]')
                plug = '{0}.{1}'.format(blendShapeZoneNode, aliasAttr)
                cmds.setAttr(plug, 1.0, lock=True)
                createdSeparations.append(sep)

    # Now all the other objects are process, for each separation
    # We consider that these objects are some mesh on the surface of the face that need to be deformed with the blendShapes, we will use a wrap to handle this deformation
    #
    mainSeparations = cmds.listRelatives(neutralSeparationGroup, c=True, fullPath=True, type='transform') or []
    otherSeparations = []
    if isinstance(otherObjects, (list, tuple)) and len(otherObjects):
        for obj in otherObjects:
            potentialObject = cmds.ls(obj, r=True) or []
            if potentialObject:
                obj = potentialObject[0]

            if not cmds.objExists(obj):
                continue
            # Creation of the separation group
            #
            np.setName(obj)

            objBaseName = np.getBaseName()
            objBaseName += np.getNameIndex()
            suffix = np.getNameSuffix()
            if suffix:
                objBaseName += np.getTokensSeparator() + suffix

            objSeparationGroupName = '{0}{1}{2}'.format(separationGroupBaseName, np.getTokensSeparator(), objBaseName.upper())
            objSeparationGroup = cmds.createNode('transform', name=objSeparationGroupName)
            for separation in separations:
                separationName = separation.getSeparation()
                zones = separation.getZones()
                placements = separation.getPlacement()
                sources = separation.getSources()
                if verbose:
                    print('Separation: {0}'.format(separationName))
                    print('Zones: {0}'.format(zones))
                    print('sources: {0}'.format(sources))
                if len(zones):
                    # Build the zones
                    #
                    for j, zone in enumerate(zones):
                        zoneName = separationName + zone
                        placement = placements[j]
                        if len(sources):
                            source = sources[j]
                        if verbose:
                            print('\tZone name: {0}, {1}, {2}'.format(zoneName, placement, source))
                        # We keep the boundingBox calculated for the head
                        #
                        newPosX = posX + (placement[0] * offsetX)
                        newPosY = posY + (placement[1] * offsetY)
                        sep = cmds.duplicate(obj, returnRootsOnly=True)[0]
                        sep = cmds.parent(sep, objSeparationGroup)[0]
                        sep = cmds.rename(sep, zoneName)
                        attributeLib.unlockAllAttributes(sep)
                        attributeLib.deleteAllUserDefinedAttributes(sep)
                        cmds.setAttr('{0}.translateX'.format(sep), newPosX)
                        cmds.setAttr('{0}.translateY'.format(sep), newPosY)
                        cmds.showHidden(sep, above=True, below=True)
                        dagLib.cleanShapeOrig([sep], fix=True)
                        sepShape = dagLib.getFirstShape(sep)
                        sepShape = cmds.rename(sepShape, ('{0}Shape'.format(zoneName)))

                        if mainSeparations:
                            sepShortName = nameLib.shortName(sep)
                            filtered = nameLib.filterByName(sepShortName, mainSeparations)
                            if filtered:
                                print('Creation of the wrap {0} -> {1}'.format(filtered[0], sep))
                                # Et oui, pas de commande propre pour faire ça... Du MEL degueulasse
                                #
                                cmds.select(sep, filtered[0])
                                wrapCmd = 'doWrapArgList("7", {"1", "0.0", "1.0", "2", "0", "1", "0", "1"})'
                                mel.eval(wrapCmd)
                        otherSeparations.append(sep)
                else:  # No sources, we use the neutral head as input
                    if cmds.objExists(neutralObject):
                        zoneName = separationName
                        placement = (.0, .0)
                        newPosX = posX + (placement[0] * offsetX)
                        newPosY = posY + (placement[1] * offsetY)
                        sep = cmds.duplicate(obj, returnRootsOnly=True)[0]
                        sep = cmds.parent(sep, objSeparationGroup)[0]
                        sep = cmds.rename(sep, zoneName)
                        attributeLib.unlockAllAttributes(sep)
                        attributeLib.deleteAllUserDefinedAttributes(sep)
                        cmds.setAttr('{0}.translateX'.format(sep), newPosX)
                        cmds.setAttr('{0}.translateY'.format(sep), newPosY)
                        cmds.showHidden(sep, above=True, below=True)
                        dagLib.cleanShapeOrig([sep], fix=True)
                        sepShape = dagLib.getFirstShape(sep)
                        sepShape = cmds.rename(sepShape, ('{0}Shape'.format(zoneName)))

                        if mainSeparations:
                            sepShortName = nameLib.shortName(sep)
                            filtered = nameLib.filterByName(sepShortName, mainSeparations)
                            if filtered:
                                print('Creation of the wrap {0} -> {1}'.format(filtered[0], sep))
                                # Et oui, pas de commande propre pour faire ça... Du MEL degueulasse
                                #
                                cmds.select(sep, filtered[0])
                                wrapCmd = 'doWrapArgList("7", {"1", "0.0", "1.0", "2", "0", "1", "0", "1"})'
                                mel.eval(wrapCmd)

                        otherSeparations.append(sep)

    createdSeparations = mainSeparations + otherSeparations

    # Creation of the head object that will be used to test the separations
    #
    separatedHead = cmds.duplicate(objectToSeparate, returnRootsOnly=True)
    attributeLib.unlockAllAttributes(separatedHead)
    # unparent the separated from the geo_head to the world root
    #
    separatedHead = cmds.parent(separatedHead, world=True)[0]
    dagLib.cleanShapeOrig(separatedHead, fix=True)
    separatedHead = cmds.rename(separatedHead, ('separated' + np.getTokensSeparator() + neutralObjectBaseName))
    separatedHeadShape = dagLib.getFirstShape(separatedHead)
    blendShapeSeparatedNode = cmds.blendShape(separatedHeadShape, name=('blend' + np.getTokensSeparator() + separatedHead), frontOfChain=True)[0]
    for i, separation in enumerate(mainSeparations):
        blendShapeLib.addBlendShapeTargets(blendShapeSeparatedNode, 0, separation, inputTargetGroupIndex=i, inbetween=False, inbetweenWeight=1.0)

    if nameLib.isValidObjectName(referenceGroupName) and cmds.objExists(referenceGroupName):
        try:
            cmds.hide(referenceGroupName)
        except:
            pass

    # creation of selection sets for neutral objects
    #
    neutralObjectSetName = 'neutralObjects'
    if not cmds.objExists(neutralObjectSetName):
        neutralObjectSetName = cmds.sets(name=neutralObjectSetName, empty=True)

    cmds.sets(neutralObject, forceElement=neutralObjectSetName)

    return createdSeparations


def separateScene(headObject, baseObject, separationGroup, shapesDescriptionFile, targetsBaseName='TARGETS', checkBoundingBox=False, boundingBoxTol=0.001, accurateCheck=False, forceGroup=True, verbose=False):
    '''
    Create all the separated targets
    '''
    createdTargets = []
    if cmds.objExists(headObject):
        if os.path.isfile(shapesDescriptionFile):
            with open(shapesDescriptionFile, 'r') as fichier:
                shapeDescription = parseShapeDescription(json.load(fichier))
        else:
            raise ValueError('[separateScene] The supplied shape description file does not exist')
    else:
        raise ValueError('[separateScene] The supplied head object {0} does not exist'.format(headObject))

    if not cmds.objExists(separationGroup):
        raise ValueError('[separateScene] The supplied separation group {0} does not exist'.format(separationGroup))

    separations = cmds.listRelatives(separationGroup, pa=True, c=True) or []
    if not separations:
        raise RuntimeError('[separateScene] No separation found under separation group {0}'.format(separationGroup))

    targetGroupSuffix = ''
    tokens = separationGroup.split('_')
    if len(tokens) > 1:
        targetGroupSuffix = '_' + '_'.join(tokens[1:])
    else:
        targetGroupSuffix = '#'

    targetGroupName = targetsBaseName + targetGroupSuffix
    targetGroup = ''
    if not cmds.objExists(targetGroupName):
        targetGroup = cmds.createNode('transform', name=targetGroupName)
    elif cmds.objExists(targetGroupName) and not forceGroup:
        raise RuntimeError('[separateScene] The group {0} already exists'.format(targetGroupName))
    else:
        cmds.warning('[separateScene] The group {0} already exists, it will be deleted cause flag "force" is set to True'.format(targetGroupName))
        cmds.delete(targetGroupName)
        targetGroup = cmds.createNode('transform', name=targetGroupName)

    cmds.hide(targetGroup)

    headObjectShape = dagLib.getFirstShape(headObject)
    mainBlendShape = ''
    if dagLib.isDeformable(headObjectShape):
        mainBlendShape = dgLib.getFirstTypedConnected('blendShape', headObjectShape, False, True, False, 2, False)  # Don't sear to far to avoid to find the blendShape from the referenced target scene

    if not cmds.objExists(mainBlendShape):
        raise RuntimeError('[separateScene] Unable to find the main blendShape')

    aliases = blendShapeLib.getBlendShapeAliasAttrs(mainBlendShape)
    disconnected = []
    for alias in aliases:
        aliasPlug = mainBlendShape + '.' + alias
        disconnected.extend(
            attributeLib.savePlugConnections(aliasPlug, side=2, force=True, verbose=False))

    blendShapeLib.setBlendShapeAliasAttrsWeight(mainBlendShape, .0)
    # Calculate the boundingBox, this will be used to check if a target needs to be generated
    #
    root = dagLib.getHierarchyRoot(baseObject, nodeType='dagNode', traverse=True)
    isRootVisible = cmds.getAttr('{0}.visibility'.format(root))
    cmds.showHidden(baseObject, above=True, below=True)
    originalBoundingBoxSize = cmds.getAttr('{0}.boundingBoxSize'.format(baseObject))[0]
    cmds.hide(baseObject)
    if not isRootVisible:
        cmds.setAttr('{0}.visibility'.format(root), False)

    shapes = shapeDescription.getShapes()
    for shape in shapes:
        shapeName = shape.getShape()
        if shapeName not in aliases:
            continue
        if not shape.getIsSeparated():
            continue

        shapePlug = mainBlendShape + '.' + shapeName
        activationValue = shape.getValue()
        cmds.setAttr(shapePlug, activationValue)
        zones = shape.getZones()
        separationBaseName = shape.getSeparation()
        for zone in zones:
            separationName = separationBaseName + zone
            filtered = nameLib.filterByName(separationName, separations)
            if filtered:
                separation = filtered[0]
                targetName = shapeName + zone
                target = cmds.duplicate(separation, returnRootsOnly=True)[0]
                target = cmds.rename(target, targetName)
                cmds.showHidden(target, above=True, below=True)
                targetBoundingBoxSize = cmds.getAttr('{0}.boundingBoxSize'.format(target))[0]
                if checkBoundingBox:
                    compare = dagLib.compareBoundingBox(originalBoundingBoxSize, targetBoundingBoxSize, boundingBoxTol)
                    if verbose:
                        print('Shape: {0}, tol: {1}'.format(targetName, boundingBoxTol))
                        print('\tOriginal boundingBox size: {0}'.format(originalBoundingBoxSize))
                        print('\tTarget boundingBox size  : {0}'.format(targetBoundingBoxSize))
                        print('\tSize comparaison result : {0}'.format(compare))

                    if compare:
                        if not accurateCheck:
                            cmds.delete(target)
                            continue

                if accurateCheck:
                    compare = cmds.polyCompare(baseObject, target, vertices=True)
                    if compare == 0:
                        cmds.delete(target)
                        continue

                dagLib.cleanShapeOrig([target], fix=True)
                attributeLib.unlockAllAttributes(target)
                attributeLib.deleteAllUserDefinedAttributes(target)
                cmds.setAttr('{0}.translateX'.format(target), .0)
                cmds.setAttr('{0}.translateY'.format(target), .0)
                target = cmds.parent(target, targetGroup)[0]
                targetShape = dagLib.getFirstShape(target)
                targetShape = cmds.rename(targetShape, ('{0}Shape'.format(targetName)))
                createdTargets.append(target)

        cmds.setAttr(shapePlug, .0)

    if disconnected:
        attributeLib.restoreConnections(disconnected, verbose=False)
    # check if some targets have been created
    #
    if not len(createdTargets):
        cmds.delete(targetGroup)

        cmds.setAttr(shapePlug, .0)
    return createdTargets


def createBlendShapeLinker(objectsWithBlendShape, linkerName='shp_link', multiplier=10.0, verbose=False):
    '''
    Create a unique node to drive all the blendShapes
    TODO: If linkerName exists use it
    '''
    linker = ''
    if isinstance(objectsWithBlendShape, (list, tuple)) and objectsWithBlendShape:
        if not len(linkerName) or not nameLib.isValidObjectName(linkerName):
            linkerName = 'shp_link'

        if not cmds.objExists(linkerName):
            linker = cmds.createNode('transform', name=linkerName)
        else:
            linker = linkerName
        if not cmds.referenceQuery(linker, isNodeReferenced=True):
            attributeLib.hideAttributes(linker, ['tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz'])
            attributeLib.channelBoxAttributes(linker, ['v'])
        cmds.setAttr('{0}.displayHandle'.format(linker), True)

        boundingBoxMin = [.0, .0, .0]
        boundingBoxMax = [.0, .0, .0]
        for i, obj in enumerate(objectsWithBlendShape):
            if not cmds.objectType(obj, isType='blendShape'):
                objShape = dagLib.getFirstShape(obj)
                if not dagLib.isDeformable(objShape):
                    continue

                blendShapeNode = dgLib.getPrunedFirstTypedConnected("blendShape", objShape, False, True, False, "dagNode", -1, False)
                if not cmds.objExists(blendShapeNode):
                    continue
            else:
                blendShapeNode = obj

            deformed = cmds.deformer(blendShapeNode, q=True, g=True) or []
            if not deformed:
                continue

            for deformShape in deformed:
                deformTransform = dagLib.getFirstTransform(deformShape)
                visibilityPlug = '{0}.visibility'.format(deformTransform)
                visible = cmds.getAttr(visibilityPlug)
                unhide = False

                if not visible:
                    while attributeLib.isPlugConnected(visibilityPlug, 0):
                        visibilityPlug = cmds.connectionInfo(visibilityPlug, sfd=True)

                    try:
                        cmds.setAttr(visibilityPlug, True)
                        unhide = True
                    except:
                        pass

                bbMin = cmds.getAttr('{0}.boundingBoxMin'.format(obj))[0]
                bbMax = cmds.getAttr('{0}.boundingBoxMax'.format(obj))[0]
                if i == 0:
                    boundingBoxMin = list(bbMin)
                    boundingBoxMax = list(bbMax)
                else:
                    boundingBoxMin[0] = min(bbMin[0], boundingBoxMin[0])
                    boundingBoxMin[1] = min(bbMin[1], boundingBoxMin[1])
                    boundingBoxMin[2] = min(bbMin[2], boundingBoxMin[2])

                    boundingBoxMax[0] = max(bbMax[0], boundingBoxMax[0])
                    boundingBoxMax[1] = max(bbMax[1], boundingBoxMax[1])
                    boundingBoxMax[2] = max(bbMax[2], boundingBoxMax[2])

                if unhide:
                    cmds.setAttr(visibilityPlug, False)

            aliases = blendShapeLib.getBlendShapeAliasAttrs(blendShapeNode)
            for alias in aliases:
                attributeName = alias
                destPlug = '{0}.{1}'.format(blendShapeNode, alias)
                if attributeLib.isAttributeLocked(blendShapeNode, alias):
                    continue
                if attributeLib.isPlugConnected(destPlug, 0):
                    continue

                plugName = ''
                if not cmds.attributeQuery(attributeName, node=linker, exists=True):
                    try:
                        cmds.addAttr(linker, ln=attributeName, at='double', dv=.0, min=.0, max=multiplier, keyable=True)
                        plugName = '{0}.{1}'.format(linker, attributeName)
                        if verbose:
                            print('{0} add to {1}'.format(attributeName, linker))
                    except:
                        raise
                else:
                    plugName = '{0}.{1}'.format(linker, attributeName)

                if cmds.objExists(plugName):
                    mult = cmds.createNode('multDoubleLinear')
                    cmds.connectAttr(plugName, '{0}.input1'.format(mult))
                    cmds.setAttr('{0}.input2'.format(mult), (1.0 / multiplier), lock=True)
                    cmds.connectAttr('{0}.output'.format(mult), '{0}.{1}'.format(blendShapeNode, alias))
                    if verbose:
                        print('{0} connected to {1}.{2} with multiplier {3}'.format(plugName, blendShapeNode, alias, multiplier))

        # Place linker
        #
        boundingBoxCenterX = boundingBoxMin[0] + ((boundingBoxMax[0] - boundingBoxMin[0]) / 2.0)
        boundingBoxCenterY = boundingBoxMin[1] + ((boundingBoxMax[1] - boundingBoxMin[1]) / 2.0)
        boundingBoxCenterZ = boundingBoxMin[2] + ((boundingBoxMax[2] - boundingBoxMin[2]) / 2.0)

        cmds.setAttr('{0}.translate'.format(linker), boundingBoxCenterX, (boundingBoxCenterY * 2), boundingBoxCenterZ, type='double3')

    return linker


