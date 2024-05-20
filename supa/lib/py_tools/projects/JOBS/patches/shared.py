import traceback

from pymel import core as pm

from smks_core.logging import LOGGER
from smks_core.maya.rigging.blendshape_tools import add_input_blendshape

from supa.lib.py_tools.projects.JOBS.patches.config import LINEUP_SIZE_ATTR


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
