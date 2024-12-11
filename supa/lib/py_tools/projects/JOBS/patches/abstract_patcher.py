import os
from abc import abstractmethod
from pathlib import Path

import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.logging.report import Report
from smks_core.maya.attributes.add import add_attr
from smks_core.maya.attributes.enums import MayaAttributeType
from smks_core.maya.attributes.lock import lock_attributes
from supa.lib.py_tools.projects.JOBS.decorators import try_report
from supa.lib.py_tools.projects.JOBS.patches.config import LINEUP_SIZE_ATTR


class AbstractPatcher(object):
    def __init__(self, asset_name: str, tags: list=None, logger=LOGGER):
        super().__init__()
        self.asset_name = asset_name
        self.tags = tags
        self.log = logger
        self.report = Report('Patch', item_type='item')

        self._hook_scripts_path = Path('M:', os.path.sep, 'KABARET_PROJECTS',
                                       'JOBS', 'COMMON_RESOURCES',
                                       'hook_scripts', 'VERSIONS')

    @property
    def hook_scripts_path(self):
        return self._hook_scripts_path

    @try_report
    def lock_rig(self):
        self.log.info('Locking Rig...')
        items_to_lock = pm.ls('*_null', '*_grp', '*_msh', r=True,
                              type='transform')
        if items_to_lock:
            self.log.info(f'Locking {len(items_to_lock)} nulls and '
                          f'{len(items_to_lock)} grps...')
            for transform in items_to_lock:
                self.log.info(f'Locking {transform}\'s attrs...')
                attrs = []
                for channel in 'trs':
                    for axis in 'xyz':
                        attrs.append(f'{transform}.{channel}{axis}')
                for attr in attrs:
                    try:
                        # print(f'Locking attr: {attr}...')
                        lock_attributes((attr, ), lock=True)
                    except RuntimeError as e:
                        self.log.error(f'{e}')

    @try_report
    def lock_lineup_size(self):
        """Lock the position_anim.lineup_size attribute."""
        self.log.info('Locking lineup size...')
        lineup_attrs = pm.ls(f'{LINEUP_SIZE_ATTR}', r=True)
        assert len(lineup_attrs) == 1, ('Expected only one lineup attribute, '
                                        f'got: {lineup_attrs}.')
        lineup_attrs[0].set(lock=True)

    def apply_patch_stamp(self):
        self.log.info('Applying patch stamp...')
        item = '|rig_root_grp'
        attr_name = 'patch_stamp'
        attr = add_attr(item, MayaAttributeType.STRING, attr_name)
        attr.set(f'Successfully applied {self.__class__.__name__}')

    @abstractmethod
    def run(self):
        self.lock_lineup_size()

        self.lock_rig()

        self.report.print_final_report()

        self.apply_patch_stamp()
