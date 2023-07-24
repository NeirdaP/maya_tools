from smks_core.shared_controllers.maya_scene_controller import \
    MayaSceneController
from smks_core.utils.maya.uvs import SampleSpaceEnum, TRANSFER_UVS_LABELS
from smks_core.utils.python.properties import model_property

from smks_core.logging import LOGGER
from smks_core.utils.maya import exceptions
from smks_core.utils.maya import selection
from smks_core.utils.maya import shapes
from smks_core.utils.maya.uvs import get_valid_source_shape
from smks_core.utils.maya.uvs import get_valid_dest_shape
from smks_core.utils.maya.uvs import transfert_shape_uvs

from supa.lib.py_tools.qt import smart_dialogs
from supa.lib.py_tools.qt import decorators


class UvController(MayaSceneController):
    def __init__(self, model, view):
        super(UvController, self).__init__()
        self._view = view
        self._model = model
        self._choice_dialog = None

        self._initialize_model()
        self.track_select_order()

    sample_space = model_property('sample_space', None)
    uv_transfer_mode = model_property('uv_transfer_mode', None)
    delete_history = model_property('delete_history', None)
    re_lock = model_property('re_lock', None)

    @property
    def model(self):
        return self._model

    @property
    def view(self):
        return self._view

    @property
    def source_geometry(self):
        if not self.selected_deformables:
            raise RuntimeError('Unable to get source geometry from selection.'
                               '\nPlease select at least 2 mappable items.')
        return self.selected_deformables[0]

    @property
    def destination_geometries(self):
        if not self.selected_deformables:
            raise RuntimeError('Unable to get destination geometry from '
                               'selection.\nPlease select at least 2 mappable '
                               'items.')
        if len(self.selected_deformables) < 2:
            raise RuntimeError('Unable to get destination geometry from '
                               'selection.\nPlease select at least 2 mappable '
                               'items.')
        return self.selected_deformables[1:]

    def set_sample_space(self, index):
        if index == 2:
            raise ValueError(f'Invalid Sample Space {index}.')
        self.sample_space = index

    def set_transfer_uvs(self, index):
        self.uv_transfer_mode = index

    def _initialize_model(self):
        self.sample_space = 0
        self.uv_transfer_mode = 1
        self.delete_history = True
        self.re_lock = False

    def show_view(self):
        self.view.show()

    @decorators.notify_user
    def get_ghost_shapes(self):
        ghost_shapes = []
        for shape in self.selected_deformables:
            ghost_shapes += shapes.get_ghost_shapes(shape)
        selection.select_items(ghost_shapes)

    @decorators.notify_user
    def transfer_uvs(self):
        """
        Transfer UVs from first selected item to evey other selected item.
        """
        LOGGER.debug('transferring uvs...')
        LOGGER.debug(f'source_geometry: {self.source_geometry}')
        LOGGER.debug(f'destination_geometries: {self.destination_geometries}')
        LOGGER.debug(f'sample_space: {self.sample_space}')
        LOGGER.debug(f'transfer_uvs: {self.transfer_uvs}')
        LOGGER.debug(f'delete_history: {self.delete_history}')
        LOGGER.debug(f're-lock: {self.re_lock}')

        # uvs.check_source_shapes(self.source_geometry)
        # Get Source Shape
        try:
            source_shape = get_valid_source_shape(self.source_geometry)
        except exceptions.TooManyShapesError as e:
            self._choice_dialog = smart_dialogs.ChoiceDialog(message=str(e),
                                                             items=e.shapes)
            if self._choice_dialog.exec_():
                source_shape = self._choice_dialog.user_choice
                LOGGER.info(f'source_shape: {source_shape}')

        # Get Destination Shapes
        destination_shapes = []
        for dest_msh in self.destination_geometries:
            try:
                destination_shape = get_valid_dest_shape(dest_msh)
                destination_shapes.append(destination_shape)
            except exceptions.TooManyShapesError as e:
                self._choice_dialog = smart_dialogs.ChoiceDialog(message=str(e),
                                                                 items=e.shapes)
                if self._choice_dialog.exec_():
                    destination_shape = self._choice_dialog.user_choice
                    LOGGER.info(f'destination_shape: {destination_shape}')
                    destination_shapes.append(destination_shape)
                    # uvs.check_destination_shapes(dest_msh)
        for destination_shape in destination_shapes:
            transfert_shape_uvs(source_shape=source_shape,
                                destination_shape=destination_shape,
                                transfer_uvs=self.uv_transfer_mode,
                                sample_space=self.sample_space,
                                delete_history=self.delete_history,
                                relock=self.re_lock)

    @decorators.notify_user
    def _import_uvs(self):
        pass

    @decorators.notify_user
    def _export_uvs(self):
        pass
