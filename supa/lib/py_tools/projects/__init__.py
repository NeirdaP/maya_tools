from supa.lib.py_tools.projects.JOBS.char_patches import patch_generic

PROJECT_PATCHES = {'JOBS': {'generic02': patch_generic},
                   '': {}}

def get_asset_patch_function(project, asset):
    asset_patches = PROJECT_PATCHES.get(project, {})
    return asset_patches.get(asset)
