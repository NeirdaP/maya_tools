import os
from smks_core.logging import LOGGER
from supa.lib.py_tools.projects.JOBS.char_patches import (constrain_facial,
                                                          patch_jaw,
                                                          unlock_rig_root_grp,
                                                          unlock_lineup_size,
                                                          patch_dvs,
                                                          import_dk_anim, )


def run(namespace='facial:'):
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
    root_path = os.path.join('M:', os.path.sep, 'KABARET_PROJECTS', 'JOBS',
                             'USERS', 'simonk', 'generic', 'calisthenics')
    import_dk_anim(os.path.join(root_path, 'calisthenics05.dkAnim'))
    LOGGER.info('patch_generic done.')


if __name__ == "__main__":
    LOGGER.info('__name__ == "__main__"...')
    run()
