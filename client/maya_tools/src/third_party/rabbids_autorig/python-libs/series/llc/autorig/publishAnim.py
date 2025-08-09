# coding: utf-8

import maya.cmds as mc
from series.llc.maya.setup.autorig.core import custom_shape_joint
from series.llc.autorig.sets.set_build import rnm_ctrl_shp
from series.llc.pipeline.defines import LLCNodeName

"""
def lock_mesh():
    lGeo = mc.ls('*GEO', allPaths=True)
    for geo in lGeo:
        lGEOHi = mc.listRelatives(geo, allDescendents=True, fullPath=True) or []
        for obj in lGEOHi:
            if mc.objectType(obj) == 'transform' or 'shape':
                mc.setAttr(obj +'.overrideEnabled', 1)
                mc.setAttr(obj + '.overrideDisplayType', 2)
        print 'display locked on all child :', geo
"""
def remove_nodes(lTypesNode, lToKeep):
    for typeNode in lTypesNode:
        lNodes = mc.ls(type=typeNode)
        for toKeep in lToKeep:
            if toKeep in lNodes:
                lNodes.remove(toKeep)
        for node in lNodes:
            mc.lockNode(node, lock=False)
            mc.delete(node)
#remove_nodes(['displayLayer'], ['defaultLayer'])


def lock_shapes_and_smooth():
    topNode = mc.ls(type='transform')[0]
    lMsh = mc.ls(type = 'mesh')
    if not mc.attributeQuery('lockMesh', n=topNode, ex=True):
        mc.addAttr(topNode, ln='lockMesh', at='enum', en='Unlock:Lock', dv=1)
    lOldTopNode = mc.ls('*.lockMesh', type='transform') or []
    for oldTopNode in lOldTopNode:
        mc.connectAttr(topNode+'.lockMesh', oldTopNode, f=True)
    for msh in lMsh:
        mc.connectAttr(topNode+'.lockMesh', msh +'.overrideEnabled')
        mc.setAttr(msh + '.overrideDisplayType', 2)
        for attr in ['.displaySubdComps', '.smoothLevel', '.useSmoothPreviewForRender']:
            mc.setAttr(msh+attr, lock=True)


def set_joint_draw(state=2):
    lSk = mc.ls(type='joint', allPaths=True) or []
    for sk in lSk:
        if not mc.listConnections(sk + '.drawStyle', connections=True, destination=True, source=False):
            if not mc.getAttr(sk + '.drawStyle', lock=True):
                mc.setAttr(sk + '.drawStyle', state)

def hide_ctrl_hist():
    lNodes = mc.ls()
    for node in lNodes:
        if not mc.attributeQuery('nodeType', n=node, ex=True):
            mc.setAttr(node + '.isHistoricallyInteresting', 0)
        elif not mc.getAttr(node + '.nodeType') == 'control':
            mc.setAttr(node + '.isHistoricallyInteresting', 0)

def set_off_set_bind_pose():
    if mc.objExists(LLCNodeName.TOP_NODE + '.skinJoints'):
        mc.setAttr(LLCNodeName.TOP_NODE + '.skinJoints', 0)

def hideCurvesAttr():
    lCrv = mc.ls(type='nurbsCurve', r=True)
    for crv in lCrv:
        custom_shape_joint.HiddeAttributShape(crv)

def hideCurvesAttr():
    lCrv = mc.ls(type='nurbsCurve', r=True)
    for crv in lCrv:
        custom_shape_joint.HiddeAttributShape(crv)


def crt_vanim():
    remove_nodes(['displayLayer'], ['defaultLayer'])
    lock_shapes_and_smooth()
    set_joint_draw()
    hide_ctrl_hist()
    set_off_set_bind_pose()
    #rnm_ctrl_shp() # a faire avant le publish ?

