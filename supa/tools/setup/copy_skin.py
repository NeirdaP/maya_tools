from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class CopySkin(AMTool):
    """
    <p>
    <h3>Copy Skin</h3>
    <br>
    <b><i>
    Select destination items and then a source skinned item last.
    </b></i>
    </p>
    """
    def __init__(self, toolbox):
        super(CopySkin, self).__init__(toolbox)

    @property
    def selected_items(self):
        from smks_core.utils.maya import selection
        selected_items = selection.get_selected_items()
        if not selected_items:
            raise RuntimeError(
                'Select destination item(s) and then a source skinned item '
                'last.')
        return selected_items

    @property
    def source_geo(self):
        return self.selected_items[-1]

    @property
    def destination_geometries(self):
        return self.selected_items[:-1]

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "copy_skin"

    def color(self):
        return self.get_color('yellow')
        # return 0, 220, 240

    def run(self, session, environment, context_oid):
        super(CopySkin, self).run(session, environment, context_oid)

        from smks_core.rigging import skinning
        print 'Copying skin...'

        for destination_geo in self.destination_geometries:
            skinning.copy_skin(
                source_geo=self.source_geo, destination_geo=destination_geo)


CopySkin(get_toolbox_for(__file__))
