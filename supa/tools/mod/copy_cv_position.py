"""Copy Cv Position Module."""
from supa.tools import get_toolbox_for
from supa.tools.am_tool import AMTool


class CopyCvPosition(AMTool):
    """
    <p>
    <h3>Copy Cv Position</h3>
    <br>
    <b><i>
    Copy Local CVs positions from one curve to another
    </b></i>
    </p>
    """

    def __init__(self, toolbox):
        """Constructor."""
        super(CopyCvPosition, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "copy_cv_position"

    def color(self):
        return self.get_color('yellow')

    def run(self, session, environment, context_oid):
        super(CopyCvPosition, self).run(session, environment, context_oid)
        from smks_core.rigging import curve_tools
        from smks_core.utils.maya import selection

        # selection.track_select_order()
        # logger.info('selected_curves: {}'.format(selected_curves))

        curve_tools.copy_cv_position(
            selection.get_selected_items_of_type(
                'nurbsCurve'))#, orderedSelection=True))

        print("Done")


CopyCvPosition(get_toolbox_for(__file__))
