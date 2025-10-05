from maya_tools.src.tools.concrete.rig._am_menu_tool import AMMenuTool
from maya_tools.src.tools.concrete.rig._comet_menu_tool import CometMenuTool
from maya_tools.src.tools.concrete.rig._rig_menu_tool import RigMenuTool
from maya_tools.src.tools.concrete.rig._actorize_dialog_tool import (
    ActorizeDialogTool)
from maya_tools.src.tools.concrete.rig._pymonk_rigging_dialog_tool import (
    PymonkRiggingDialogTool)
from maya_tools.src.tools.concrete.rig._copy_skin_tool import CopySkinTool
from maya_tools.src.tools.concrete.rig._rigging_tool import RiggingTool
from maya_tools.src.tools.concrete.rig._skinning_dialog_tool import (
    SkinningDialogTool)
from maya_tools.src.tools.concrete.rig._reset_skin_tool import ResetSkinTool
from maya_tools.src.tools.concrete.rig._file_dialog_tool import FileDialogTool
from maya_tools.src.tools.concrete.rig._constraint_switch_tool import (
    ConstraintSwitchDialogTool)
from maya_tools.src.tools.concrete.rig._display_dialog_tool import (
    DisplayDialogTool)
from maya_tools.src.tools.concrete.rig._rig_wheel_dialog_tool import (
    RigWheelDialogTool)
from maya_tools.src.tools.concrete.rig._safe_duplicate_tool import (
    SafeDuplicateTool)
from maya_tools.src.tools.concrete.rig._attributes_tool import AttributesTool
from maya_tools.src.tools.concrete.rig._guides_dialog_tool import (
    GuideDialogTool)
from maya_tools.src.tools.concrete.rig._object_sets_dialog_tool import (
    ObjectSetsDialogTool)
from maya_tools.src.tools.concrete.rig._geometries_dialog_tool import (
    GeometriesDialogTool)
from maya_tools.src.tools.concrete.rig._reset_attrs_rig_dialog_tool import (
    ResetAttrsRigDialogTool)
from maya_tools.src.tools.concrete.rig._bend_and_stretch_dialog_tool import (
    BendAndStretchDialogTool)
from maya_tools.src.tools.concrete.rig._ribbon_tool import RibbonTool
from maya_tools.src.tools.concrete.rig._rig_cam_dialog_tool import (
    RigCamDialogTool)
from maya_tools.src.tools.concrete.rig._select_constraint_leaders_tool import (
    SelectConstraintLeadersTool)
from maya_tools.src.tools.concrete.rig._matrix_constraint_tool import (
    MatrixConstraintTool)
from maya_tools.src.tools.concrete.rig._master_key_tool import MasterKeyTool
from maya_tools.src.tools.concrete.rig._colors_ui_tool import ColorsUiTool
from maya_tools.src.tools.concrete.rig._create_puppet_tool import (
    CreatePuppetTool)
from maya_tools.src.tools.concrete.rig._profile_frame_tool import (
    ProfileFrameTool)
from maya_tools.src.tools.concrete.rig._br_smooth_weights_tool import (
    BrSmoothWeightsTool)
from maya_tools.src.tools.concrete.rig._b_spirit_corrective_shape_tool import (
    BSpiritCorrectiveShapeTool)
from maya_tools.src.tools.concrete.rig._yz_weight_save_ui_tool import (
    YZWeightSaveTool)
from maya_tools.src.tools.concrete.rig._automonk_dialog_tool import (
    AutomonkDialogTool)
from maya_tools.src.tools.concrete.rig._lock_monk_tool import LockMonkTool
from maya_tools.src.tools.concrete.rig._nurbs_shape_tool import NurbsShapesTool
from maya_tools.src.tools.concrete.rig._pymonk_fix_tool import (
    PymonkLimbsFixTool)

# from maya_tools.src.tools.concrete.rig._eye_rig_dialog_tool import (
#     EyeRigToolDialogTool)


RIG_TOOLS = [CometMenuTool,
             AMMenuTool,
             RigMenuTool,
             ActorizeDialogTool,
             PymonkRiggingDialogTool,
             RiggingTool,
             CopySkinTool,
             SkinningDialogTool,
             ResetSkinTool,
             FileDialogTool,
             ConstraintSwitchDialogTool,
             RigWheelDialogTool,
             SafeDuplicateTool,
             DisplayDialogTool,
             AttributesTool,
             GuideDialogTool,
             ObjectSetsDialogTool,
             GeometriesDialogTool,
             RibbonTool,
             ResetAttrsRigDialogTool,
             BendAndStretchDialogTool,
             RigCamDialogTool,
             SelectConstraintLeadersTool,
             MatrixConstraintTool,
             MasterKeyTool,
             ColorsUiTool,
             CreatePuppetTool,
             ProfileFrameTool,
             BrSmoothWeightsTool,
             BSpiritCorrectiveShapeTool,
             YZWeightSaveTool,
             AutomonkDialogTool,
             LockMonkTool,
             NurbsShapesTool,
             PymonkLimbsFixTool,
             ]

__all__ = ['RIG_TOOLS', ]
