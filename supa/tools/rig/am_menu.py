import smks_core.tests.pipe.kabaret.burrow.kabaret_burrow_test
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class AMMenu(AMTool):
    '''
        <h3>AM_Menu</h3><br>
    '''
    def __init__(self, toolbox):
        super(AMMenu, self).__init__(toolbox)

    def title(self):
        return "AM Menu"

    def icon(self):
        return "am_menu"

    def color(self):
        return self.get_color('red')

    def run(self, session, environment, context_oid):
        # import imp

        super(AMMenu, self).run(session, environment, context_oid)
        import am.amBuildMenu
        # imp.reload(am.amBuildMenu)
        smks_core.tests.pipe.kabaret.burrow.kabaret_burrow_test.run()
        print("Done")


AMMenu(get_toolbox_for(__file__))
