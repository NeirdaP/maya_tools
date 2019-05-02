_tools = dict()


class Tool(object):

    def __init__(self, toolbox):
        toolbox.register_tool(self)

    def id(self):
        return self.__class__.__name__

    def tooltip(self):
        return self.__class__.__name__

    def title(self):
        raise NotImplementedError()

    def icon(self):
        return ''

    def color(self):
        return None

    def run(self):
        raise NotImplementedError()


class RunMELTool(Tool):

    MEL_FILE = None

    def __init__(self, toolbox):
        super(RunMELTool, self).__init__(toolbox)
        self.mel_commands = ''

    def get_mel_file(self):
        raise NotImplementedError()

    def get_mel_commands(self):
        if not self.mel_commands:
            mel_file = self.get_mel_file()
            with open(mel_file) as fp:
                self.mel_commands = fp.read()
        return self.mel_commands

    def run(self):
        import maya.mel
        mel_command = self.get_mel_commands()
        # print ("EXECUTE:\n--------\n%s\n-------" % mel_command)
        maya.mel.eval(mel_command)


class Toolbox(object):

    def __init__(self, name):
        self.name = name
        self.tools = dict()

    def register_tool(self, tool):
        self.tools[tool.id()] = tool


def create_toolbox(name):
    global _tools
    toolbox = Toolbox(name)
    _tools[name] = toolbox
    return toolbox


def get_toolbox(name):
    toolbox = _tools.get(name)
    if not toolbox:
        return create_toolbox(name)
    return toolbox


def get_tools():
    return [(toolbox.name, toolbox.tools.values()) for toolbox in _tools.values()]
