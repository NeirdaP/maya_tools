from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


class GuideItems(AMTool):
    """<p><h3>Select destination items and a source item last.</h3></p><br>"""
    def __init__(self, toolbox):
        super(GuideItems, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "guide_items"

    def color(self):
        return 100, 240, 100

    def run(self, session, environment, context_oid):
        super(GuideItems, self).run(session, environment, context_oid)
        from smks_core.utils.maya import selection
        from smks_core.rigging import guides
        print 'Guiding items...'

        guides.guide_items(selection.get_selected_transforms())


GuideItems(get_toolbox_for(__file__))
