from maya_tools.src.tools.abstract.am_tool import AMTool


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
        return 'Bend & Stretch'

    @property
    def icon_name(self):
        return 'bend_dialog'

    def color(self):
        return self.ToolColor.YELLOW

    def run(self):
        super().run()
        from maya_tools.src.lib.py_tools.features.bend_and_stretch.facade import (
            BendAndStretchFacade)
        self.facade = BendAndStretchFacade()
        self.facade.run()
