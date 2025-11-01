# Standard Libraries
from pathlib import Path

# Core - Resources
from smks_core.src.resources import (get_icon_path_from_name,
                                     MissingResourceError)


class Tool:
    _icon_name = ''

    class ToolColor:
        YELLOW = (240, 220, 0)
        GREEN = (100, 240, 100)
        RED = (240, 100, 100)
        BLUE = (0, 220, 255)
        ORANGE = (255, 150, 0)
        VIOLET = (148, 66, 191)
        GREY = (128, 128, 128)
        TEAL = (60, 255, 255)

    # def __init__(self, toolbox):
    #     toolbox.register_tool(self)

    @property
    def icon_name(self) -> str:
        return self._icon_name

    @property
    def default_icon_name(self) -> str:
        return 'tool'

    def id(self):
        return self.__class__.__name__

    def tooltip(self):
        return self.__class__.__doc__ or f'<h3>{self.__class__.__name__}</h3>'

    def title(self) -> str:
        return self.__class__.__name__

    def icon(self) -> Path:
        try:
            return Path(get_icon_path_from_name(self.icon_name))
        except MissingResourceError as e:
            print(f'Warning: {e}')
        return  Path(get_icon_path_from_name(self.default_icon_name))

    def color(self) -> tuple[int, int, int]:
        raise NotImplementedError(f'Please define a color for {self}.')

    def run(self):
        raise NotImplementedError('Please define a run method.')

    def run_sync(self) -> bool:
        self.run()
        return True

    def __repr__(self):
        return f'{self.__class__.__name__}()'
