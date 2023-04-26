"""fix_skin Module."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class RefManager(AMTool):
    """
    <p><h3>Ref Manager</h3></p>

    Provides Tools to manage reference properties and easily switch assets.
    """

    def __init__(self, toolbox):
        """Constructor."""
        super(RefManager, self).__init__(toolbox)

    def title(self):
        """Tool Title."""
        return 'Ref Manager'

    def icon(self):
        """Tool Icon."""
        return "reference"

    def color(self):
        """Label Color."""
        return self.get_color('yellow')
        # return 255, 255, 0

    def run(self, session, environment, context_oid):
        """Run Tool."""
        super(RefManager, self).run(session, environment, context_oid)
        from supa.lib.py_tools.features.ref_manager import model, controller
        tmp_model = model.Model()
        tmp_controller = controller.Controller(tmp_model)
        tmp_controller.show()
        print("Done")


RefManager(get_toolbox_for(__file__))
