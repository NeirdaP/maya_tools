from supa.tools import Tool, get_toolbox_for
from supa.third_party import Biomes


class BiomesTool(Tool):

    def title(self):
        return "Biomes"

    def color(self):
        return 120, 255, 170

    def icon(self):
        return "biomes"

    def run(self, session, environment, context_oid):
        from importlib import reload
        from Biomes.biomes import biomes_for_maya
        reload(biomes_for_maya)
        biomes_for_maya.setup_environment()
        biomes_for_maya.reload_modules()
        biomes_for_maya.show_biomes_for_maya()


BiomesTool(get_toolbox_for(__file__))
