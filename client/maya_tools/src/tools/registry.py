import logging
import pprint
from typing import Tuple, List, Dict

from maya_tools.src.tools.abstract.tool import Tool
from maya_tools.src.tools.abstract.toolbox import Toolbox
from smks_core.src.logging.utils import get_


class ToolboxRegistry:
    _ORDER = ['common',
              'mod',
              'rig',
              'facial',
              'anim',
              'enviro',
              'surfacing',
              'lighting',
              'render',
              'dev']

    def __init__(self):
        self._tools = {}
        self._logger = logging.getLogger('maya_tools')

    @property
    def tools(self) -> Dict[str, List[Tool]]:
        return self._tools

    @property
    def logger(self) -> logging.Logger:
        return self._logger

    # region Public Method
    def add_toolbox(self, name, tools):
        self.tools[name] = [tool() for tool in tools]  # instantiate tool

    def get_toolbox(self, name: str):
        return self.tools.get(name) or self._create_toolbox(name)

    def get_tools(self):
        """Return a sorted list composed of (name, concrete.values) tuples."""
        # toolboxes = []
        # for toolbox in list(self.tools.values()):
        #     toolboxes.append((toolbox.name, list(toolbox.tools.values())))
        # result = [(key, value) for key, value in toolbox_dict.items()]
        tools = self.tools
        print('tools:')
        pprint.pprint(tools)
        return tools

    def get_tools_in_order(self) -> List[Tuple[str, Toolbox]]:
        def order_key(item):
            name, _ = item
            try:
                return self._ORDER.index(name.lower())
            except ValueError:
                return len(self._ORDER)

        result = sorted(self._tools.items(), key=order_key)
        print('result')
        pprint.pprint(result)
        return result

    def get_toolbox_for(self, file_path: str):
        import os
        self.logger.debug(f'Getting toolbox for file_path: {file_path}')

        if os.path.isdir(file_path):
            title = os.path.basename(file_path).title()
            self.logger.debug(f'{get_(1)}Returning title: {title}')
            return self.get_toolbox(title)

        title = os.path.basename(os.path.dirname(file_path)).title()
        self.logger.debug(f'{get_(1)}Returning title: {title}')
        return self.get_toolbox(title)

    def clear(self):  # useful for testing
        self.tools.clear()
    # endregion

    # region Private Methods
    def _create_toolbox(self, name: str):
        toolbox = Toolbox(name)
        self.tools[name] = toolbox
        return toolbox
    # endregion
