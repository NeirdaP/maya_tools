# coding=utf-8
__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"

import maya.cmds as mc

error = False

# initializing
print '[ReM_liTools] - initializing ...'


# plugins needed
print '[ReM_liTools] - plugins loading ...'
modules = mc.moduleInfo(listModules=True)
if not 'MayaBonusTools' in modules:
    mc.warning('[ReM_liTools] - tool needs MayaBonusTool for good work, please install MayaBonusTool ...')
    error = True
else:
    if not mc.pluginInfo('pointOnMeshInfo', query=True, loaded=True):
        mc.loadPlugin('pointOnMeshInfo', quiet=True)
    if not mc.pluginInfo('closestPointOnCurve', query=True, loaded=True):
        mc.loadPlugin('closestPointOnCurve', quiet=True)
    if not mc.pluginInfo('matrixNodes', query=True, loaded=True):
        mc.loadPlugin('matrixNodes', quiet=True)
    if not mc.pluginInfo('nearestPointOnMesh', query=True, loaded=True):
        mc.loadPlugin('nearestPointOnMesh', quiet=True)


# done
if not error:
    print '[ReM_liTools] - DONE'
