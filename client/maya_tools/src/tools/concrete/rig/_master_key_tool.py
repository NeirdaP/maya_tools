from maya_tools.src.tools.abstract.am_tool import AMTool


class MasterKeyTool(AMTool):
    """
    <p>
    <h3>Master Key</h3>
    <br>
    <b><i>
    Interface with concrete to help reveal locked rigs, references geometries,
    shape histories, etc...
    </i></b>
    </p>
    """
    _icon_name = 'key'
    facade = None

    def title(self):
        return 'Master Key Tool'

    def color(self):
        return self.ToolColor.YELLOW

    def run(self):
        super().run()
        from maya_tools.src.lib.py_tools.features.master_key.facade import (
            MasterKeyToolFacade)
        self.facade = MasterKeyToolFacade()
        self.facade.run()
