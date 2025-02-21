import supa.lib.py_tools.qt.dialogs.choice_dialog
from smks_core.src.logging import LOGGER

from smks_core.src.maya.nodes.shapes.uvs import get_valid_source_shape
from smks_core.src.maya.nodes.shapes.uvs import get_valid_dest_shape
from smks_core.src.exceptions import TooManyShapesError

from supa.lib.py_tools.features.pymonk.view.dialogs.name_input_dialog import (
    NameInputDialog)

from supa.lib.py_tools.abstract_mvc_package.controllers.maya_mvc_controller\
    import MayaMVCController


class ViewController(MayaMVCController):
    """
    Holds every attribute, method and property relative to the Pymonk view
    """

    COLOR_DICT = {'orange': (230, 100, 0),
                  'green': (0, 230, 100),
                  'blue': (0, 100, 230)}

    def __init__(self, view):
        super().__init__(view=view)

    def show_view(self, *args, **kwargs):
        self.view.show(*args, **kwargs)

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

    def get_limb_label_from_user(self, prefilled: str=None) -> str:
        """
        Run an InputDialog to ask the User to type a custom limb label
        Args:
            prefilled: optional prefilled type name

        Returns:
            User defined label str.
        """
        if prefilled is None:
            prefilled = ''
        name_dialog = NameInputDialog(name=prefilled, parent=self.view)
        if name_dialog.exec_():
            custom_limb_type = name_dialog.textValue()
            return custom_limb_type
        else:
            raise NameError('Unable to get custom limb type.')

    def get_limb_loc_from_node(self, node):
        return self.view.get_limb_model_from_node(node)

    # Eye methods
    def get_source_shape(self, source_msh):
        """
        :return: source shape for UV transfert
        :rtype: nt.Mesh
        """
        try:
            source_shape = get_valid_source_shape(source_msh)
        except TooManyShapesError as e:
            self._choice_dialog = supa.lib.py_tools.qt.dialogs.choice_dialog.ChoiceDialog(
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
                self._choice_dialog = supa.lib.py_tools.qt.dialogs.choice_dialog.ChoiceDialog(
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
