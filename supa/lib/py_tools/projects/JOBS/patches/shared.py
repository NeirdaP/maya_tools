import traceback

from maya import cmds
from pymel import core as pm
from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER
from smks_core.maya.rigging.blendshape_tools import add_input_blendshape
from smks_core.python.lists import plural

from supa.lib.py_tools.projects.JOBS.patches.config import (LINEUP_SIZE_ATTR,
                                                            WIRE_NAME)
from supa.lib.py_tools.qt.smart_dialogs import ConfirmDialog


def unlock_lineup_size():
    LOGGER.info('Unlocking lineup size...')
    pm.setAttr(f'{LINEUP_SIZE_ATTR}', lock=False)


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


def add_geometries_to_wire(geometries):
    plr = plural(geometries, plural_suffix='ies',
                             singular_suffix='y')
    label = f'geometr{plr}'
    dialog = ConfirmDialog(f'Do you want to add {len(geometries)} {label} to '
                           f'the {WIRE_NAME} deformer?')
    if dialog.exec_():
        for geometry in geometries:
            LOGGER.info(f'Adding geometry: {geometry} to wire: {WIRE_NAME}')
            if not isinstance(geometry, Transform):
                raise TypeError(f'Expected Transform, got: {geometry}')
            cmds.deformer(WIRE_NAME, edit=True, frontOfChain=True,
                          g=geometry.name())
