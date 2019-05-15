_tools = dict()


class Tool(object):

    def __init__(self, toolbox):
        toolbox.register_tool(self)

    @classmethod
    def compute_export_path(cls):
        import getpass
        import os
        import maya.cmds as cmds

        file_path = cmds.file(q=True, sn=True)
        asset_name = os.path.basename(file_path).split('.')[0]
        worspace_path = cmds.workspace(q=True, rd=True)
        path = os.path.join(worspace_path, "Users", getpass.getuser(), asset_name)
        try:
            os.makedirs(path)
        except OSError:
            pass
        return path

    def id(self):
        return self.__class__.__name__

    def tooltip(self):
        return self.__class__.__doc__ or "<h3>%s</h3>" % self.__class__.__name__

    def title(self):
        raise NotImplementedError()

    def icon(self):
        return ''

    def color(self):
        return None

    def run(self, session, environment, context_oid):
        raise NotImplementedError()


class UITool(Tool):

    WINDOW_NAME = "__UNNAMED__"

    def __init__(self, toolbox):
        super(UITool, self).__init__(toolbox)
        self.win = ''

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds
        # kill the script windows if it exist
        self.close()
        # Create Windows
        self.win = cmds.window(self.WINDOW_NAME, titleBarMenu=True, retain=True, menuBar=True,
                               title=self.WINDOW_NAME, rtf=True)

    def close(self):
        import maya.cmds as cmds

        if cmds.window(self.WINDOW_NAME, q=True, exists=True):
            cmds.deleteUI(self.WINDOW_NAME, window=True)
        if self.win:
            cmds.deleteUI(self.win, window=True)


class RunMELTool(Tool):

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
            print "Running %r" % mel_file
        return self.mel_commands

    def run(self, session, environment, context_oid):
        import maya.mel
        mel_command = self.get_mel_commands()
        # print ("EXECUTE:\n--------\n%s\n-------" % mel_command)
        maya.mel.eval(mel_command)


class RunPythonTool(Tool):

    def __init__(self, toolbox):
        super(RunPythonTool, self).__init__(toolbox)
        self.python_command = ''

    def get_python_file(self):
        raise NotImplementedError()

    def get_python_commands(self):
        if not self.python_command:
            mel_file = self.get_python_file()
            with open(mel_file) as fp:
                self.python_command = fp.read()
            print "Running %r" % mel_file
        return self.python_command

    def run(self, session, environment, context_oid):
        python_command = self.get_python_commands()
        # print ("EXECUTE:\n--------\n%s\n-------" % mel_command)
        exec python_command


class Toolbox(object):

    def __init__(self, name):
        self.name = name
        self.tools = dict()

    def register_tool(self, tool):
        self.tools[tool.id()] = tool

    def clear(self):
        self.tools.clear()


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


def get_toolbox_for(file_path):
    import os
    if os.path.isdir(file_path):
        return get_toolbox(file_path.title())
    return get_toolbox(os.path.basename(os.path.dirname(file_path)).title())


def get_tools():
    return [(toolbox.name, toolbox.tools.values()) for toolbox in _tools.values()]


def clear_tools():
    for toolbox in _tools.values():
        toolbox.clear()
