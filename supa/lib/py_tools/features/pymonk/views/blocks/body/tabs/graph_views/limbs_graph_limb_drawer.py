from smks_core.src.logging import LOGGER

from supa.lib.py_tools.features.pymonk.views.blocks.body.tabs.graph_views import \
    _AbstractLimbDrawer


class LimbsGraphLimbDrawer(_AbstractLimbDrawer):
    def __init__(self, *args, **kwargs):
        super(LimbsGraphLimbDrawer, self).__init__(*args, **kwargs)

    def draw(self):
        LOGGER.info('Drawing...')
        