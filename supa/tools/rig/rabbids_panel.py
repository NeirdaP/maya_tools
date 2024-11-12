"""fix_skin Module."""

from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class RabbidsPanel(AMTool):
    """
    <p>
    <h3>Ubisoft Autorig</h3>
    <br>
    <b><i>
    Ubisoft Setup Multy Asset Builder
    </i></b>
    </p>
    """

    def __init__(self, toolbox):
        """Constructor."""
        super(RabbidsPanel, self).__init__(toolbox)
        self.model = None

    def title(self):
        """Tool Title."""
        return 'Rabbids'

    def icon(self):
        """Tool Icon."""
        return "rabbids"

    def color(self):
        """Label Color."""
        return self.get_color('yellow')
        # return 240, 220, 0

    def run(self, session, environment, context_oid):
        """Run Tool."""
        # from supa.lib.py_tools.features.pymonk import models, controller
        # initialize_model = True
        # if not self.models or initialize_model:
        #     self.models = models.Model()
        # new_controller = controller.Controller(self.models)
        # new_controller.fire_view()

        # os.environ['UAS_SCRIPTS_ROOT']=r'd:\dev\__UAS_GIT\auto_rig_for_supa\python-libs'
        # from uas import autorig
        import os
        import site
        from supa.third_party import rabbids_autorig
        path = os.path.split(rabbids_autorig.__file__)[0]
        path = os.path.join(path, 'python-libs')
        print(path)
        os.environ['UAS_SCRIPTS_ROOT'] = path
        site.addsitedir(path)
        print(os.environ['UAS_SCRIPTS_ROOT'])

        from uas import autorig
        from uas.maya.common import get_maya_main_window
        # reload(autorig)
        w = autorig.USMAB_UI(
            project='llc', app='maya', parent=get_maya_main_window())
        w.show()


RabbidsPanel(get_toolbox_for(__file__))
