# coding: utf8

# Copyright (c) 2016-2020 Karlab


from __future__ import unicode_literals

"""
Script that drives meshes of a destination rig (mirror) by meshes of a source rig.

- connects source outMesh > dest inMesh
- ensure mirror rig can be placed/offseted anywhere (by compensating source rig's placement)


USAGE :

src_ns = 'DaveCasual'
dest_ns = 'DaveMirror'
connectMirrorMeshes(src_ns, dest_ns)
"""


from maya import cmds

import kl_geom_lib as geo


__author__ = 'Karlab'
__contact__ = 'contact@karlab.fr'
__copyright__ = 'Copyright 2020, Karlab'


MSH_GRP_NAME = 'msh_grp'
CTRL_TO_COMPENSATE = 'walk_ctrl'
DEST_COMPENSATE_INPUT = 'source_walk_pos'


# -----------------------------------------------------------------------------
# Main functions
# -----------------------------------------------------------------------------

def _connectInOutMeshes(src_ns, dest_ns):
    """
    Script that connects meshes of a source rig to meshes of a destination rig.

    - connects source outMesh > dest inMesh

    @param src_ns : source rig's namespace
    @param src_ns : destination rig's namespace
    """
    # define namespaces
    srcNs = src_ns
    if ':' not in srcNs:
        srcNs = srcNs + ':'

    destNs = dest_ns
    if ':' not in destNs:
        destNs = destNs + ':'

    # get mesh groups
    srcMshGrp = srcNs + MSH_GRP_NAME
    destMshGrp = destNs + MSH_GRP_NAME

    if not srcMshGrp:
        cmds.inViewMessage(amg='Could not find any mesh group <hl>"{}"</hl> with given namespace !'.format(srcMshGrp), pos='midCenterTop', fade=True)
        cmds.warning('#! Could not find any mesh group "{}" with given namespace !'.format(srcMshGrp))
        return
    if not destMshGrp:
        cmds.inViewMessage(amg='Could not find any mesh group <hl>"{}"</hl> with given namespace !'.format(destMshGrp), pos='midCenterTop', fade=True)
        cmds.warning('#! Could not find any mesh group "{}" with given namespace !'.format(destMshGrp))
        return

    # get mirror geoms
    mirrorMshs = cmds.filterExpand(destMshGrp, fp=False, sm=12)

    for mirrorTrsf in mirrorMshs:
        # get equivalent MOD geoms
        daveTrsf = mirrorTrsf.replace(destNs, srcNs)
        if not cmds.objExists(daveTrsf):
            cmds.setAttr(mirrorTrsf + '.v', False)
            cmds.warning('#!    Could not find "{}" >> hidding it !'.format(daveTrsf))
            continue

        geo.updateGeomTopo(daveTrsf, mirrorTrsf, keep_con=True)

        print '#    Successfully connected "{}" Shape...'.format(daveTrsf)


def connectMirrorMeshes(src_ns, dest_ns):
    """
    Script that connects meshes of a source rig to meshes of a destination rig.

    - connects source outMesh > dest inMesh

    @param src_ns : source rig's namespace
    @param src_ns : destination rig's namespace
    """
    # define namespaces
    srcNs = src_ns
    if ':' not in srcNs:
        srcNs = srcNs + ':'

    destNs = dest_ns
    if ':' not in destNs:
        destNs = destNs + ':'

    # connect meshes
    _connectInOutMeshes(srcNs, destNs)

    # compensate dest rig placement
    srcObj = srcNs + CTRL_TO_COMPENSATE
    destObj = destNs + DEST_COMPENSATE_INPUT

    dcMtx = cmds.createNode('decomposeMatrix', n=(CTRL_TO_COMPENSATE + '_dcmtx'))
    cmds.connectAttr((srcObj + '.worldMatrix[0]'), (dcMtx + '.inputMatrix'), f=True)

    # output conn
    if not cmds.isConnected((dcMtx + '.outputTranslate'), (destObj + '.t')):
        cmds.connectAttr((dcMtx + '.outputTranslate'), (destObj + '.t'), f=True)
    if not cmds.isConnected((dcMtx + '.outputRotate'), (destObj + '.r')):
        cmds.connectAttr((dcMtx + '.outputRotate'), (destObj + '.r'), f=True)
    if not cmds.isConnected((dcMtx + '.outputScale'), (destObj + '.s')):
        cmds.connectAttr((dcMtx + '.outputScale'), (destObj + '.s'), f=True)
