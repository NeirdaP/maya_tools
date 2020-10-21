from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class Ribbon(AMTool):
    """
    <p>
    <h3>Ribbon</h3>
    <br>
    <b><i>
    Create a ribbon using python script (Not fully implemented yet)
    </i></b>
    </p>
    """
    def __init__(self, toolbox):
        super(Ribbon, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "ribbon"

    def color(self):
        # return 0, 220, 240
        return self.get_color('gray')
        # return 128, 128, 128

    def run(self, session, environment, context_oid):
        super(Ribbon, self).run(session, environment, context_oid)
        from smks_core.rigging import ribbon
        new_ribbon = ribbon.Ribbon()
        new_ribbon.create()


Ribbon(get_toolbox_for(__file__))
