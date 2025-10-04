from collections import OrderedDict


class Toolbox:

    def __init__(self, name):
        self.name = name
        self.tools = OrderedDict()

    def register_tool(self, tool):
        self.tools[tool.id()] = tool

    def clear(self):
        self.tools.clear()

    def __len__(self):
        return self.tools.__len__()
