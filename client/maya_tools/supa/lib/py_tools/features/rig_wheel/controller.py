from smks_core.src.logging.singletons import LOGGER
from smks_core.src.python.observer_pattern import connect_signals_to_slots
from smks_core.src.qt.decorators import show_error_dialog
from maya_tools.supa.lib.py_tools.base_mvc_pattern.controller import BaseMVCController
from maya_tools.supa.lib.py_tools.features.rig_wheel.model import RigWheelViewModel
from maya_tools.supa.lib.py_tools.features.rig_wheel.view import RigWheelMayaWidget


class RigWheelController(BaseMVCController):

    def __init__(self, model: RigWheelViewModel, view: RigWheelMayaWidget):
        super().__init__(model, view)
        signals_to_slots = {
            view.radius_changed : self.set_radius,
            view.blend_attr_changed : self.set_blend_attr_name,
            view.translate_attribute_changed: self.set_translate_attribute,
            view.rotation_attribute_changed: self.set_rotation_attribute,
            view.blend_controller_changed: self.set_blend_controller,
            view.rot_sign_index_changed: self.set_rot_sign_index,
            view.rig_wheel_clicked: self.rig_wheel,
        }
        connect_signals_to_slots(signals_to_slots)

    @property
    def model(self) -> RigWheelViewModel:
        LOGGER.info(f'self._model: {self._model}')
        return self._model

    def show_view(self):
        self.view.show()

    @show_error_dialog
    def set_radius(self, text):
        self.model.set_radius(text)

    @show_error_dialog
    def set_blend_attr_name(self, text):
        self.model.set_blend_attr_name(text)

    @show_error_dialog
    def set_translate_attribute(self, attribute):
        self.model.set_translate_attribute(attribute)

    @show_error_dialog
    def set_rotation_attribute(self, attribute):
        self.model.set_rotation_attribute(attribute)

    @show_error_dialog
    def set_blend_controller(self, transform):
        self.model.set_blend_controller(transform)

    @show_error_dialog
    def set_rot_sign_index(self, index):
        self.model.set_rot_sign_index(index)

    @show_error_dialog
    def rig_wheel(self):
        self.model.rig_wheel()
