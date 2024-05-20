import os
import traceback

import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.pipe.config import FilExtension
from smks_core.pipe.file_paths import get_latest_file_path_from_directory

from smks_core.maya.xforms import set_limits

from smks_core.maya.rigging.attribute_switches import create_switch_attribute
from smks_core.maya.rigging.blendshape_tools import add_input_blendshape
from smks_core.maya.attributes.set import set_default_value
from smks_core.maya.attributes.lock import lock_attributes
from smks_core.maya.attributes.attribute_types import XFORM_ATTRIBUTES
from smks_core.pymonk.limbs.maya_limbs.maya_limb_model_manager import (
    MayaLimbModelManager)
from smks_core.python.lists import print_list

try:
    from supa.lib.py_tools.features.pymonk.controller import (
    pymonk_view_controller)
except Exception as e:
    LOGGER.error(str(e))
    pymonk_view_controller = None


# Project Settings
TEETH_ATTR = 'teeth_design'
ADULT_SIZE = 1.2
NAMESPACE = 'generic02_id1:'
LINEUP_SIZE_ATTR = 'position_anim.lineupSize'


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
    """
    DEPRECATED - using geometries with Pymonk limbs
    Returns:

    """
    _teeth_high_patch()
    _teeth_low_patch()


def patch_jaw():
    LOGGER.info('Running patch_jaw...')
    nulls = pm.ls('tongue_1_null', 'lowerteeth_1_null')
    LOGGER.info(f'nulls: {nulls}')
    rivets = pm.ls('jaw_rivet')
    LOGGER.info(f'rivets: {rivets}')
    assert len(nulls) == 2, f'Expected 2 nulls, got: {nulls}.'
    assert len(rivets) == 1, f'Expected only 1 rivet, got: {rivets}.'
    rivet = rivets[0]
    for null in nulls:
        LOGGER.info(f'parentConstraining: {rivet} -> {null}')
        pm.parentConstraint(rivet, null, mo=True)


def patch_spine(lock_and_hide=False):
    """
    Lock and Hide spine1 anim. DEPRECATED PATCH
    """
    # re-parent spine_2_anim to cog_1_anim
    spine_2_anim = pm.PyNode('spine_2_anim')
    cog_1_anim = pm.PyNode('cog_1_anim')
    pm.controller(spine_2_anim, cog_1_anim, edit=True, parent=True)

    spine_1_anim = pm.PyNode('spine_1_anim')
    if lock_and_hide:
        # hide spine_1_anim's shape

        spine_1_anim.getShape().v.set(False)

        # disconnect from limb's fk_anims
        spine_limb = pm.PyNode('spine_limb')
        pm.disconnectAttr(spine_limb.fk_anims[0], spine_1_anim.limb_part_type)

        # Lock xform attributes
        xform_attrs = list(XFORM_ATTRIBUTES)
        xform_attrs.append('v')
        lock_attributes([f'{spine_1_anim}.{a}' for a in xform_attrs], lock=True)
    else:
        spine_2_null = spine_2_anim.getParent()
        spine_1_anim_children = spine_1_anim.getChildren()
        assert spine_2_null in spine_1_anim_children, ('Expected that '
                                                       'spine_2_null be in '
                                                       'spine_1_anim_children.')
        spine_2_null_shapes = spine_2_null.getShapes()
        assert not spine_2_null_shapes, (f'Expected a shapeless transform, '
                                         f'got: {spine_2_null_shapes}')
        pm.parent(spine_2_null, cog_1_anim)
        spine_1_anim_children = spine_1_anim.getChildren(type='transform')
        assert not spine_1_anim_children, (f'Expected no children, '
                                           f'got: {spine_1_anim_children}')
        pm.delete(spine_1_anim)


def constrain_facial(namespace=''):
    LOGGER.info('running constrain_facial...')
    args = ('head_1_anim', f'{namespace}facial_anim_grp')
    kwargs = {'mo': True}
    pm.parentConstraint(*args, **kwargs)
    pm.scaleConstraint(*args, **kwargs)


def connect_female_attr(namespace=''):
    female_attr = pm.PyNode('gender_anim.female')
    pm.connectAttr(female_attr, f'{namespace}ctrl_anim.Woman')
    female_attr.set(0)
    pm.parentConstraint('position_anim', 'gender_anim_null', mo=True)


def unlock_rig_root_grp():
    pm.lockNode('rig_root_grp', l=False)


def unlock_lineup_size(namespace=''):
    LOGGER.info('Unlocking lineup size...')
    pm.setAttr(f'{LINEUP_SIZE_ATTR}', lock=False)


def set_lineup_size(value, namespace=NAMESPACE):
    LOGGER.info(f'Setting lineup size to: {value} and locking it...')
    unlock_lineup_size()
    pm.setAttr(f'{LINEUP_SIZE_ATTR}', value, lock=True)


def lock_lineup_size(namespace=NAMESPACE):
    LOGGER.info('Locking lineup size...')
    lineup_attrs = pm.ls(f'{LINEUP_SIZE_ATTR}', r=True)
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


def limit_ik_limbs():
    settings = (('hand_clavicle', 'r', ((), (0, 0), (0, 0))),
                # ('hip', 'r', ((), (0, 0), ()))
                )
    for limb_type, channel, limb_settings in settings:
        for side in 'lr':
            # item = f'{side}_{limb_type}_1_ik'
            item = f'{side}_{limb_type}_ik_connected_null'
            set_limits(item, channel, limb_settings)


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


def get_dk_anim_path():
    import os
    from supa.tools.anim import dkAnim
    path = dkAnim.__file__
    print(path)
    dirname = os.path.dirname(path)
    print(f'dirname: {dirname}')
    mel_path = os.path.join(dirname, 'dkAnimErwin.mel')
    return mel_path.replace('\\', '/')


def import_dk_anim(file_path):
    LOGGER.info(f'importing dk anim data from file path: {file_path}...')
    import pymel.core as pm
    dk_anim_source_path = get_dk_anim_path()
    pm.mel.source(dk_anim_source_path)
    pm.mel.dkAnimErwin()  # run the interface to initialize global variables

    all_asset_controllers = pm.ls('*_anim', type='transform')
    pm.select(all_asset_controllers, r=True)

    explicit_node_path = False
    maya_path = file_path.replace('\\', '/')
    pm.mel.dk_animRead_progress(maya_path, explicit_node_path)
    LOGGER.info(f'dkAnim data imported.')


def patch_eyes():
    for side in 'lr':
        eye_anim = pm.PyNode(f'{side}_eye_1_anim')
        facial_eye_anim_grp = f'facial:{side}_eye_anim_grp'
        pm.parentConstraint(eye_anim, facial_eye_anim_grp, mo=True)
        pm.scaleConstraint(eye_anim, facial_eye_anim_grp, mo=True)
        xform_attrs = list(XFORM_ATTRIBUTES)
        lock_attributes([f'{eye_anim}.{a}' for a in xform_attrs], lock=True)
        eye_anim.visibility.set(lock=False)
        eye_anim.visibility.set(False, lock=True)

def auto_animate():
    directory_path = os.path.join('M:', os.path.sep, 'KABARET_PROJECTS', 'JOBS',
                             'ASSETS', 'CHARS', 'generic', 'sources', 'Rig',
                             'calisthenics')
    file_path = get_latest_file_path_from_directory(directory_path,
                                                    FilExtension.DKANIM)
    import_dk_anim(file_path)



def patch_generic(namespace='facial:'):

    LOGGER.info('Running patch_generic...')
    constrain_facial(namespace=namespace)
    patch_jaw()
    # patch_teeth()
    # patch_spine()
    # connect_female_attr()
    unlock_rig_root_grp()
    unlock_lineup_size()
    patch_dvs()
    # limit_ik_limbs()
    patch_eyes()
    auto_animate()
    LOGGER.info('patch_generic done.')


class JobsTags:
    ADULT = 'adult'
    MUSTACHE = 'mustache'
    HEELS = 'heels'
    WOMAN_LIPS = 'woman_lips'


def delete_limb():
    maya_limb_model_manager = MayaLimbModelManager()
    mustache_limbs = maya_limb_model_manager.filter_limbs(JobsTags.MUSTACHE,
                                                          side=None,
                                                          increment=None,
                                                          namespace=None)
    for limb in mustache_limbs:
        limb.delete()


def get_removable_parts_dict(tags):
    removable_parts_dict = {}

    if JobsTags.MUSTACHE in tags:
        LOGGER.info(f'Current asset is tagged to wear a mustache hence mustache'
                    f' controllers will be kept.')
        LOGGER.error('Please implement mustache patch.')
        mustache_parts = removable_parts_dict.pop(JobsTags.MUSTACHE)
        print_list(mustache_parts, 'Keeping mustache_parts')

    return removable_parts_dict

def heels_patch(namespace='generic02_id1:', sides='lr',
                core_name=f'foot_ik_null',
                attr_name='roll_offset', offset=20):
    """Apply roll offset to the foot ik nulls in order to lift the heels at
    a proper height for high heels shoes."""
    for side in sides:
        pm.PyNode(f'{namespace}{side}_{core_name}.{attr_name}').set(offset)


def woman_lips_patch(namespace='generic02_id1:', core_name=f'gender_ctrl',
                attr_name='female'):
    """Apply roll offset to the foot ik nulls in order to lift the heels at
        a proper height for high heels shoes."""
    pm.PyNode(f'{namespace}{core_name}.{attr_name}').set(True)


def patch_character(tags):
    if JobsTags.ADULT in tags:
        LOGGER.info(f'Current asset is tagged as an adult and will be '
                    f'upscale to: {ADULT_SIZE}.)')
        set_lineup_size(ADULT_SIZE)

    removable_parts = get_removable_parts_dict(tags)

    if JobsTags.HEELS in tags:
        heels_patch()

    if JobsTags.WOMAN_LIPS in tags:
        woman_lips_patch()

    lock_lineup_size()
    lock_rig()


LOGGER.info(f'__name__ : {__name__}')
if pymonk_view_controller and __name__ == pymonk_view_controller.__name__:
    LOGGER.info('__name__ == pymonk_view_controller.__name__')
    LOGGER.info('Executing run function...')
    LOGGER.info(f'patch_generic: {patch_generic}')
    LOGGER.info(f'constrain_facial: {constrain_facial}')
    LOGGER.info(f'patch_jaw: {patch_jaw}')
    patch_generic()
