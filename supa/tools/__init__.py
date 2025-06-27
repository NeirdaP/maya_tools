import os
import logging
from smks_core.src.logging.singletons import LOGGER
from collections import OrderedDict

_tools = OrderedDict()
SPACE = ' ' * 4


class Tool(object):

    def __init__(self, toolbox):
        toolbox.register_tool(self)

    @classmethod
    def compute_export_path(cls):
        import getpass
        import maya.cmds as cmds

        worspace_path = cmds.workspace(q=True, rd=True)
        path = os.path.join(
            os.path.dirname(os.path.dirname(worspace_path)),
            "Users", getpass.getuser(), 'export')
        try:
            os.makedirs(path)
        except OSError:
            pass
        return str(path)

    @classmethod
    def compute_export_basename(cls):
        import os
        import maya.cmds as cmds

        file_path = cmds.file(q=True, sn=True)
        if not file_path:
            asset_name = 'NewScene'
        else:
            asset_name = os.path.basename(file_path).split('.')[0]
        return asset_name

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

    @staticmethod
    def get_color(color_name):
        color_dict = {
            'yellow': (240, 220, 0),
            'green': (100, 240, 100),
            'red': (240, 100, 100),
            'blue': (0, 220, 255),
            'orange': (255, 150, 0),
            'violet': (148, 66, 191),
        }
        return color_dict.get(color_name, (128, 128, 128))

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
        self.win = cmds.window(
            self.WINDOW_NAME, titleBarMenu=True, retain=True, menuBar=True,
            title=self.WINDOW_NAME, rtf=True)

    def close(self, *args):
        import maya.cmds as cmds
        try:
            if cmds.window(self.WINDOW_NAME, q=True, exists=True):
                cmds.showWindow(self.WINDOW_NAME)
                cmds.deleteUI(self.WINDOW_NAME)
        except Exception:
            pass
        try:
            if self.win:
                cmds.showWindow(self.win)
                cmds.deleteUI(self.win)
        except Exception:
            pass


class MessageTool(Tool):

    def __init__(self, toolbox):
        super(MessageTool, self).__init__(toolbox)
        self.message = ''
        self.tool_title = 'Message'
        self.tool_icon = ''

    def title(self):
        return self.tool_title

    def tooltip(self):
        return "<h3>%s</h3>" % self.tool_title

    def icon(self):
        return self.tool_icon if self.tool_icon else super(
            MessageTool, self).icon()

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds
        cmds.confirmDialog(
            title='Information', message=self.message, button=['Ok'],
            cancelButton='Ok', dismissString='Ok')


class RunMELTool(Tool):

    def __init__(self, toolbox):
        logger = logging.getLogger('maya_tools')
        logger.debug(f'Initializing RunMELTool: {self} ...')
        logger.debug(f'    toolbox: {toolbox}')
        super(RunMELTool, self).__init__(toolbox)
        self.mel_commands = ''

    def get_mel_file(self):
        raise NotImplementedError()

    def icon(self):
        return 'mel'

    def get_mel_commands(self):
        """
        Deprecated method that doesn't rely on the Maya embedded 'source' function.
        """
        if not self.mel_commands:
            mel_file = self.get_mel_file()
            with open(mel_file) as fp:
                self.mel_commands = fp.read()
            LOGGER.info(f'Running mel_command: {mel_file}...')
        return self.mel_commands

    def source_mel_file(self):
        """
        Source mel file before running it
        Returns:
            None
        """
        import maya.mel as mel
        mel_file = self.get_mel_file()
        mel_file = mel_file.replace('\\', '/')
        LOGGER.info(f'Sourcing mel_file: {mel_file}...')
        mel.eval(f'source "{mel_file}";')

    def run(self, session, environment, context_oid):
        import maya.mel
        mel_command = self.get_mel_commands()
        LOGGER.info(f'Running mel_command: {mel_command}...')
        maya.mel.eval(mel_command)


class RunUserMELTool(RunMELTool):

    def __init__(self, toolbox, script):
        # from supa.resources import register
        #
        # register('icons', os.path.dirname(script))
        self.script = script
        super(RunUserMELTool, self).__init__(toolbox)

    def title(self):
        return os.path.splitext(os.path.basename(self.script))[0]

    def tooltip(self):
        return "<h3>%s</h3>" % self.title()

    def icon(self):
        from supa.resources import get_icon_path_from_name

        icon = os.path.splitext(self.script)[0]
        for ext in (".png", ".jpeg", ".jpg"):
            LOGGER.debug(icon + ext)
            if os.path.exists(icon + ext):
                return icon

        icon = os.path.splitext(os.path.basename(self.script))[0]
        LOGGER.debug("Finding icon {}".format(icon))

        try:
            if os.path.exists(get_icon_path_from_name(icon)):
                return icon
        except ValueError:
            pass

    def get_mel_file(self):
        return self.script

    def id(self):
        return self.script


class RunPythonTool(Tool):

    def __init__(self, toolbox):
        super(RunPythonTool, self).__init__(toolbox)
        self.python_command = ''
        self.module = None

    def get_python_file(self):
        raise NotImplementedError()

    def icon(self):
        return 'python'

    def run(self, session, environment, context_oid):
        import sys
        import os
        import importlib

        python_file = self.get_python_file()
        module_dir, module_name = os.path.split(python_file)

        if module_dir not in sys.path:
            sys.path.append(module_dir)
        module = os.path.splitext(module_name)[0]

        if module in sys.modules:
            del sys.modules[module]

        self.module = importlib.import_module(module)
        for attribute in dir(module):
            if attribute == 'run':
                self.module.run(session, environment, context_oid)
                return self.module
            if attribute == 'main':
                self.module.main(session, environment, context_oid)
                return self.module

        return self.module


class RunUserPythonTool(RunPythonTool):

    def __init__(self, toolbox, script):
        # from supa.resources import register
        #
        # register('icons', os.path.dirname(script))

        self.script = script

        super(RunUserPythonTool, self).__init__(toolbox)

    def title(self):
        title = os.path.splitext(os.path.basename(self.script))[0]
        return ' '.join([word.title() for word in title.split('_')])

    def tooltip(self):
        return "<h3>%s</h3>" % self.title()

    def icon(self):
        from supa.resources import get_icon_path_from_name

        icon = os.path.splitext(self.script)[0]
        for ext in (".png", ".jpeg", ".jpg"):
            LOGGER.debug(icon + ext)
            if os.path.exists(icon + ext):
                return icon

        icon = os.path.splitext(os.path.basename(self.script))[0]
        LOGGER.debug("Finding icon {}".format(icon))

        try:
            if os.path.exists(get_icon_path_from_name(icon)):
                return icon
        except ValueError:
            pass

        LOGGER.debug("DEBUG: icon for {} does not exists".format(icon))
        return super(RunUserPythonTool, self).icon()

    def get_python_file(self):
        return self.script

    def id(self):
        return self.script


class Toolbox(object):

    def __init__(self, name):
        self.name = name
        self.tools = OrderedDict()

    def register_tool(self, tool):
        self.tools[tool.id()] = tool

    def clear(self):
        self.tools.clear()

    def __len__(self):
        return self.tools.__len__()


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
    logger = logging.getLogger('maya_tools')
    logger.debug('Getting toolbox for file_path: {}'.format(file_path))
    if os.path.isdir(file_path):
        title = os.path.basename(file_path).title()
        logger.debug('{}Returning title: {}'.format(SPACE, title))
        return get_toolbox(title)
    title = os.path.basename(os.path.dirname(file_path)).title()
    logger.debug('{}Returning title: {}'.format(SPACE, title))
    return get_toolbox(title)


def get_tools():
    """Return a sorted list composed of (name, tools.values) tuples."""
    toolbox_dict = {}
    for toolbox in list(_tools.values()):
        toolbox_dict[toolbox.name] = list(toolbox.tools.values())
    return [(key, value) for key, value in toolbox_dict.items()]


def clear_tools():
    for toolbox in list(_tools.values()):
        toolbox.clear()
