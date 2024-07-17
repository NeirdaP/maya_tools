from supa.lib.py_tools.projects.JOBS.patches.abstract_patcher import (
    AbstractPatcher)


class PropPatcher(AbstractPatcher):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def run(self):
        if 'shopping' in self.tags:
            self.log.info(f'{self.asset_name} is tagged as a shopping prop '
                          f'and will not be patched.')
            return
        self.lock_lineup_size()

        self.lock_rig()

        self.report.print_final_report()


