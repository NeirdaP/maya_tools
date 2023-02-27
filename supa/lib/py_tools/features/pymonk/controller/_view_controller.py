from smks_core.logging import LOGGER
from smks_core.utils.maya.uvs import get_valid_source_shape, \
    get_valid_dest_shape
from supa.lib.py_tools.qt import smart_dialogs
from supa.lib.py_tools.features.pymonk.view.dialogs import NameInputDialog
from smks_core.utils.maya.exceptions import TooManyShapesError


class ViewController(object):
    """
    Holds every attribute, method and property relative to the view
    """

    COLOR_DICT = {
        'orange': (230, 100, 0),
        'green': (0, 230, 100),
        'blue': (0, 100, 230),
    }

    def __init__(self, model, view):
        super(ViewController, self).__init__(model, view)
        self._view = view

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
            asset_name = name_dialog.textValue()
            return asset_name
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

    def get_limb_loc_from_node(self, node):
        return self.view.get_pymel_limb_from_node(node)

    # Eye methods
    def get_source_shape(self, source_msh):
        """
        :return: source shape for UV transfert
        :rtype: nt.Mesh
        """
        try:
            source_shape = get_valid_source_shape(source_msh)
        except TooManyShapesError as e:
            self._choice_dialog = smart_dialogs.ChoiceDialog(
                message=e.message, items=e.shapes)
            if self._choice_dialog.exec_():
                source_shape = self._choice_dialog.user_choice
                LOGGER.info('source_shape: {}'.format(source_shape))
        LOGGER.info('Returning source_shape: {} ({})'.format(
            source_shape, type(source_shape)))
        if not source_shape:
            raise RuntimeError(
                'Unable to get any source_shape from source_msh {}'.format(
                    source_msh))
        return source_shape

    def get_destination_shapes(self, dest_meshes):
        destination_shapes = []
        for dest_msh in dest_meshes:
            try:
                destination_shape = get_valid_dest_shape(dest_msh)
                destination_shapes.append(destination_shape)
            except TooManyShapesError as e:
                self._choice_dialog = smart_dialogs.ChoiceDialog(
                    message=e.message, items=e.shapes)
                if self._choice_dialog.exec_():
                    destination_shape = self._choice_dialog.user_choice
                    LOGGER.info('destination_shape: {}'.format(
                        destination_shape))
                    destination_shapes.append(destination_shape)

        LOGGER.info('Returning destination_shapes: {} ({})'.format(
            destination_shapes, type(destination_shapes)))
        if not destination_shapes:
            raise RuntimeError(
                'Unable to get any destination_shape from dest_msh {}'.format(
                    dest_msh))
        return destination_shapes
