# Maya Tools - Tools
from maya_tools.src.tools.registry import ToolboxRegistry
from maya_tools.src.tools.concrete.common import COMMON_TOOLS
from maya_tools.src.tools.concrete.dev import DEV_TOOLS
from maya_tools.src.tools.concrete.mod import MOD_TOOLS
from maya_tools.src.tools.concrete.surfacing import SURFACING_TOOLS


imported_tools = []
imported_tools.extend(COMMON_TOOLS)
imported_tools.extend(MOD_TOOLS)
imported_tools.extend(SURFACING_TOOLS)
imported_tools.extend(DEV_TOOLS)


TOOLBOX_REGISTRY = ToolboxRegistry()
for cls in imported_tools:
    settings = [('Common', COMMON_TOOLS),
                ('Mod', MOD_TOOLS),
                ('Surfacing', SURFACING_TOOLS),
                ('Dev', DEV_TOOLS),
    ]
    for tab_title, tool_classes in settings:
        # cls(registry.get_toolbox_for(cls.__file__))
        TOOLBOX_REGISTRY.add_toolbox(tab_title, tool_classes)
