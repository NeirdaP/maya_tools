from ..view import View
from supa.lib.py_tools.features.pymonk.view.dialogs import NameInputDialog
from ..view.dialogs import ConfirmDialog
from smks_core.logging import LOGGER


class ViewController(object):
    """
    Holds every attribute, method and property relative to the view
    """

    COLOR_DICT = {
        'orange': (230, 100, 0),
        'green': (0, 230, 100),
        'blue': (0, 100, 230),
    }

    def __init__(self):
        super(ViewController, self).__init__()
        self._view = None

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    #
    @property
    def view(self):
        return self._view

    def show_view(self):
        self.view.show()

    def get_char_name(self, asset=''):
        """
        Run an InputDialog to ask the User to type a name

        :param asset: asset_name
        :type asset: string or unicode, optional
        :return: char name
        :rtype: str
        """
        name_dialog = NameInputDialog(name=asset, parent=self.view)
        if name_dialog.exec_():
            char_name = name_dialog.textValue()
            return char_name
        else:
            raise NameError('Unable to get character name.')

    def update_character_label(self):
        """
        Ask the view to trigger chars_combo_box update
        """
        self.view.update_character_label()

    def set_current_limbs(self, limb_locs):
        """
        Ask the view to trigger set_current_limbs
        :param limb_locs: limb_loc instance
        :type limb_locs: LimbLoc
        """
        self.view.set_current_limbs(
            limb_locs, self.get_current_limbs_dict(limb_locs))

    @property
    def hovered_limbs(self):
        return self.view.hovered_limbs

    def get_limb_loc_from_node(self, node):
        return self.view.get_limb_loc_from_node(node)
