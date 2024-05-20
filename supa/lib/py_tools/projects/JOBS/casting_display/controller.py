import pymel.core as pm

from smks_core.pipe.kabaret.burrow.assets import (
    get_assets_from_burrow_production_tracker_client,
    get_asset_casting_from_burrow_production_tracker_client)
from supa.lib.py_tools.qt.widgets.message_widget import MessageWidget

RIG_COMPOUND_GRP_NAME = 'rig_compound_grp'


class CastingDisplay(object):
    def __init__(self, view=None, asset_name=None):
        super().__init__()
        self._view = view
        self.rig_compound_grp_name = RIG_COMPOUND_GRP_NAME
        self.rig_compound_grp = pm.PyNode(self.rig_compound_grp_name)
        self._valid_priorities = ('Camarade', 'Metier')
        if isinstance(asset_name, bool):
            self.set_all_compounds(asset_name)
        elif asset_name:
            self.display_asset_compounds(asset_name)
        self.message_widget = None

    @property
    def valid_priorities(self):
        return self._valid_priorities

    @property
    def view(self):
        return self._view

    @property
    def compound_grps(self):
        return self.rig_compound_grp.listRelatives(c=True, type='transform')

    @property
    def assets(self):
        return get_assets_from_burrow_production_tracker_client()

    @property
    def characters(self):
        return self._filter_assets_by_priority()

    def _filter_assets_by_priority(self):
        return [asset.get('name') for asset in self.assets
                if asset.get('data').get('priority') in self.valid_priorities]

    def set_all_compounds(self, state):
        for compound_grp in self.compound_grps:
            compound_grp.v.set(state)
        if state:
            self.display_message('all assets')
        else:
            self.display_message('no asset')

    def display_message(self, message):
        self.message_widget = MessageWidget(f'Now displaying {message}')
        self.message_widget.show()
        self.message_widget.center_message()

    def display_asset_compounds(self, asset_name):
        casting = get_asset_casting_from_burrow_production_tracker_client(
                    asset_name)
        for compound_grp in self.compound_grps:
            compound_grp.v.set(compound_grp in casting)
        self.display_message(asset_name)

    def run(self):
        self.view.set_controller(self)
        self.view.show()
