__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"


from series.llc.maya.setup.rig_S3 import ReM_core
import shapes, dag, attributes
import maya.cmds as mc


@ReM_core.undoable
def setBindPose(nodes):
    # init
    nodes = ReM_core.convertToList(nodes)
    # set bindPose on nodes
    for node in nodes:
        # create attributes
        if mc.attributeQuery('bindPoseAttrs', n=node, ex=True):
            indices = mc.getAttr(node + '.bindPoseAttrs', multiIndices=True) or []
            if indices:
                for x in indices:
                    mc.removeMultiInstance('{0}.bindPoseAttrs[{1}]'.format(node, x))
        else:
            mc.addAttr(node, ln='bindPoseAttrs', multi=True, dt='string')
        if mc.attributeQuery('bindPoseValues', n=node, ex=True):
            indices = mc.getAttr(node + '.bindPoseValues', multiIndices=True) or []
            if indices:
                for x in indices:
                    mc.removeMultiInstance('{0}.bindPoseValues[{1}]'.format(node, x))
        else:
            mc.addAttr(node, ln='bindPoseValues', multi=True, at='float')
        # set bindPose
        keyableAttrs = mc.listAttr(node, visible=True, keyable=True, scalar=True, leaf=True, shortNames=True) or []
        if keyableAttrs:
            bindPoseAttrs = []
            bindPoseValues = []
            idx = 0
            for x in xrange(len(keyableAttrs)):
                plug = '{0}.{1}'.format(node, keyableAttrs[x])
                if mc.objExists(plug):
                    bpAttrsPlug = node + '.bindPoseAttrs[{}]'.format(idx)
                    mc.setAttr(bpAttrsPlug, keyableAttrs[x], type='string')
                    bindPoseAttrs.append(keyableAttrs[x])
                    value = mc.getAttr(plug)
                    bpValuesPlug = node + '.bindPoseValues[{}]'.format(idx)
                    mc.setAttr(bpValuesPlug, value)
                    bindPoseValues.append(value)
                    idx += 1


@ReM_core.undoable
def squashControl(*nodes):
    """ make a squash control for nodes """
    nodes = ReM_core.convertToList(nodes)
    # check selection
    if not nodes:
        mc.warning('[ReM_liTools][squashControl] - There is no nodes to add squash')
        return
    # loop in nodes
    for node in nodes:
        # init
        root = ReM_core.setName(node, a='Scale', it=False)
        ctrl = ReM_core.setName(node, p='c', ai='Scale')
        squash = ReM_core.setName(node, p='sqh', ai='Scale')
        rev = ReM_core.setName(node, p='rev', ai='Scale')
        loc = ReM_core.setName(node, p='loc', ai='Scale')
        mdl_squash = ReM_core.setName(node, p='mdl', ai='ScaleSquash')
        md_power = ReM_core.setName(node, p='md', ai='ScalePower')
        md_divide = ReM_core.setName(node, p='md', ai='ScaleDivide')
        md_multA = ReM_core.setName(node, p='md', ai='ScaleMultA')
        md_multB = ReM_core.setName(node, p='md', ai='ScaleMultB')
        md_factor = ReM_core.setName(node, p='md', ai='ScaleFactor')
        rvs = ReM_core.setName(node, p='rvs', ai='Scale')
        pma = ReM_core.setName(node, p='pma', ai='Scale')
        md_rvs = ReM_core.setName(node, p='md', ai='ScaleRvs')
        mltm = ReM_core.setName(node, p='mltm', ai='Scale')
        dm_rev = ReM_core.setName(node, p='dm', ai='ScaleRev')
        dm_loc = ReM_core.setName(node, p='dm', ai='ScaleLoc')
        # check if exists
        if mc.objExists(root):
            mc.warning('[ReM_liTools][squashControl] - Squash already exists, abort for ' + node)
            continue
        # root
        root = mc.createNode('transform', n=root)
        mc.parent(root, node)
        mc.setAttr(root + '.translate', 0, 0, 0)
        mc.setAttr(root + '.rotate', 0, 0, 0)
        mc.parent(root, mc.listRelatives(node, p=True)[0])
        # ctrl
        ctrl = shapes.make_sphere(ctrl)
        dag.setNodeColor(ctrl, ci=12)
        mc.parent(ctrl, root)
        mc.setAttr(ctrl + '.translate', 0, 0, 0)
        mc.setAttr(ctrl + '.rotate', 0, 0, 0)
        attributes.addEnum(ctrl, n='options', e=['.'], m='displayable')
        attributes.addFloat(ctrl, n='squash', hmin=True, min=0, hmax=True, max=10, hd=True, d=10)
        # mdl_squash
        mdl_squash = mc.createNode('multDoubleLinear', n=mdl_squash)
        mc.connectAttr(ctrl + '.squash', mdl_squash + '.input1', f=True)
        mc.setAttr(mdl_squash + '.input2', 0.1)
        # squash
        squash = mc.createNode('transform', n=squash)
        mc.parent(squash, ctrl)
        mc.setAttr(squash + '.translate', 0, 0, 0)
        mc.setAttr(squash + '.rotate', 0, 0, 0)
        # md_power
        md_power = mc.createNode('multiplyDivide', n=md_power)
        mc.connectAttr(ctrl + '.scale', md_power + '.input1', f=True)
        mc.setAttr(md_power + '.input2', 0.5, 0.5, 0.5)
        mc.setAttr(md_power + '.operation', 3)
        # md_divide
        md_divide = mc.createNode('multiplyDivide', n=md_divide)
        mc.connectAttr(md_power + '.output', md_divide + '.input2', f=True)
        mc.setAttr(md_divide + '.input1', 1, 1, 1)
        mc.setAttr(md_divide + '.operation', 2)
        # md_mult1
        md_multA = mc.createNode('multiplyDivide', n=md_multA)
        mc.connectAttr(ctrl + '.scale', md_multA + '.input1', f=True)
        mc.connectAttr(md_divide + '.outputY', md_multA + '.input2X', f=True)
        mc.connectAttr(md_divide + '.outputX', md_multA + '.input2Y', f=True)
        mc.connectAttr(md_divide + '.outputX', md_multA + '.input2Z', f=True)
        mc.setAttr(md_multA + '.operation', 1)
        # md_mult2
        md_multB = mc.createNode('multiplyDivide', n=md_multB)
        mc.connectAttr(md_multA + '.output', md_multB + '.input1', f=True)
        mc.connectAttr(md_divide + '.outputZ', md_multB + '.input2X', f=True)
        mc.connectAttr(md_divide + '.outputZ', md_multB + '.input2Y', f=True)
        mc.connectAttr(md_divide + '.outputY', md_multB + '.input2Z', f=True)
        mc.setAttr(md_multB + '.operation', 1)
        # md_factor
        md_factor = mc.createNode('multiplyDivide', n=md_factor)
        mc.connectAttr(md_multB + '.output', md_factor + '.input1', f=True)
        mc.connectAttr(mdl_squash + '.output', md_factor + '.input2X', f=True)
        mc.connectAttr(mdl_squash + '.output', md_factor + '.input2Y', f=True)
        mc.connectAttr(mdl_squash + '.output', md_factor + '.input2Z', f=True)
        mc.setAttr(md_factor + '.operation', 1)
        # rvs
        rvs = mc.createNode('reverse', n=rvs)
        mc.connectAttr(mdl_squash + '.output', rvs + '.inputX', f=True)
        mc.connectAttr(mdl_squash + '.output', rvs + '.inputY', f=True)
        mc.connectAttr(mdl_squash + '.output', rvs + '.inputZ', f=True)
        # md_rvs
        md_rvs = mc.createNode('multiplyDivide', n=md_rvs)
        mc.connectAttr(rvs + '.output', md_rvs + '.input1', f=True)
        mc.connectAttr(ctrl + '.scale', md_rvs + '.input2', f=True)
        mc.setAttr(md_rvs + '.operation', 1)
        # pma
        pma = mc.createNode('plusMinusAverage', n=pma)
        mc.connectAttr(md_factor + '.output', pma + '.input3D[0]', f=True)
        mc.connectAttr(md_rvs + '.output', pma + '.input3D[1]', f=True)
        mc.connectAttr(pma + '.output3D', squash + '.scale', f=True)
        # rev
        rev = mc.createNode('transform', n=rev)
        mc.parent(rev, squash)
        # mltm
        mltm = mc.createNode('multMatrix', n=mltm)
        mc.connectAttr(root + '.parentInverseMatrix', mltm + '.matrixIn[0]', f=True)
        mc.connectAttr(ctrl + '.inverseMatrix', mltm + '.matrixIn[1]', f=True)
        # dm_rev
        dm_rev = mc.createNode('decomposeMatrix', n=dm_rev)
        mc.connectAttr(mltm + '.matrixSum', dm_rev + '.inputMatrix', f=True)
        mc.connectAttr(dm_rev + '.outputTranslate', rev + '.translate', f=True)
        mc.connectAttr(dm_rev + '.outputRotate', rev + '.rotate', f=True)
        mc.connectAttr(dm_rev + '.outputScale', rev + '.scale', f=True)
        mc.connectAttr(dm_rev + '.outputShear', rev + '.shear', f=True)
        # loc
        loc = mc.createNode('transform', n=loc)
        mc.parent(loc, rev)
        # dm_loc
        dm_loc = mc.createNode('decomposeMatrix', n=dm_loc)
        mc.connectAttr(loc + '.worldMatrix[0]', dm_loc + '.inputMatrix', f=True)
        mc.connectAttr(dm_loc + '.outputTranslate', node + '.translate', f=True)
        mc.connectAttr(dm_loc + '.outputRotate', node + '.rotate', f=True)
        mc.connectAttr(dm_loc + '.outputScale', node + '.scale', f=True)
        mc.connectAttr(dm_loc + '.outputShear', node + '.shear', f=True)


@ReM_core.undoable
def rigBase():
    """ create world walk fly, and groups """
    if mc.objExists('WORLD'):
        mc.confirmDialog(title='Warning', message='Un rigBase semble deja existant, merci de verifier la scene',
                         button=['OK'], defaultButton='OK', dismissString='OK')
    # world
    world = mc.curve(name='WORLD', degree=1, point=[(-4, 0, -4), (4, 0, -4), (4, 0, 4), (-4, 0, 4), (-4, 0, -4)],
                     knot=[0, 1, 2, 3, 4])
    mc.setAttr('WORLD.visibility', keyable=False, channelBox=True)
    mc.rename('curveShape1', 'WORLDShape')
    mc.setAttr('%sShape.overrideEnabled' % world, 1)
    mc.setAttr('%sShape.overrideColor' % world, 17)
    # walk
    rootWalk = mc.createNode('transform', name='root_WALK')
    walk = mc.curve(name='c_WALK', degree=1, point=[(-3, 0, -3), (3, 0, -3), (3, 0, 3), (-3, 0, 3), (-3, 0, -3)],
                    knot=[0, 1, 2, 3, 4])
    mc.setAttr('c_WALK.visibility', keyable=False, channelBox=True)
    mc.rename('curveShape1', 'c_WALKShape')
    mc.setAttr('%sShape.overrideEnabled' % walk, 1)
    mc.setAttr('%sShape.overrideColor' % walk, 24)
    mc.parent(rootWalk, world)
    mc.parent(walk, rootWalk)
    # fly
    rootFly = mc.createNode('transform', name='root_FLY')
    fly = mc.circle(degree=3, radius=2, name='c_FLY', constructionHistory=False, sweep=360, fixCenter=1,
                    normal=[0, 1, 0])
    mc.setAttr('c_FLY.visibility', keyable=False, channelBox=True)
    mc.setAttr('%sShape.overrideEnabled' % fly[0], 1)
    mc.setAttr('%sShape.overrideColor' % fly[0], 24)
    jntFly = mc.joint(name='sk_FLY')
    mc.setAttr('%s.drawStyle' % jntFly, 0)
    mc.parent(rootFly, walk)
    mc.parent(fly, rootFly)
    # rig
    rig = mc.createNode('transform', name='RIG')
    joint = mc.createNode('transform', name='JOINTS')
    mc.parent(joint, rig)
    # hook
    hook = dag.createHook(['c_FLY'])[0]
    mc.parent(hook, joint)
    mc.select(cl=True)


@ReM_core.undoable
def createHierarchy(selection=[]):
    """ create a hierarchy based on selection of tpl """
    if not mc.objExists('TPL'): mc.createNode('transform', n='TPL')
    for tpl in selection:
        # init
        name = ReM_core.remove_prefixe(tpl)
        # set tpl
        if not mc.attributeQuery('rig', node=tpl, ex=True):
            mc.addAttr(tpl, ln='rig', at='message', multi=True)
        tplParent = mc.listRelatives(tpl, parent=True)
        if not mc.attributeQuery('Parent', node=tpl, ex=True):
            mc.addAttr(tpl, ln='Parent', at='message')
        if tplParent:
            if tplParent[0] != 'TPL':
                if not mc.isConnected('{}.message'.format(tplParent[0]), '{}.Parent'.format(tpl)):
                    mc.connectAttr('{}.message'.format(tplParent[0]), '{}.Parent'.format(tpl), f=True)
        else:
            mc.parent(tpl, 'TPL')
        # build rig
        checkRoot = mc.listConnections('{}.rig'.format(tpl), d=False, s=True) or []
        if len(checkRoot) == 0:
            # create nodes
            root = mc.createNode('joint', n=('root_{}'.format(name)))
            ctrl = mc.createNode('transform', n=('c_{}'.format(name)))
            jnt = mc.createNode('joint', n=('sk_{}'.format(name)))
            rvs = mc.createNode('reverse', n=('rvs_{}'.format(name)))
            # add attr
            mc.addAttr(ctrl, ln='parentScale', at='bool', dv=1)
            # set attr
            mc.setAttr('{}.drawStyle'.format(root), 2)
            mc.setAttr('{}.parentScale'.format(ctrl), e=True, cb=True)
            mc.setAttr('{}.rotateOrder'.format(ctrl), e=True, cb=True)
            mc.setAttr('{}.displayHandle'.format(ctrl), 1)
            mc.setAttr('{}.overrideEnabled'.format(ctrl), 1)
            mc.setAttr('{}.overrideColor'.format(ctrl), 17)
            # connect attr
            mc.connectAttr('{}.translate'.format(ctrl), '{}.translate'.format(jnt), f=True)
            mc.connectAttr('{}.rotate'.format(ctrl), '{}.rotate'.format(jnt), f=True)
            mc.connectAttr('{}.scale'.format(ctrl), '{}.scale'.format(jnt), f=True)
            mc.connectAttr('{}.rotateOrder'.format(ctrl), '{}.rotateOrder'.format(jnt), f=True)
            mc.connectAttr('{}.rotateAxis'.format(ctrl), '{}.rotateAxis'.format(jnt), f=True)
            mc.connectAttr('{}.rotatePivotTranslate'.format(ctrl), '{}.rotatePivotTranslate'.format(jnt), f=True)
            mc.connectAttr('{}.parentScale'.format(ctrl), '{}.inputX'.format(rvs), f=True)
            mc.connectAttr('{}.outputX'.format(rvs), '{}.segmentScaleCompensate'.format(root), f=True)
            mc.connectAttr('{}.scale'.format(root), '{}.inverseScale'.format(jnt), f=True)
            mc.connectAttr('{}.message'.format(root), '{}.rig[0]'.format(tpl), f=True)
            mc.connectAttr('{}.message'.format(ctrl), '{}.rig[1]'.format(tpl), f=True)
            mc.connectAttr('{}.message'.format(jnt), '{}.rig[2]'.format(tpl), f=True)
            # parent
            mc.parent(ctrl, root)
            mc.parent(jnt, root)
        else:
            root = mc.listConnections('{}.rig[0]'.format(tpl))[0]
            ctrl = mc.listConnections('{}.rig[1]'.format(tpl))[0]
            jnt = mc.listConnections('{}.rig[2]'.format(tpl))[0]
        # position
        parent = mc.listRelatives(root, allParents=True) or []
        if not parent:
            mc.parent(root, w=True)
        pos = mc.xform(tpl, q=True, ws=True, translation=True)
        rot = mc.xform(tpl, q=True, ws=True, rotation=True)
        mc.setAttr('{}.translate'.format(root), pos[0], pos[1], pos[2])
        mc.setAttr('{}.rotate'.format(root), rot[0], rot[1], rot[2])
        # hierarchy
        tplParent = mc.listConnections('{}.Parent'.format(tpl), s=True)
        if tplParent:
            jntParent = mc.listConnections('{}.rig[2]'.format(tplParent[0]), s=True)
            mc.parent(root, jntParent)


@ReM_core.undoable
def autoSetCtrls():
    """ auto set ctrls """
    ctrls = mc.ls('c_*', type='transform')
    if mc.objExists('WORLD'): ctrls.insert(0, 'WORLD')
    for ctrl in ctrls:
        print ctrl
        # init
        cgSet = [i for i in mc.listConnections('{0}.message'.format(ctrl)) or [] if 'cg_' in i]
        ctrlSet = mc.listConnections(ctrl, type='objectSet') or []
        # get set
        if len(cgSet) == 0:
            if mc.objExists('RIG:ctrl_all'):
                goodSet = 'RIG:ctrl_all'
            elif mc.objExists('ctrl_all'):
                goodSet = 'ctrl_all'
        else:
            goodSet = mc.listConnections('{}.ctrlSet'.format(cgSet[0]))[0]
        # remove from bad sets
        for s in ctrlSet:
            if s != goodSet:
                mc.sets(ctrl, rm=s)
        # add to good set
        if not mc.sets(ctrl, im=goodSet): mc.sets(ctrl, add=goodSet)

