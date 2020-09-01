from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


class UnguideItems(AMTool):
    """<p><h3>Select destination items and a source item last.</h3></p><br>"""
    def __init__(self, toolbox):
        super(UnguideItems, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "unguide_items"

    def color(self):
        return 240, 100, 100

    def run(self, session, environment, context_oid):
        super(UnguideItems, self).run(session, environment, context_oid)
        from smks_core.utils.maya import selection
        from smks_core.rigging import guides
        print 'Unguiding items...'

        guides.unguide_items(selection.get_selected_transforms())


UnguideItems(get_toolbox_for(__file__))
