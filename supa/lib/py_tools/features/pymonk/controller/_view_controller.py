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

    def get_asset_name(self, asset=''):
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

    def display_last_limb_info(self):
        """
        Update view info labels with last selected limb's information.
        """
        LOGGER.info('self.selected_limbs: {}'.format(self.selected_limbs))
        if not self.selected_limbs:
            LOGGER.info('Nothing selected')

        last_selected_limb = self.selected_limbs[-1]
        LOGGER.info('last_selected_limb: {}'.format(last_selected_limb))

        last_limb_dict = limbs_dict.get(last_limb)

        if last_limb:
            LOGGER.info("Querying last_limb '{}' color and name...".format(
                last_limb))
            color = self.get_limb_color(last_limb)
            limb_name = self.get_limb_name(last_limb)

        self.view.update_selected_node_parent_btn(limb_parent_name)
        self.view.update_last_selected_btn(limb_name, color)
        self.view.update_limb_attributes(last_limb_dict)

    @property
    def hovered_limbs(self):
        return self.view.hovered_limbs

    def get_limb_loc_from_node(self, node):
        return self.view.get_pymel_limb_from_node(node)
