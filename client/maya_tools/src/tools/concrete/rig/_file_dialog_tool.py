from maya_tools.src.tools.abstract.am_tool import AMTool


class FileDialogTool(AMTool):
    """
    <p>
    <h3>File Dialog</h3>
    <br>
    <b><i>
    Open File Dialog.
    </b></i>
    </p>
    """
    _icon_name = "import"

    def title(self):
        return self.__class__.__name__

    def color(self):
        return self.ToolColor.YELLOW

    def run(self):
        super().run()
        from maya_tools.src.lib.py_tools.features.file_dialog.file_tool_facade\
            import FileToolFacade
        FileToolFacade().run()
