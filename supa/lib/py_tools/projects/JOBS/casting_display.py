import pymel.core as pm

from smks_core.pipe.kabaret.burrow.assets import get_assets, get_asset_casting

RIG_COMPOUND_GRP_NAME = 'rig_compound_grp'


class CastingDisplay(object):
    def __init__(self, asset_name=None):
        super().__init__()
        self.rig_compound_grp_name = RIG_COMPOUND_GRP_NAME
        self.rig_compound_grp = pm.PyNode(self.rig_compound_grp_name)
        self._valid_priorities = ('Camarade', 'Metier')
        if isinstance(asset_name, bool):
            self.set_all_compounds(asset_name)
        elif asset_name:
            self.display_asset_compounds(asset_name)

    @property
    def valid_priorities(self):
        return self._valid_priorities

    @property
    def compound_grps(self):
        return self.rig_compound_grp.listRelatives(c=True, type='transform')


    @property
    def assets(self):
        return get_assets()

    @property
    def characters(self):
        return self._filter_assets_by_priority()

    def _filter_assets_by_priority(self):
        return [asset.get('name') for asset in self.assets
                if asset.get('data').get('priority') in self.valid_priorities]

    def set_all_compounds(self, state):
        for compound_grp in self.compound_grps:
            compound_grp.v.set(state)

    def display_asset_compounds(self, asset_name):
        casting = get_asset_casting(asset_name)
        for compound_grp in self.compound_grps:
            compound_grp.v.set(compound_grp in casting)
