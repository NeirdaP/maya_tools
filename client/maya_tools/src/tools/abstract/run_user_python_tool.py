# Standard Libraries
import os
from pathlib import Path

# Core
from smks_core.src.smks_utils.logging import LOGGER

# Maya Tools
from maya_tools.src.tools.abstract._utils import (
    retrieve_icon_name_from_script_path)
from maya_tools.src.tools.abstract.run_python_tool import RunPythonTool


class RunUserPythonTool(RunPythonTool):

    def __init__(self, script: Path):
        self.script = script
        super().__init__()

    def title(self):
        title = os.path.splitext(os.path.basename(self.script))[0]
        return ' '.join([word.title() for word in title.split('_')])

    def color(self) -> tuple[int, int, int]:
        return self.ToolColor.YELLOW

    def tooltip(self):
        return "<h3>%s</h3>" % self.title()

    def icon(self) -> Path:
        try:
            return retrieve_icon_name_from_script_path(self.script)
        except Exception as e:
            LOGGER.warning(str(e))
        return super().icon()

    def get_python_file(self):
        return self.script

    def id(self):
        return self.script

    def __repr__(self):
        return f'{self.__class__.__name__}({self.script})'
