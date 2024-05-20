from smks_core.logging import LOGGER
from supa.lib.py_tools.projects.JOBS.patches.generic import patch_generic

PROJECT_PATCHES = {'JOBS': {'generic02': patch_generic},
                   '': {}}


def get_asset_patch_function(project, asset):
    LOGGER.info('Getting asset_patch_function...')
    LOGGER.info(f'project: {project}')
    LOGGER.info(f'asset: {asset}')
    asset_patches = PROJECT_PATCHES.get(project, {})
    return asset_patches.get(asset)
