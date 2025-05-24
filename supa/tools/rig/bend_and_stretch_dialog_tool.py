from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class BendAndStretchDialogTool(AMTool):
    """
    <p>
    <h3>Bend & Stretch</h3>
    <br>
    <b><i>
    Add a Bend and Stretch system on selected base and tip joints with any
    given split joints amount.
    </i></b>
    </p>
    """
    facade = None

    def title(self):
        return 'Bend & Strech'

    def icon(self):
        from supa.lib.py_tools.features.bend_and_stretch._view import (
            BendAndStretchMayaWidget)
        return BendAndStretchMayaWidget.icon_name

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super().run(session, environment, context_oid)
        from supa.lib.py_tools.features.bend_and_stretch.facade import \
            BendAndStretchFacade
        self.facade = BendAndStretchFacade()
        self.facade.run()


BendAndStretchDialogTool(get_toolbox_for(__file__))
