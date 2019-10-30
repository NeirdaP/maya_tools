import maya.cmds
import maya.mel
import logging

from supa.tools.lib.py_tools.maya import display
from supa.tools.lib.py_tools.maya import attributes

# reload(display)
# reload(attributes)


def create_squash(item):
    logger = logging.getLogger('squash')
    logger.setLevel(logging.DEBUG)

    if not maya.cmds.objExists(item):
        raise NameError("Input item '{}' doesn't exist.".format(item))

    # Get base_name from item
    name_parts = item.split('_')
    if name_parts[-1] in ('anim', 'skin' 'jnt', 'ribbonJnt'):
        del name_parts[-1]
    basename = '_'.join(name_parts)
    squash_basename = '_'.join((basename, 'squash'))
    logger.debug('squash_basename: {}'.format(squash_basename))

    # get item_parent
    item_parents = maya.cmds.listRelatives(item, parent=True)
    item_parent = ''
    if item_parents:
        item_parent = item_parents[0]
    logger.debug('item_parent: {}'.format(item_parent))

    # Create squash_null
    squash_null_name = '_'.join((squash_basename, 'null'))
    squash_null = maya.cmds.group(em=True, n=squash_null_name)
    maya.cmds.parent(squash_null, item, relative=True)
    if item_parent:
        maya.cmds.parent(squash_null, item_parent)
    else:
        maya.cmds.parent(squash_null, world=True)
    logger.debug('squash_null: {}'.format(squash_null))

    # Create squash_anim
    squash_anim_name = '_'.join((squash_basename, 'anim'))
    logger.debug('squash_anim_name: {}'.format(squash_anim_name))
    mel_cmd = (
        'amSrc(amPath()+"amCreateObject.mel");'
        'amCreateObject("cube", <<1,0,0>>, 10, "{}");'
        .format(squash_anim_name))
    print mel_cmd
    squash_anim = maya.mel.eval(mel_cmd)
    display.set_color(squash_anim, 'orange')
    maya.cmds.parent(squash_anim, squash_null, relative=True)
    logger.debug('squash_anim: {}'.format(squash_anim))

    # Create pivot_null
    pivot_null_name = '_'.join((squash_basename, 'pivot', 'null'))
    pivot_null = maya.cmds.group(em=True, n=pivot_null_name)
    maya.cmds.parent(pivot_null, squash_null, relative=True)
    logger.debug('pivot_null: {}'.format(pivot_null))

    # Create item_null
    item_null_name = '_'.join((squash_basename, 'item', 'null'))
    item_null = maya.cmds.group(em=True, n=item_null_name)
    maya.cmds.parent(item_null, pivot_null, relative=True)
    maya.cmds.parent(item, item_null)
    logger.debug('item_null: {}'.format(item_null))

    # Create multiplyDivide nodes (rot_md, scale_md, sqn_md and sqscl_md)
    mds = []
    for function in ('rot', 'scl', 'sqn', 'sqscl'):
        md_name = '_'.join((squash_basename, function, 'md'))
        md = maya.cmds.createNode('multiplyDivide', n=md_name)
        maya.cmds.setAttr('.'.join((md, 'operation')), 1)
        mds.append(md)
    rot_md, scale_md, sqn_md, sqscl_md = mds

    # Create plus minus average
    pma_name = '_'.join((squash_basename, 'pivotMove', 'pma'))
    pma = maya.cmds.createNode('plusMinusAverage', n=pma_name)

    # Set values
    maya.cmds.setAttr('.'.join((sqn_md, 'operation')), 3)   # POW
    maya.cmds.setAttr('.'.join((sqn_md, 'input2')), -0.5, -0.5, -0.5)
    maya.cmds.setAttr('.'.join((rot_md, 'input2')), -1, -1, -1)
    maya.cmds.setAttr('.'.join((pma, 'operation')), 1)      # SUM

    # Connect squash_anim rotates to pivot_null rotates
    connections = (
        ('.'.join((squash_anim, 'r')), '.'.join((pivot_null, 'r'))),
        ('.'.join((squash_anim, 'r')), '.'.join((rot_md, 'input1'))),
        ('.'.join((rot_md, 'output')), '.'.join((item_null, 'r'))),
        ('.'.join((squash_anim, 'scale')), '.'.join((scale_md, 'input1'))),
        ('.'.join((scale_md, 'output')), '.'.join((pivot_null, 'scale'))),
        # ('.'.join((item, 'scale')), '.'.join((sqscl_md, 'input1'))),
        ('.'.join((sqscl_md, 'output')), '.'.join((scale_md, 'input2'))),
        ('.'.join((squash_anim, 'scale')), '.'.join((sqn_md, 'input1'))),
        ('.'.join((sqn_md, 'outputX')), '.'.join((sqscl_md, 'input1Y'))),
        ('.'.join((sqn_md, 'outputX')), '.'.join((sqscl_md, 'input2Z'))),
        ('.'.join((sqn_md, 'outputY')), '.'.join((sqscl_md, 'input1X'))),
        ('.'.join((sqn_md, 'outputY')), '.'.join((sqscl_md, 'input1Z'))),
        ('.'.join((sqn_md, 'outputZ')), '.'.join((sqscl_md, 'input2X'))),
        ('.'.join((sqn_md, 'outputZ')), '.'.join((sqscl_md, 'input2Y'))),
        ('.'.join((squash_anim, 'translate')), '.'.join((pma, 'input3D[0]'))),
        (
            '.'.join((squash_anim, 'rotatePivot')),
            '.'.join((pma, 'input3D[1]'))),
        (
            '.'.join((squash_anim, 'rotatePivotTranslate')),
            '.'.join((pma, 'input3D[2]'))),
        ('.'.join((pma, 'output3D')), '.'.join((pivot_null, 'rotatePivot'))),
        ('.'.join((pma, 'output3D')), '.'.join((pivot_null, 'scalePivot'))),
        ('.'.join((pma, 'output3D')), '.'.join((item_null, 'rotatePivot'))),
        ('.'.join((pma, 'output3D')), '.'.join((item_null, 'scalePivot'))),
    )
    for src, dest in connections:
        attributes.connect_attributes([src], [dest])

    return item_null


def patch_squash(
        anim_jnt_null = 'c_head_anim_jnt_null',
        squash_null = 'c_head_squash_null',
        squash_anim = 'c_head_squash_anim',
        pvt_null = 'c_head_pvt_null',
        null = 'c_head_null',
        anim = 'c_head_anim'):

    # get children
    children = maya.cmds.listRelatives(anim, c=True)

    settings = (
        (children, pvt_null),
        (anim, anim_jnt_null),
        (squash_null, anim),
        # (squash_anim, squash_null),
        (pvt_null, anim),
        # (null, pvt_null),
    )
    for child, parent in settings:
        logging.info('parenting {} to {}...'.format(child, parent))
        maya.cmds.parent(child, parent)

    # break connections
    attributes.break_connections('{}.r'.format(pvt_null))