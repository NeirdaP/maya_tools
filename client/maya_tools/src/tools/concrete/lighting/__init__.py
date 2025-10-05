# from . import stickerface_vray
# from . import stickerFace_attribute_manager
from maya_tools.src.tools.concrete.lighting.stickerFace_attribute_manager\
    import StickerFaceAttributeManager
from maya_tools.src.tools.concrete.lighting.stickerface_vray import (
    StickerFaceVray)

LIGHTING_TOOLS = [StickerFaceVray,
                  StickerFaceAttributeManager,
                  ]

__all__ = ['LIGHTING_TOOLS', ]
