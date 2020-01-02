"""Copy Cv Position Module."""
from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


class CopyCvPosition(AMTool):
    """Copy Cv Position."""

    def __init__(self, toolbox):
        """Constructor."""
        super(CopyCvPosition, self).__init__(toolbox)

    def title(self):
        return self.__class__.__name__

    def icon(self):
        return "copy_cv_position"

    def color(self):
        return 240, 220, 0

    def run(self, session, environment, context_oid):
        super(CopyCvPosition, self).run(session, environment, context_oid)
        import logging
        from supa.tools.lib.py_tools.rigging import curve_tools
        from supa.tools.lib.py_tools.maya import selection
        reload(curve_tools)
        reload(selection)

        # selection.track_select_order()
        selected_curves = selection.get_selected_items_of_type(
            'nurbsCurve', orderedSelection=True)
        logger.info('selected_curves: {}'.format(selected_curves))

        curve_tools.copy_cv_position(selected_curves)

        print "Done"


CopyCvPosition(get_toolbox_for(__file__))
