import os

from pymel import core as pm

from smks_core.logging import LOGGER, get_
from smks_core.maya.attributes.attribute_types import XFORM_ATTRIBUTES
from smks_core.maya.attributes.lock import lock_attributes
from smks_core.maya.attributes.set import set_default_value
from smks_core.maya.xforms import set_limits
from smks_core.pipe.config import FilExtension
from smks_core.pipe.file_paths import get_latest_file_path_from_directory

from supa.lib.py_tools.projects.JOBS.patches.shared import unlock_lineup_size

try:
    from supa.lib.py_tools.features.pymonk.controller import (
        pymonk_view_controller)
except Exception as e:
    LOGGER.error(str(e))
    pymonk_view_controller = None


def constrain_facial(namespace=''):
    LOGGER.info('running constrain_facial...')
    args = ('head_1_anim', f'{namespace}facial_anim_grp')
    kwargs = {'mo': True}
    pm.parentConstraint(*args, **kwargs)
    pm.scaleConstraint(*args, **kwargs)


def patch_jaw():
    LOGGER.info('Running patch_jaw...')
    nulls = pm.ls('tongue_1_null', 'lowerteeth_1_null')
    LOGGER.info(f'nulls: {nulls}')
    rivets = pm.ls('jaw_rivet')
    LOGGER.info(f'rivets: {rivets}')
    assert len(nulls) == 2, f'Expected 2 nulls, got: {nulls}.'
    assert len(rivets) == 1, f'Expected exactly 1 rivet, got: {rivets}.'
    rivet = rivets[0]
    for null in nulls:
        LOGGER.info(f'parentConstraining: {rivet} -> {null}')
        pm.parentConstraint(rivet, null, mo=True)

def patch_upper_teeth():
    LOGGER.info('Running patch_upper_teeth...')
    nulls = pm.ls('upperteeth_1_null')
    LOGGER.info(f'nulls: {nulls}')
    rivets = pm.ls('upperteeth_rivet')
    LOGGER.info(f'rivets: {rivets}')
    assert len(nulls) == 1, f'Expected exactly 1 null, got: {nulls}.'
    assert len(rivets) == 1, f'Expected exactly 1 rivet, got: {rivets}.'
    null = nulls[0]
    rivet = rivets[0]
    LOGGER.info(f'parentConstraining: {rivet} -> {null}')
    pm.parentConstraint(rivet, null, mo=True)


def unlock_rig_root_grp():
    pm.lockNode('rig_root_grp', l=False)


def auto_animate():
    directory_path = os.path.join('M:', os.path.sep, 'KABARET_PROJECTS',
                                  'JOBS', 'ASSETS', 'CHARS', 'generic02',
                                  'sources', 'Rig', 'calisthenics')
    file_path = get_latest_file_path_from_directory(directory_path,
                                                    FilExtension.DKANIM)
    LOGGER.info(f'file_path: {file_path}')
    import_dk_anim(file_path)


def set_enum_dv(full_attr: str, search: str):
    """
    Look for search in given enum values and set it as the default value.
    Args:
        full_attr:
        search:

    Returns:
        Newly set default value.

    Raises:
        AssertionError: if the search str can be found in more than one
        of the enum values.

    """
    attr = pm.PyNode(full_attr)
    LOGGER.info(f'attr: {attr}')
    enum = pm.getEnums(attr)
    valid_keys = [key for key in enum.keys() if search in key.lower()]
    assert len(valid_keys) == 1, ('Expected exactly one valid key, '
                                  f'got: {valid_keys}')
    valid_key = valid_keys[0]
    LOGGER.info(f'{get_(1)}valid_key: {valid_key}')
    attr.set(valid_key)
    dv = enum.get(valid_key)
    LOGGER.info(f'{get_(1)}dv: {dv}')
    set_default_value(attr, dv)
    LOGGER.info('')
    return dv


def patch_dvs():
    dv_dict = {'hand_ik': 'traj',
               'arm_pv': 'cog',
                'leg_pv': 'cog',
               'foot_ik': 'cog'}
    LOGGER.info('Setting default_values...')
    for name, limb in dv_dict.items():
        LOGGER.info(f'- name: {name}, limb: {limb}')
        for side in 'lr':
            LOGGER.info(f'- side: {side}')
            set_enum_dv(f'{side}_{name}_anim.parent_leader', search=limb)


def limit_ik_limbs():
    settings = (('hand_clavicle', 'r', ((), (0, 0), (0, 0))),
                # ('hip', 'r', ((), (0, 0), ()))
                )
    for limb_type, channel, limb_settings in settings:
        for side in 'lr':
            # item = f'{side}_{limb_type}_1_ik'
            item = f'{side}_{limb_type}_ik_connected_null'
            set_limits(item, channel, limb_settings)


def patch_eyes():
    for side in 'lr':
        eye_anim = pm.PyNode(f'{side}_eye_1_anim')
        facial_eye_anim_grp = f'facial:{side}_eye_anim_grp'

        # duplicate = pm.duplicate(eye_anim, po=True)[0]
        # pm.parentConstraint(duplicate, facial_eye_anim_grp, mo=True)
        # pm.scaleConstraint(duplicate, facial_eye_anim_grp, mo=True)

        pm.parent(facial_eye_anim_grp, eye_anim)

        xform_attrs = list(XFORM_ATTRIBUTES)
        lock_attributes([f'{eye_anim}.{a}' for a in xform_attrs], lock=True)

        # lock_attributes([f'{duplicate}.{a}' for a in xform_attrs], lock=True)

        for shape in eye_anim.getShapes():
            # eye_anim.visibility.set(lock=False)
            shape.visibility.set(False)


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


def get_dk_anim_path():
    import os
    from supa.tools.anim import dkAnim
    path = dkAnim.__file__
    print(path)
    dirname = os.path.dirname(path)
    print(f'dirname: {dirname}')
    mel_path = os.path.join(dirname, 'dkAnimErwin.mel')
    return mel_path.replace('\\', '/')


def patch_generic(namespace='facial:'):
    LOGGER.info('Running patch_generic...')
    constrain_facial(namespace=namespace)
    patch_jaw()
    patch_upper_teeth()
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


LOGGER.info(f'__name__ : {__name__}')
if pymonk_view_controller and __name__ == pymonk_view_controller.__name__:
    LOGGER.info('__name__ == pymonk_view_controller.__name__')
    LOGGER.info('Executing run function...')
    LOGGER.info(f'patch_generic: {patch_generic}')
    patch_generic()
