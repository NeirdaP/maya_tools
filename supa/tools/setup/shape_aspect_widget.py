"""Actorize Tool."""
from supa.tools import get_toolbox_for
from supa.tools.lib.mel_tools.am.am_tool import AMTool


class ShapeAspectWidget(AMTool):
    """
    Shape Aspect Widget.

    <p><h3>Resize selected item's shape and adjust its Display Settings.</h3>
    </p><br>.
    """

    def __init__(self, toolbox):
        """Initialize constructor."""
        super(ShapeAspectWidget, self).__init__(toolbox)
        self.model = None
        self.ui = None

    def title(self):
        """Define title."""
        return self.__class__.__name__

    def icon(self):
        """Define icon."""
        return "display"

    def color(self):
        """Define color."""
        return 240, 220, 0

    def run(self, session, environment, context_oid):
        """Run tool."""
        super(ShapeAspectWidget, self).run(session, environment, context_oid)
        from supa.tools.lib.py_tools.ui import shape_aspect_widget

        if not self.model:
            self.model = shape_aspect_widget.ShapeAspectModel()
        self.ui = shape_aspect_widget.ShapeAspectWidget(self.model)
        self.ui.show()


ShapeAspectWidget(get_toolbox_for(__file__))
