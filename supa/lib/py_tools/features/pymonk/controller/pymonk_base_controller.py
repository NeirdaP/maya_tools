import warnings
import pprint

from supa.lib.py_tools.features.pymonk.controller._abstract_pymonk_guides_controller import \
    _AbstractPymonkGuidesController
from supa.lib.py_tools.qt.exceptions import UserCancelledWarning

warnings.filterwarnings("ignore", category=UserCancelledWarning)


class PymonkBaseController(_AbstractPymonkGuidesController):
    """
    Class that
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/

    def print_guides_matrix_dict(self):
        """
        Print guides matrix dict
        """
        pprint.pprint(self.asset_controller.get_guides_matrix())

    def get_item_color(self, item):
        """
        Get the color name based on the shape's overrideColor of given item.
        :param item: Maya transform
        :type item: pm.nt.Transform, pm.nt.Joint
        :return: color name
        :rtype: str
        """
        return self.maya_controller.get_item_color(item)
