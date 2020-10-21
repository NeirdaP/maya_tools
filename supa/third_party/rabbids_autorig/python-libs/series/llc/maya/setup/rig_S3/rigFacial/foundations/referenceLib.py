# -*- coding: utf-8 -*-
'''
Created on 22 sept. 2014

@author: ogeorges
'''
import maya.cmds as cmds


__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2014 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"


def listReferenceFiles():
    '''
    list all the files referenced in the current Maya scene
    '''
    files = cmds.file(query=True, reference=True)
    return files


def removeAllReferences(cleanBefore=False):
    '''
    remove all reference from the current Maya scene
    '''
    files = listReferenceFiles()
    for f in files:
        if cleanBefore:
            referenceNode = cmds.referenceQuery(f, referenceNode=True)
            cmds.file(unloadReference=referenceNode)
            cmds.referenceEdit(referenceNode, removeEdits=True)
        cmds.file(f, force=True, removeReference=True)

    return files
