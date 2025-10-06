from maya_tools.src.tools.concrete.anim._abx_picker_tool import AbxPickerTool

from maya_tools.src.tools.concrete.anim._anim_polish_dialog_tool import (
    AnimPolishDialogTool)
from maya_tools.src.tools.concrete.anim._bh_ghost_tool import bhGhostTool
from maya_tools.src.tools.concrete.anim._create_showroom_tool import (
    CreateShowroomTool)
from maya_tools.src.tools.concrete.anim._dk_anim_tool import (DKAnimTool,
                                                              DKAnimErwinTool)
from maya_tools.src.tools.concrete.anim._dream_wall_picker_tool import (
    DreamWallPickerTool)
from maya_tools.src.tools.concrete.anim._fix_skin_tool import FixSkinTool
from maya_tools.src.tools.concrete.anim._go_to_frame_tool import GoToFrameTool
from maya_tools.src.tools.concrete.anim._graph_editor_tools import (
    GraphEditorTool)
from maya_tools.src.tools.concrete.anim._js_anim_polish_tool import (
    JSPolishTool)
from maya_tools.src.tools.concrete.anim._manip_hotkeys_tool import (
    ManipHotkeysTool)
from maya_tools.src.tools.concrete.anim.ml_convert_rotation_order_tool import (
    ConvertRotationOrderTool)
from maya_tools.src.tools.concrete.anim._orient_switch_tool import (
    OrientSwitchTool)
from maya_tools.src.tools.concrete.anim._pr_selection_ui_tool import (
    PrSelectionUiTool)
from maya_tools.src.tools.concrete.anim._pycoeur_dialog_tool import (
    PycoeurDialogTool)
from maya_tools.src.tools.concrete.anim._pymonk_anim_tool import PymonkAnimTool
from maya_tools.src.tools.concrete.anim._reset_attrs_tool import ResetAttrsTool
from maya_tools.src.tools.concrete.anim._screen_space_tool import (
    ScreenSpaceTool)
from maya_tools.src.tools.concrete.anim._select_anim_curves_tool import (
    SelectAnimCurvesTool)
from maya_tools.src.tools.concrete.anim._sn_world_space_tool import (
    SNCopyWorldSpaceTool)
from maya_tools.src.tools.concrete.anim._studio_library_tool import (
    StudioLibraryTool, StudioLibrarySharedTool)
from maya_tools.src.tools.concrete.anim._supa_world_space_tool import (
    SupaWorldSpaceTool)
from maya_tools.src.tools.concrete.anim._tween_anim_tool import (
    TweenMachineTool)
from maya_tools.src.tools.concrete.anim._zoom_pan_cam_tool import (
    ZoomPanCamTool)


ANIM_TOOLS = [PycoeurDialogTool,
              PymonkAnimTool,
              AnimPolishDialogTool,
              ScreenSpaceTool,
              DKAnimTool,
              DKAnimErwinTool,
              OrientSwitchTool,
              TweenMachineTool,
              ZoomPanCamTool,
              StudioLibraryTool,
              StudioLibrarySharedTool,
              bhGhostTool,
              JSPolishTool,
              FixSkinTool,
              SelectAnimCurvesTool,
              ResetAttrsTool,
              PrSelectionUiTool,
              ConvertRotationOrderTool,
              ManipHotkeysTool,
              AbxPickerTool,
              CreateShowroomTool,
              GraphEditorTool,
              DreamWallPickerTool,
              GoToFrameTool,
              SupaWorldSpaceTool,
              SNCopyWorldSpaceTool,
              ]

__all__ = ['ANIM_TOOLS', ]
