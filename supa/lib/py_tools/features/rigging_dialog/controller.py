from smks_core.utils.python.properties import model_property
from supa.lib.py_tools.features.create_from_components import \
    CreateFromComponentsController
from smks_core.logging import LOGGER, SPACE


class RiggingDialogController(object):
    def __init__(self, model, view):
        super(RiggingDialogController, self).__init__()
        self._model = model
        self._view = view

        self._create_from_components_view = None
        self._create_from_components_controller = None

        self.create_from_components_view = \
            self.view.get_create_from_components_view()

        self.create_from_components_controller = \
            CreateFromComponentsController(
                self.model,
                self.create_from_components_view
            )

        self.print_model()
        self.view.set_controller(self)
        self.print_model()
        self.view.set_create_from_components_controller(
            self.create_from_components_controller)
        self.print_model()
        self.view.show()

    @property
    def model(self):
        return self._model

    @property
    def view(self):
        return self._view

    default_scale = model_property('default_scale', 1.0)

    transform_type_index = model_property('transform_type_index', 0)
    shape_type_index = model_property('shape_type_index', 0)
    shape_preset_index = model_property('shape_preset_index', 0)
    aim_axis_index = model_property('aim_axis_index', 1)
    up_axis_index = model_property('up_axis_index', 2)
    rig_mode_index = model_property('rig_mode_index', 0)
    naming_convention_index = model_property('naming_convention_index', 0)

    def print_model(self):
        LOGGER.info('self.model: {}'.format(self.model))
        for key, value in self.model.__dict__.iteritems():
            LOGGER.info('{}- {}: {}'.format(SPACE, key, value))
