from smks_core.logging import LOGGER
from smks_core.utils.python.properties import model_property
from supa.lib.py_tools.abstract_mvc_package.controllers.maya_mvc_controller import MayaMVCController
from smks_core.rigging import rig_wheel


class RigWheelController(MayaMVCController):
    def __init__(self, model, view):
        super().__init__(model, view)
        self.wheel_radius = None
        self.wheel_translate_attr = None
        self.wheel_rot_attr = None
        self.wheel_blend_ctrl = None
        self.wheel_rot_sign = None
        self.blend_attr_name = None

        self.view.set_controller(self)

        self.print_model()
        self.view.show()

    default_wheel_translate_attr = model_property('default_wheel_translate_attr')
    default_wheel_rot_attr = model_property('default_wheel_rot_attr')
    default_wheel_blend_ctrl = model_property('default_wheel_blend_ctrl')
    default_wheel_radius = model_property('default_wheel_radius')
    default_blend_attr_name = model_property('default_blend_attr_name')

    # Launch Procedure
    def rig_wheel(self):
        """Rig wheel to add Auto Roll feature to given wheel rig items."""
        LOGGER.debug('Executing _rig_wheel...')
        LOGGER.debug('self.wheel_radius: {}'.format(self.wheel_radius))
        LOGGER.debug('self.wheel_translate_attr: {}'.format(
            self.wheel_translate_attr))
        LOGGER.debug('self.wheel_rot_attr: {}'.format(self.wheel_rot_attr))
        LOGGER.debug('self.wheel_blend_ctrl: {}'.format(self.wheel_blend_ctrl))
        LOGGER.debug('self.wheel_rot_sign: {}'.format(self.wheel_rot_sign))
        LOGGER.debug('self.blend_attr_name: {}'.format(self.blend_attr_name))

        if self.wheel_radius <= 0:
            LOGGER.error("Radius cannot be negative")
        rig_wheel.rig_wheel(
            radius_value=self.wheel_radius,
            translate_input=self.wheel_translate_attr,
            rotation_attr=self.wheel_rot_attr,
            blend_controller=self.wheel_blend_ctrl,
            rotation_sign=self.wheel_rot_sign,
            blend_attr_name=self.blend_attr_name)
