# coding: utf-8
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc
from uas.common import exception_utils
#from series.llc.maya.setup.autorig.library import ctrlShapesLib

def rename_shapes(lTransform):
    try:
        for obj in lTransform:
            #lShp = mc.listRelatives(obj, shapes=True) or []
            lShp = mc.listRelatives(obj, shapes=True, fullPath=True) or []
            if len(lShp) > 1:
                for i in range(len(lShp)):
                    if not mc.listAttr(lShp[i], userDefined=True):
                        #mc.rename(lShp[i], obj + 'Shape' + str(i + 1))
                        mc.rename(lShp[i].split('|')[-1], obj + 'Shape' + str(i + 1))
            if len(lShp) == 1:
                if not mc.listAttr(lShp[0], userDefined=True):
                    #mc.rename(lShp[0], obj + 'Shape')
                    if not mc.objExists(obj + 'Shape'):
                        try:
                            mc.rename(lShp[0].split('|')[-1], obj + 'Shape')
                        except:
                            print obj + " shape(s) can't be renamed"
                    else:
                        try:
                            mc.rename(lShp[0].split('|')[-1], obj + 'Shape1')
                        except:
                            print obj + " shape(s) can't be renamed"
    except:
        print exception_utils.FormatException()

##lCtrl = ctrlShapesLib.get_all_ctrl()
##rename_shapes(lCtrl)