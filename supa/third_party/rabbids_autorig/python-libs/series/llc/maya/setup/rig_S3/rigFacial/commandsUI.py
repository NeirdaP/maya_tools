# -*- coding: utf-8 -*-
'''
Created on 8 août 2014

@author: ogeorges
'''
__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2014 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"


import maya.cmds as cmds
import os.path as path


def isFacialTemplateExists():
    '''
    Check if the facial nsTpl is present in the scene
    '''
    exists = False
    tplFacialGroup = 'tpl_facial'
    if cmds.objExists(tplFacialGroup):
        exists = True

    return exists


def isFacialTemplateVisible():
    '''
    Check if the facial nsTpl has been hidden
    '''
    visible = False
    tplFacialGroup = 'tpl_facial'
    if cmds.objExists(tplFacialGroup):
        if cmds.ls(tplFacialGroup, visible=True):
            visible = True

    return visible


def switchFacialTemplateControlDisplay():
    '''
    Toggle the display of the control to adapt them to the character's head
    '''
    inViewMessageEnableStatus = cmds.optionVar(query='inViewMessageEnable')
    inViewMessageAssistEnableStatus = cmds.optionVar(query='inViewMessageAssistEnable')
    inViewMessageStatusEnableStatus = cmds.optionVar(query='inViewMessageStatusEnable')

    tplFacialGroup = 'tpl_facial'
    if cmds.objExists(tplFacialGroup):
        attr = 'switchControlDisplay'
        if cmds.attributeQuery(attr, node=tplFacialGroup, exists=True):
            cmds.optionVar(intValue=['inViewMessageEnable', True])
            cmds.optionVar(intValue=['inViewMessageAssistEnable', True])
            cmds.optionVar(intValue=['inViewMessageStatusEnable', True])
            plug = '{0}.{1}'.format(tplFacialGroup, attr)
            value = cmds.getAttr(plug)
            cmds.setAttr(plug, not value)
            cmds.inViewMessage(clear='topCenter')
            if not value:
                mess = 'Facial control(s) are now <hl>visible</hl>.\nTo hide the control, press again the <hl>Shelf Button</hl>.'
                scriptEdMess = 'Facial control(s) are now visible. To hide the control, press again the Shelf Button.'
            else:
                mess = 'Facial control(s) are now <hl>hidden</hl>.\nTo show the control, press again the <hl>Shelf Button</hl>.'
                scriptEdMess = 'Facial control(s) are now hidden. To show the control, press again the Shelf Button.'

            cmds.inViewMessage(message=mess, position='topCenter', fade=True, fadeOutTime=1500, alpha=0.5, textAlpha=0.8)
            print scriptEdMess

            # Restore the inView help messages status
            #
            cmds.optionVar(intValue=['inViewMessageEnable', inViewMessageEnableStatus])
            cmds.optionVar(intValue=['inViewMessageAssistEnable', inViewMessageAssistEnableStatus])
            cmds.optionVar(intValue=['inViewMessageStatusEnable', inViewMessageStatusEnableStatus])


def setPreserveChildTransform(value):
    '''
    Set the preserve Child Transform Option of the moveManipContext
    '''
    cmds.manipMoveContext('Move', edit=True, preserveChildPosition=(value))


def switchPreserveChildTransform():
    '''
    Switch the way the adjustment locators move, hierarchicaly or by preserving their children positions
    '''
    inViewMessageEnableStatus = cmds.optionVar(query='inViewMessageEnable')
    inViewMessageAssistEnableStatus = cmds.optionVar(query='inViewMessageAssistEnable')
    inViewMessageStatusEnableStatus = cmds.optionVar(query='inViewMessageStatusEnable')

    if isFacialTemplateVisible():
        cmds.optionVar(intValue=['inViewMessageEnable', True])
        cmds.optionVar(intValue=['inViewMessageAssistEnable', True])
        cmds.optionVar(intValue=['inViewMessageStatusEnable', True])
        preserveChildPosition = cmds.manipMoveContext('Move', query=True, preserveChildPosition=True)
        setPreserveChildTransform((not preserveChildPosition))
        if not preserveChildPosition:
            mess = 'Facial control(s) transforms will now <hl>Preserve</hl> their children positions.\nTo have <hl>Hierarchical Transforms</hl>, press again the <hl>Shelf Button</hl>.'
            scriptEdMess = 'Facial control(s) transforms will now Preserve their children positions. To have Hierarchical Transforms, press again the Shelf Button.'
        else:
            mess = 'Facial control(s) transforms are now <hl>Hierarchical</hl>.\nTo <hl>Preserve Children Transforms</hl>, press again the <hl>Shelf Button</hl>.'
            scriptEdMess = 'Facial control(s) transforms are now Hierarchical. To Preserve Children Transforms, press again the Shelf Button.'

        cmds.inViewMessage(message=mess, position='topCenter', fade=True, fadeOutTime=1500, alpha=0.5, textAlpha=0.8)
        print scriptEdMess
    else:
        cmds.inViewMessage(message='The <hl>Facial Template</hl> is built or hidden, to avoid problems with\n<hl>Preserve Child Transform</hl> the option has been disable.', position='topCenter', fade=True, fadeOutTime=1500, alpha=0.5, textAlpha=0.8)
    # Restore the inView help messages status
    #
    cmds.optionVar(intValue=['inViewMessageEnable', inViewMessageEnableStatus])
    cmds.optionVar(intValue=['inViewMessageAssistEnable', inViewMessageAssistEnableStatus])
    cmds.optionVar(intValue=['inViewMessageStatusEnable', inViewMessageStatusEnableStatus])


def importFacialTemplate(useUserLocalTemplate=False):
    '''
    Used to import the facial nsTpl in the rig scene
    Maya have to be launch with the Launcher in order to use the nsTpl published on the server
    '''
    if not isFacialTemplateExists():
        if useUserLocalTemplate:
            if cmds.optionVar(exists='facialTemplatePath'):
                facialTemplatePath = cmds.optionVar(query='facialTemplatePath')
            else:
                facialTemplatePath = cmds.internalVar(userWorkspaceDir=True)
            multipleFilters = "Maya Files (*.ma *.mb);;Maya ASCII (*.ma);;Maya Binary (*.mb);;All Files (*.*)"
            facialTemplate = cmds.fileDialog2(caption='Import Facial Template', startingDirectory=facialTemplatePath, fileFilter=multipleFilters, selectFileFilter='ma', fileMode=1, dialogStyle=2, okCaption='Import')
            if facialTemplate and path.isfile(facialTemplate[0]):
                facialTemplate = facialTemplate[0]
                facialTemplatePath = path.dirname(facialTemplate)
                cmds.optionVar(stringValue=['facialTemplatePath', facialTemplatePath])
                cmds.file(facialTemplate, i=True, dns=True)
            else:
                raise IOError('[importFacialTemplate] The facial nsTpl file does not exist')
        #======================================================================
        # else:
        #     # import of the R&D Api to handle asset management
        #     #
        #     import emon_api as eapi
        #     # Retreive the asset
        #     #
        #     facialTpl = eapi.Asset.get('LIB_FACIAL_TEMPLATE')
        #     # Get the relative file path
        #     #
        #     fname = eapi.naming().getPath(facialTpl, '.mb', 'setup', data={'setup_type': 'TPL'})
        #     f = eapi.file.File(fname)
        #     facialTemplate = f.absolutePath()
        #     if path.isfile(facialTemplate):
        #         facialTemplatePath = f.absoluteDirname()
        #         cmds.optionVar(stringValue=['facialTemplatePath', facialTemplatePath])
        #         cmds.file(facialTemplate, i=True, dns=True)
        #     else:
        #         raise IOError('[importFacialTemplate] The facial nsTpl file does not exist')
        #======================================================================
    else:
        raise RuntimeWarning('[importFacialTemplate] The facial nsTpl file has already been imported')





























