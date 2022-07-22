#  -  IMPORTS  -  #
from __future__ import print_function
from supa.tools import Tool, get_toolbox_for
#  -  IMPORTS  -  #


class Checks(Tool):
    def __init__(self, toolbox):
        super(Checks, self).__init__(toolbox)
        self.view = None

    def title(self):
        return "Checks"

    def color(self):
        return 166, 83, 0

    def icon(self):
        return "checks"

    def run(self, session, environment, context_oid):
        """

        :param session:
        :type session:
        :param environment:
        :type environment:
        :param context_oid:
        :type context_oid:
        :return:
        :rtype:
        """

        # from kabaret.app import resources

        # import imp
        #
        # imp.reload(flow)
        # imp.reload(gui)

        from supa.lib.py_tools.features.sanity_check import Controller
        controller = Controller()
        self.view = controller.show_view()


##################################################################


Checks(get_toolbox_for(__file__))
