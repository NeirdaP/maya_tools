from supa.tools import Tool, get_toolbox_for
# import sys


class WorldSpaceToolV2(Tool):

    def __init__(self, toolbox):
        super(WorldSpaceToolV2, self).__init__(toolbox)

    def title(self):
        return "WS_Tool_v2"

    def icon(self):
        return "worldspace"

    def color(self):
        return 255, 200, 255

    def run(self, session, environment, context_oid):
        # install_path = 'E:\\system\\profiles\\simonk\\Documents\\maya\\scripts'
        # package_id = 'WorldSpaceTools'

        # if not install_path in sys.path:
        #     sys.path.append(install_path)
        import supa.third_party.eblabs_hub.WorldSpaceTools.scripts.worldspace \
            as tool
        tool.window.load()


WorldSpaceToolV2(get_toolbox_for(__file__))
