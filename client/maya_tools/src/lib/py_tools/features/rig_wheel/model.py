# Pymel
from pymel.core import Attribute
from pymel.core.nodetypes import Transform

# Core - Logging
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maths
from smks_core.src.smks_utils.maths import SIGNS

# Core - Maya
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_WHEEL_BLEND_ATTR_NAME)
from smks_core.src.maya.rigging.rig_wheel import rig_wheel

# Core - Models
from smks_core.src.models.model import BaseMVCModel

# Core - Python
from smks_core.src.smks_utils.python.object_types import check_type


class RigWheelViewModel(BaseMVCModel):

    def __init__(self):
        super().__init__()

        self.wheel_radius = 1.0
        self.wheel_translate_attr = None
        self.wheel_rot_attr = None
        self.wheel_blend_ctrl = None
        self.wheel_rot_sign_index = 0
        self.blend_attr_name = DEFAULT_WHEEL_BLEND_ATTR_NAME

    def set_radius(self, text):
        """
        Update Wheel Radius.

        Wheel Radius that is used to calculate the amount of rotation needed to
        simulate the auto roll.
        """
        self.wheel_radius = float(text)
        LOGGER.info(f'self.wheel_radius: {self.wheel_radius}')

    def set_blend_attr_name(self, text):
        """
        Update blend Attribute Name.
        """
        self.blend_attr_name = text
        LOGGER.info(f'self.blend_attr_name: {self.blend_attr_name}')

    def set_translate_attribute(self, attribute: Attribute):
        """
        Update Translate Attribute.

        Translate controller that will input its translation value to the auto
        roll system.
        """
        LOGGER.info(f'attribute: {attribute}')
        check_type(attribute, Attribute, 'attribute')
        self.wheel_translate_attr = attribute
        LOGGER.info(f'self.wheel_translate_attr: {self.wheel_translate_attr}')

    def set_rotation_attribute(self, attribute: Attribute):
        """
        Update Rotation Attribute.

        Rotation attribute that should become driven by the auto roll system.
        """
        LOGGER.info(f'attribute: {attribute}')
        check_type(attribute, Attribute, 'attribute')
        self.wheel_rot_attr = attribute
        LOGGER.info(f'self.wheel_rot_attr: {self.wheel_rot_attr}')

    def set_blend_controller(self, transform: Transform):
        """
        Update Blend Controller.

        controller Item that should hold the blend attribute to allow disabling
        of the auto roll feature.
        """
        LOGGER.info(f'transform: {transform}')
        check_type(transform, Transform, 'transform')
        self.wheel_blend_ctrl = transform
        LOGGER.info(f'self.wheel_blend_ctrl: {self.wheel_blend_ctrl}')

    def set_rot_sign_index(self, index: int):
        LOGGER.info(f'index: {index}')
        check_type(index, int, 'index')
        self.wheel_rot_sign_index = index
        LOGGER.info(f'self.wheel_rot_sign_index: {self.wheel_rot_sign_index}')

    @property
    def wheel_rot_sign(self):
        return SIGNS[self.wheel_rot_sign_index]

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
