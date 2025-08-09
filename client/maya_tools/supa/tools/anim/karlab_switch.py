from maya_tools.supa.tools import get_toolbox_for
from maya_tools.supa.tools.am_tool import AMTool


class KarlabSwitch(AMTool):
    """"
    <p><h3>Karlab Ik-Fk Switch Dialog</h3></p>
    """
    def __init__(self, toolbox):
        super(KarlabSwitch, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "karlab"

    def color(self):
        return self.get_color('blue')

    def run(self, session, environment, context_oid):
        super(KarlabSwitch, self).run(session, environment, context_oid)
        from maya_tools.supa.third_party.karlab.klab_ikFkSwitch import ikFkSwitchUi
        # reload(iks)
        ikFkSwitchUi()

        print("Done")


KarlabSwitch(get_toolbox_for(__file__))
