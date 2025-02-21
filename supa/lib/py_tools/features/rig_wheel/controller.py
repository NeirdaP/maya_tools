from smks_core.src.logging import LOGGER

from smks_core.src.maya.naming_conventions.constants import \
    DEFAULT_WHEEL_BLEND_ATTR_NAME

from smks_core.src.maya.rigging.rig_wheel import rig_wheel

from smks_core.src.python.maths.constants import SIGNS
from smks_core.src.python.properties import model_property

from supa.lib.py_tools.abstract_mvc_package.controllers.maya_mvc_controller\
    import MayaMVCController


class RigWheelController(MayaMVCController):

    wheel_radius = model_property('wheel_radius')
    wheel_translate_attr = model_property('wheel_translate_attr')
    wheel_rot_attr = model_property('wheel_rot_attr')
    wheel_blend_ctrl = model_property('wheel_blend_ctrl')
    wheel_rot_sign_index = model_property('wheel_rot_sign_index')
    blend_attr_name = model_property('blend_attr_name')
    def __init__(self, model, view):
        super().__init__(model, view)

        self.wheel_radius = 1.0
        self.wheel_translate_attr = None
        self.wheel_rot_attr = None
        self.wheel_blend_ctrl = None
        self.wheel_rot_sign_index = 0
        self.blend_attr_name = DEFAULT_WHEEL_BLEND_ATTR_NAME

        self.view.set_controller(self)

        self.print_model()
        self.view.show()

    @property
    def wheel_rot_sign(self):
        return SIGNS[self.wheel_rot_sign_index]

    def set_radius(self, text):
        """
        Update Wheel Radius.

        Wheel Radius that is used to calculate the amount of rotation needed to
        simulate the auto roll.
        """
        self.wheel_radius = float(text)

    def set_blend_attr_name(self, text):
        """
        Update blend Attribute Name.
        """
        self.blend_attr_name = text

    def set_translate_attribute(self, attribute):
        """
        Update Translate Attribute.

        Translate controller that will input its translation value to the auto
        roll system.
        """
        LOGGER.info(f'attribute: {attribute}')
        self.wheel_translate_attr = attribute

    def set_rotation_attribute(self, attribute):
        """
        Update Rotation Attribute.

        Rotation attribute that should become driven by the auto roll system.
        """
        LOGGER.info(f'attribute: {attribute}')
        self.wheel_rot_attr = attribute

    def set_blend_controller(self, transform):
        """
        Update Blend Controller.

        controller Item that should hold the blend attribute to allow disabling
        of the auto roll feature.
        """
        LOGGER.info(f'transform: {transform}')
        self.wheel_blend_ctrl = transform

    def set_rot_sign_index(self, index):
        LOGGER.info(f'index: {index}')
        self.wheel_rot_sign_index = index
        LOGGER.info(f'self.wheel_rot_sign_index: {self.wheel_rot_sign_index}')

    # Launch Procedure
    def rig_wheel(self):
        """Rig wheel to add Auto Roll feature to given wheel rig items."""
        LOGGER.info('Executing _rig_wheel...')
        LOGGER.info(f'self.wheel_radius: {self.wheel_radius}')
        LOGGER.info(f'self.wheel_translate_attr: {self.wheel_translate_attr}')
        LOGGER.info(f'self.wheel_rot_attr: {self.wheel_rot_attr}')
        LOGGER.info(f'self.wheel_blend_ctrl: {self.wheel_blend_ctrl}')
        LOGGER.info(f'self.wheel_rot_sign: {self.wheel_rot_sign}')
        LOGGER.info(f'self.blend_attr_name: {self.blend_attr_name}')

        radius = self.wheel_radius

        rig_wheel(radius_value=radius,
                  translate_input=self.wheel_translate_attr,
                  rotation_attr=self.wheel_rot_attr,
                  blend_controller=self.wheel_blend_ctrl,
                  rotation_sign=self.wheel_rot_sign,
                  blend_attr_name=self.blend_attr_name)
