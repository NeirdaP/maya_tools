from pathlib import Path

from maya_tools.src.tools.abstract.tool import Tool
from smks_core.src.smks_utils.logging import LOGGER


class RunMELTool(Tool):
    _icon_name = 'mel'
    mel_commands = ''

    # def __init__(self):
    #     super().__init__(toolbox)
    #     self.mel_commands = ''

    def get_mel_file(self) -> Path:
        raise NotImplementedError()

    def get_mel_commands(self):
        """
        Deprecated method that doesn't rely on the Maya embedded 'source'
        function.
        """
        if not self.mel_commands:
            mel_file = self.get_mel_file()
            with open(mel_file) as fp:
                self.mel_commands = fp.read()
            LOGGER.info(f'Running mel_command: {mel_file}...')
        return self.mel_commands

    def source_mel_file(self):
        """
        Source mel file before running it
        Returns:
            None
        """
        import maya.mel as mel
        mel_file = self.get_mel_file()
        mel_file = mel_file.replace('\\', '/')
        LOGGER.info(f'Sourcing mel_file: {mel_file}...')
        mel.eval(f'source "{mel_file}";')

    def run(self):
        import maya.mel
        mel_command = self.get_mel_commands()
        LOGGER.info(f'Running mel_command: {mel_command}...')
        maya.mel.eval(mel_command)
