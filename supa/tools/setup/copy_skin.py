from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


class CopySkin(AMTool):
    """<p><h3>Select destination items and a source item last.</h3></p><br>"""
    def __init__(self, toolbox):
        super(CopySkin, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "copy_skin"

    def color(self):
        return 0, 220, 240

    def run(self, session, environment, context_oid):
        super(CopySkin, self).run(session, environment, context_oid)
        from supa.tools.lib.py_tools.maya import selection
        from supa.tools.lib.py_tools.rigging import skin_tools
        reload(selection)
        reload(skin_tools)
        print 'Copying skin...'

        selected_items = selection.get_selected_items()
        destination_geometries = selected_items[:-1]
        source_geo = selected_items[-1]

        for destination_geo in destination_geometries:
            skin_tools.copy_skin(
                source_geo=source_geo, destination_geo=destination_geo)


CopySkin(get_toolbox_for(__file__))
