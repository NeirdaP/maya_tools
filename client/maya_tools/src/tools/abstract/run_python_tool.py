from pathlib import Path

from maya_tools.src.tools.abstract.tool import Tool
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.resources import get_icon_path_from_name


class RunPythonTool(Tool):

    def __init__(self):
        super().__init__()
        self.python_command = ''
        self.module = None

    def get_python_file(self):
        raise NotImplementedError()

    @property
    def icon_name(self):
        return 'python'

    def icon(self) -> Path:
        LOGGER.info('Returning default icon: \'python\'...')
        return Path(get_icon_path_from_name('python'))

    def run(self):
        import sys
        import os
        import importlib

        python_file = self.get_python_file()
        module_dir, module_name = os.path.split(python_file)

        if module_dir not in sys.path:
            sys.path.append(module_dir)
        module = os.path.splitext(module_name)[0]

        if module in sys.modules:
            del sys.modules[module]

        self.module = importlib.import_module(module)
        for attribute in dir(module):
            if attribute == 'run':
                self.module.run()
                return self.module
            if attribute == 'main':
                self.module.main(session, environment, context_oid)
                return self.module

        return self.module
