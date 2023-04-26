#   set IDs : IDsProc
#-----------

import maya.cmds as cmds
import os
import os.path
import maya.mel as mel
import random

def setIDsOnAssets():
    listAssets = cmds.ls('*id*' , l=True , ap=True , r=True)
    if not listAssets ==[]:

        #Asset = '|Q00_S001_P002_Anim_Cooked:_ASSETS_|Q00_S001_P002_Anim_Cooked:Bank|Q00_S001_P002_Anim_Cooked:PROPS|Q00_S001_P002_Anim_Cooked:Restaurant|Q00_S001_P002_Anim_Cooked:MenuTop|Q00_S001_P002_Anim_Cooked:id0'
        inc=1
        # Asset = listAssets[15]
        for Asset in listAssets:
            if Asset.find('Anim_Cooked:Bank')>=0:

                cmds.select(Asset , hi=True)
                sels = cmds.ls(sl=True)
                for sel in sels:
                    mel.eval('vrayAddAttr '+sel+' vrayObjectID')
                    cmds.setAttr(sel+'.vrayObjectID' , inc)
            inc=inc+1
            
def setIDsOnMaterials():
    listMaterials = cmds.ls(type='shadingEngine')
    if not listMaterials ==[]:
        mat = listMaterials[0]
        for mat in listMaterials:
            mel.eval('vrayAddAttr '+mat+' vrayColorId')
            cmds.setAttr(mat+'.vrayColorId' , random.random(),random.random(),random.random() , type='double3')
