import traceback

import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging.attribute_switches import create_switch_attribute
from smks_core.rigging.blendshape_tools import add_input_blendshape
from smks_core.utils.maya.attributes import lock_attributes, set_default_value
from smks_core.utils.maya.sides import SupaSides

TEETH_ATTR = 'teeth_design'


def _teeth_visibility_patch(anim_ctrl, visibility_attrs, replace=''):
    # check that anim_ctrl exists
    assert pm.objExists(anim_ctrl), f'anim_ctrl {anim_ctrl} does not exist.'
    # check attrs amount
    amount = len(visibility_attrs)
    # assert amount == 8, f'Expected 8 teeth visibility_attrs, got: {amount}.'
    # check that all attrs exist
    for visibility_attr in visibility_attrs:
        assert pm.objExists(visibility_attr), (f'visibility_attr: '
                                               f'{visibility_attr} does not '
                                               f'exist.')
    #-------------------------------------------------------------------------

    labels = [_.node().nodeName(stripNamespace=True).replace(replace,
                                                        '').capitalize()
              for _ in visibility_attrs]
    LOGGER.info('labels:')
    for i, (geometry, label) in enumerate(zip(visibility_attrs, labels)):
        LOGGER.info(f'    - {i}: geo: {geometry}, label: {label}')

    pymel_anim_ctrl = pm.PyNode(anim_ctrl)
    create_switch_attribute(master_item=pymel_anim_ctrl,
                            attr_name=TEETH_ATTR,
                            inputs=visibility_attrs,
                            labels=labels)
    LOGGER.info('Successfully created switch_attribute:')


def _teeth_high_patch(anim_ctrl='upperteeth_1_anim', pattern='_teethHigh_msh'):
    visibility_attrs = pm.ls(f'*{pattern}.v', r=True)
    _teeth_visibility_patch(anim_ctrl, visibility_attrs, replace=pattern)


def _teeth_low_patch(anim_ctrl='lowerteeth_1_anim', pattern='_teethLow_msh'):
    visibility_attrs = pm.ls(f'*{pattern}.v', r=True)
    _teeth_visibility_patch(anim_ctrl, visibility_attrs, replace=pattern)


def patch_teeth():
    _teeth_high_patch()
    _teeth_low_patch()


def patch_jaw():
    nulls = pm.ls('tongue_1_null', 'lowerteeth_1_null')
    rivets = pm.ls('jaw_rivet')
    assert len(nulls) == 2, f'Expected 2 nulls, got: {nulls}.'
    assert len(rivets) == 1, f'Expected only 1 rivet, got: {rivets}.'
    rivet = rivets[0]
    for null in nulls:
        pm.parentConstraint(rivet, null, mo=True)


def constrain_facial():
    args = ('head_1_anim', 'facial:anim_grp')
    kwargs = {'mo': True}
    pm.parentConstraint(*args, **kwargs)
    pm.scaleConstraint(*args, **kwargs)

def connect_female_attr():
    female_attr = pm.Attribute('gender_anim.female')
    pm.connectAttr(female_attr, 'facial: ctrl_anim.Woman')
    female_attr.set(0)
    pm.parentConstraint('position_anim', 'gender_anim_null', mo=True)


def unlock_rig_root_grp():
    pm.lockNode('rig_root_grp', l=False)

def unlock_lineup_size():
    LOGGER.info('Unlocking lineup size...')
    pm.setAttr('position_anim.lineupSize', lock=False)

def set_lineup_size(value):
    LOGGER.info(f'Setting lineup size to: {value} and locking it...')
    pm.setAttr('generic_id1:position_anim.lineupSize', value, lock=True)

def lock_lineup_size():
    LOGGER.info('Locking lineup size...')
    lineup_attrs = pm.ls('position_anim.lineupSize', r=True)
    assert len(lineup_attrs) == 1, ('Expected only one lineup attribute, '
                                    f'got: {lineup_attrs}.')
    lineup_attrs[0].set(lock=True)

def lock_rig():
    nulls = pm.ls('*_null', r=True)
    grps = pm.ls('*_grp', r=True)
    if nulls or grps:
        transforms = nulls + grps
        print(f'Locking {len(nulls)} nulls and {len(grps)} grps...')
        for transform in transforms:
            attrs = []
            for channel in 'trs':
                for axis in 'xyz':
                    attrs.append(f'{transform}.{channel}{axis}')
            for attr in attrs:
                try:
                    print(f'Locking attr: {attr}...')
                    lock_attributes((attr, ), lock=True)
                except RuntimeError as e:
                    print(f'str({e})')


def patch_dvs():
    dv_dict = {'hand_ik': 'cog',
               'arm_pv': 'cog',
                'leg_pv': 'cog',
               }
    LOGGER.info('Setting default_values...')
    for name, limb in dv_dict.items():
        LOGGER.info(f'- name: {name}, limb: {limb}')
        for side in 'lr':
            LOGGER.info(f'- side: {side}')
            full_attr = pm.PyNode(f'{side}_{name}_anim.parent_leader')
            LOGGER.info(f'    full_attr: {full_attr}')
            enum = pm.getEnums(full_attr)
            valid_keys = [key for key in enum.keys() if limb in key.lower()]
            valid_key = valid_keys[0]
            LOGGER.info(f'    valid_key: {valid_key}')
            full_attr.set(valid_key)
            dv = enum.get(valid_key)
            LOGGER.info(f'    dv: {dv}')
            set_default_value(full_attr, dv)
            LOGGER.info('')


def patch_generic():
    constrain_facial()
    patch_jaw()
    # connect_female_attr()
    unlock_rig_root_grp()
    unlock_lineup_size()
    patch_dvs()


def connect_blendshapes():
    """
    Connect blendshapes with a bs_geo suffix into their corresponding _msh
    suffix geometries.
    :return:
    """
    try:
        bs_geos = pm.ls(sl=True)
        if not bs_geos:
            bs_geos = pm.ls('*_bs_geo')
        for bs_geo in bs_geos:
            msh_name = bs_geo.nodeName().replace('_bs_geo', '_msh')
            meshes = pm.ls(msh_name, r=True)
            assert len(meshes) == 1, f'Expected only one msh, found: {meshes}'
            msh = meshes[0]
            print(f'{bs_geo} -> {msh}')
            add_input_blendshape(bs_geo, msh, front_of_chain=True,
                                 prefix='', topology_check=True,
                                 naming_convention=None,
                                 blendshape_weight=1)
    except Exception:
        traceback.print_exc()
