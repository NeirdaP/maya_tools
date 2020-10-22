# coding: utf-8
__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc

from series.llc.maya.setup.autorig.core import naming, namespace

"""
nsArm = 'ARM'
nsBase = 'WORLD'
nsFinger = 'FINGER'
nsFoot = 'FOOT'
nsHand = 'HAND'
nsHead = 'HEAD'
nsLeg = 'LEG'
nsNeck = 'NECK'
nsShoulder = 'CLAVICLE'
nsSpine = 'SPINE'
nsTail = 'TAIL'
nsThumb = 'THUMB'
nsToe = 'TOE'
"""


def getLHooks(parentTPL):
    ## define how the building rig have to be attach to the parent rig
    ## module = father module on wich the rig is been built have to be parented

    nspaceTPL = namespace.getNspaceFromObj(parentTPL)
    module = namespace.getModuleFromeNspace(nspaceTPL)
    nspaceRIG = namespace.getNsapceRIG(nspaceTPL)
    lHooks = []

    if naming.nsArm == module:
        lHooks = mc.ls(':' + nspaceRIG + ':sk_*')

    if naming.nsClavicle == module:
        #lHooks = mc.ls(':' + nspaceRIG + ':sk_*')

        lHooks = mc.ls(':' + nspaceRIG + ':*.'+naming.clavHook, o=True)


    if naming.nsBase == module :
        lHooks = [':'+nspaceRIG+':'+'loc_FLY']

    if naming.nsFoot == module:
        lHooks = mc.ls(':' + nspaceRIG + ':sk_*')

    if naming.nsHand == module:
        lHooks = mc.ls(':' + nspaceRIG + ':sk_*')

    if naming.nsHead == module:
        lHooks = mc.ls(':' + nspaceRIG + ':sk_*')

    if naming.nsNeck == module :
        lHooks = mc.ls(':'+nspaceRIG+':buf_*')

    if naming.nsSpine == module :
        lHooks = mc.ls(':' + nspaceRIG + ':buf_*')
        if 'tpl_spine_mr' in parentTPL:
            lHooks = mc.ls(':' + nspaceRIG + ':c_spineDn')
        elif mc.attributeQuery(naming.tplEndSpine, n=parentTPL, ex=True):
            lHooks = mc.ls(mc.listRelatives(':' + nspaceRIG + ':o_spine', c=True,  type='joint'))




    if naming.nsLeg == module :
        lHooks = mc.ls(':' + nspaceRIG + ':sk_*')



    return lHooks