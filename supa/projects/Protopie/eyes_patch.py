from maya import cmds

# Eyes Patch from Ali Hamdam
for obj in ['LocalEyelidRig_Eye', 'Eye']:
    for side in ['_L', '_R']:
        cmds.setAttr(obj + side + '.jo', 0, 0, 0, type='float3')
        cmds.setAttr(obj + side + '.rotateOrder', 0)
