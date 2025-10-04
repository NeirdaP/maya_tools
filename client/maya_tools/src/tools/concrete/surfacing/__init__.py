from maya_tools.src.tools.concrete.surfacing.file_texture_manager import (
    FileTextureManager)
from maya_tools.src.tools.concrete.surfacing._rename_shader_tool import RenameShaderTool
from maya_tools.src.tools.concrete.surfacing._shader_io_tool import ShaderIOTool
from maya_tools.src.tools.concrete.surfacing._shader_naming_io_tool import (
    ShaderNamingIOTool)
from maya_tools.src.tools.concrete.surfacing._smart_uv_transfer_tool import (
    UVTransferTool)
from maya_tools.src.tools.concrete.surfacing._uv_snapshot_tool import UVSnapshotTool
from maya_tools.src.tools.concrete.surfacing._uv_tool import UvTool


SURFACING_TOOLS = [RenameShaderTool,
                   UVTransferTool,
                   UVSnapshotTool,
                   ShaderIOTool,
                   FileTextureManager,
                   UvTool,
                   ShaderNamingIOTool,
                   ]