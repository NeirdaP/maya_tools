from pathlib import Path

from maya_tools.src.tools.abstract._utils import \
    retrieve_icon_name_from_script_path
from maya_tools.src.tools.abstract.run_mel_tool import RunMELTool
from smks_core.src.smks_utils.logging import LOGGER


class RunUserMELTool(RunMELTool):

    def __init__(self, script: Path):
        self._script_path = script
        super().__init__()

    @property
    def script_path(self) -> Path:
        return self._script_path

    @property
    def stem(self) -> str:
        return self.script_path.stem

    def title(self):
        return self.stem

    @property
    def icon_name(self) -> str:
        return self.stem

    def tooltip(self):
        return "<h3>%s</h3>" % self.title()

    def icon(self) -> Path:
        try:
            return retrieve_icon_name_from_script_path(self.script_path)
        except Exception as e:
            LOGGER.warning(str(e))
        return super().icon()

    def get_mel_file(self):
        return self.script_path

    def id(self):
        return self.script_path
