from maya_tools.src.tools.concrete.anim import ANIM_TOOLS
from maya_tools.src.tools.concrete.common import COMMON_TOOLS
from maya_tools.src.tools.concrete.dev import DEV_TOOLS
from maya_tools.src.tools.concrete.enviro import ENVIRO_TOOLS
from maya_tools.src.tools.concrete.facial import FACIAL_TOOLS
from maya_tools.src.tools.concrete.lighting import LIGHTING_TOOLS
from maya_tools.src.tools.concrete.mod import MOD_TOOLS
from maya_tools.src.tools.concrete.render import RENDER_TOOLS
from maya_tools.src.tools.concrete.rig import RIG_TOOLS
from maya_tools.src.tools.concrete.surfacing import SURFACING_TOOLS


TOOL_SETTINGS = [('Common', COMMON_TOOLS),
                 ('Mod', MOD_TOOLS),
                 ('Rig', RIG_TOOLS),
                 ('Facial', FACIAL_TOOLS),
                 ('Anim', ANIM_TOOLS),
                 ('Enviro', ENVIRO_TOOLS),
                 ('Surfacing', SURFACING_TOOLS),
                 ('Lighting', LIGHTING_TOOLS),
                 ('Render', RENDER_TOOLS),
                 ('Dev', DEV_TOOLS),
                 ]


__all__ = ['TOOL_SETTINGS', ]