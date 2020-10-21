__author__ = 'Remy Dereux'


import common
import maya.cmds as mc


prefixes = ['cg', 'hook', 'grp', 'root', 'pose', 'inf', 'c', 'ctrl', 'off', 'sk', 'jnt', 'tpl', 'loc', 'locs', 'msh', 'ca',
            'sa', 'geo', 'sqh', 'bend', 'dm', 'md', 'mdl', 'pbld', 'skin', 'sknclst', 'tweak', 'rvs', 'mltm', 'crv', 'loft',
            'cfme', 'posi', 'clst', 'cpos', 'cpoc', 'fbfm', 'pomi', 'poci', 'npoc', 'npom', 'msh', 'prx', 'ik', 'eff', 'lfx',
            'rbld', 'scl']
suffixes = ['L', 'R']


def getPrefixe(string):
    """ get prefixe of name
    :param string: string
    :return: prefixe
    """
    prefixe = ''
    string = remove_namespace(string)
    parts = string.split('_')
    if parts[0] in prefixes:
        prefixe = parts[0]
    return prefixe


def getBaseName(string):
    """ get name of name
    :param string: string
    :return: baseName with index
    """
    middle = ''
    string = remove_namespace(string)
    parts = string.split('_')
    for i, part in enumerate(parts):
        if part not in prefixes and part not in suffixes:
            middle += part + '_'
    middle = middle[:-1]
    return middle


def getName(string):
    """ get name of name
    :param string: string
    :return: baseName without index
    """
    middle = getBaseName(string)
    name = middle.rstrip('0123456789')
    if name[-1] == '_':
        name = name[:-1]
    return name


def getIndex(string):
    """ get index of name
    :param string: string
    :return: index
    """
    middle = getBaseName(string)
    name = middle.rstrip('0123456789')
    index = middle[len(name):]
    return index


def getSide(string):
    """ get side of name
    :param string: string
    :return: side
    """
    side = ''
    parts = string.split('_')
    if parts[-1] in suffixes:
        side = parts[-1]
    if side:
        side = '_' + side
    return side


def setName(node, **kwargs):
    """ set name for nodes
    :param node: object to set
    :param kwargs: prefixe, index, beforeIndex, afterIndex, iterate
    :return:
    """
    prefixe = common.getKwargs(kwargs, 'prefixe', 'p', '')
    index = common.getKwargs(kwargs, 'index', 'i', 0)
    beforeIndex = common.getKwargs(kwargs, 'beforeIndex', 'bi', '')
    afterIndex = common.getKwargs(kwargs, 'afterIndex', 'ai', '')
    iterate = common.getKwargs(kwargs, 'iterate', 'it', True)
    if not prefixe:
        prefixe = getPrefixe(node)
    if index == 0:
        index = getIndex(node)
    base = getName(node)
    side = getSide(node)
    name = prefixe + '_' + base + beforeIndex + str(index) + afterIndex + side
    if iterate:
        if mc.objExists(name):
            index = getIndex(name)
            if not index:
                index = 1
            else:
                index = int(index)
                index += 1
            name = setName(name, i=str(index))
    return name


def remove_prefixe(string):
    """ remove prefixe of node
    :param string: string
    :return: string without prefixe
    """
    name = string
    string = remove_namespace(string)
    prefixe = getPrefixe(string)
    if prefixe:
        name = string.replace(prefixe + '_', '')
    return name


def remove_namespace(string):
    """ remove namespace
    :param string: string
    :return: string without namespace
    """
    try:
        name = string.rsplit(":", 1)[1]
    except:
        name = string
    return name


def camelCase(string):
    """ camel_case string
    :param string: string
    :return: string converted to camelCase
    """
    output = ''.join(x for x in string.title() if x.isalpha())
    return output[0].lower() + output[1:]


def sort_numeric_string(string):
    """ sort numeric string
    :param string: string
    :return: list
    """
    string = string.replace('_', '')
    string = string.split('.')[0]
    return int(string) if string.isdigit() else str


validSide = ['L', 'R']

class Name(object):

    def __init__(self, name):
        self.name = name
        self.namespace = self.getNamespace()
        self.shortName = self.getShortName()
        self.longName = self.getLongName()
        self.baseName = self.getBaseName()
        self.prefixe = self.getPrefixe()
        self.side = self.getSide()
        self.index = self.getIndex()

    def getElements(self):
        self.namespace = self.getNamespace()
        self.shortName = self.getShortName()
        self.longName = self.getLongName()
        self.baseName = self.getBaseName()
        self.prefixe = self.getPrefixe()
        self.side = self.getSide()
        self.index = self.getIndex()

    def getNamespace(self):
        parts = self.name.rsplit(':', 1)
        if len(parts) > 1:
            self.namespace = parts[0]
        else:
            self.namespace = ''
        return self.namespace

    def getShortName(self):
        if mc.objExists(self.name):
            self.shortName = mc.ls(self.name, sn=True)[0]
        else:
            self.shortName = self.name.split('|')[-1]
        return self.shortName

    def getLongName(self):
        if mc.objExists(self.name):
            self.longName = mc.ls(self.name, l=True)[0]
        else:
            self.longName = '|' + self.name
        return self.longName

    def getBaseName(self):
        parts = self.shortName.split('_')
        if len(parts) == 1:
            self.baseName = parts[0]
        elif len(parts) == 2 and parts[-1] not in validSide:
            self.baseName = parts[1]
        elif len(parts) == 2 and parts[-1] in validSide:
            self.baseName = parts[0]
        elif len(parts) > 2 and parts[-1] not in validSide:
            baseName = ''
            for i in xrange(1, len(parts)):
                baseName += parts[i] + '_'
            self.baseName = baseName[:-1]
        elif len(parts) > 2 and parts[-1] in validSide:
            baseName = ''
            for i in xrange(1, len(parts) - 1):
                baseName += parts[i] + '_'
            self.baseName = baseName[:-1]
        else:
            self.baseName = self.shortName
        self.baseName = self.baseName.rstrip('0123456789')
        return self.baseName

    def getPrefixe(self):
        parts = self.shortName.split('_')
        if len(parts) == 2 and parts[-1] not in validSide or len(parts) > 2:
            self.prefixe = parts[0]
        else:
            self.prefixe = ''
        return self.prefixe

    def getSide(self):
        parts = self.shortName.split('_')
        if parts[-1] in validSide:
            self.side = parts[-1]
        else:
            self.side = ''
        return self.side

    def getIndex(self):
        parts = self.shortName.split('_')
        if len(parts) > 1 and parts[-1] not in validSide:
            name = parts[-1].rstrip('0123456789')
            self.index = parts[-1][len(name):]
        elif len(parts) > 1 and parts[-1] in validSide:
            name = parts[-2].rstrip('0123456789')
            self.index = parts[-2][len(name):]
        else:
            name = parts[0].rstrip('0123456789')
            self.index = parts[0][len(name):]
        if self.index:
            self.index = int(self.index)
        return self.index

    def setName(self, name=None, **kwargs):
        # init
        prefixe = common.getKwargs(kwargs, 'prefixe', 'p', '')
        baseName = common.getKwargs(kwargs, 'baseName', 'bn', '')
        index = common.getKwargs(kwargs, 'index', 'i', None)
        side = common.getKwargs(kwargs, 'side', 's', '')
        # compose
        if name:
            if not isinstance(name, basestring):
                mc.error('[Name][setIndex] - name must be a string')
            self.name = name
            self.shortName = self.getShortName()
        if 'prefixe' not in kwargs and 'p' not in kwargs:
            prefixe = self.getPrefixe()
        if 'baseName' not in kwargs and 'bn' not in kwargs:
            baseName = self.getBaseName()
        if 'index' not in kwargs and 'i' not in kwargs:
            index = self.getIndex()
        if 'side' not in kwargs and 's' not in kwargs:
            side = self.getSide()
        if prefixe:
            prefixe += '_'
        if baseName and not index and side:
            baseName += '_'
        if index and index is not None and side:
            index = str(index) + '_'
        self.name = prefixe + baseName + str(index) + side
        self.getElements()
        return self.name

    def setPrefixe(self, prefixe=None):
        if prefixe:
            if not isinstance(prefixe, basestring):
                mc.error('[Name][setIndex] - prefixe must be a string')
            prefixe += '_'
            if self.baseName and self.side and not self.index:
                baseName = self.baseName + '_'
            else:
                baseName = self.baseName
            if self.index and self.side:
                index = str(self.index) + '_'
            else:
                index = self.index
            self.name = prefixe + baseName + str(index) + self.side
            self.getElements()
            return self.name

    def setBaseName(self, baseName=None):
        if baseName:
            if not isinstance(baseName, basestring):
                mc.error('[Name][setIndex] - baseName must be a string')
            if self.prefixe:
                prefixe = self.prefixe + '_'
            else:
                prefixe = self.prefixe
            if self.side and not self.index:
                baseName += '_'
            if self.index and self.side:
                index = str(self.index) + '_'
            else:
                index = self.index
            self.name = prefixe + baseName + str(index) + self.side
            self.getElements()
            return self.name

    def setIndex(self, index=None):
        if index:
            if not isinstance(index, int) and not index.isdigit():
                mc.error('[Name][setIndex] - index must be a numeric')
            if self.prefixe:
                prefixe = self.prefixe + '_'
            else:
                prefixe = self.prefixe
            if self.side:
                index = str(index) + '_'
            self.name = prefixe + self.baseName + str(index) + self.side
            self.getElements()
            return self.name

    def setSide(self, side=None):
        if side:
            if side not in validSide:
                mc.error('[Name][setIndex] - side isn\'t valid')
            if self.prefixe:
                prefixe = self.prefixe + '_'
            else:
                prefixe = self.prefixe
            if self.baseName and self.side and not self.index:
                baseName = self.baseName + '_'
            else:
                baseName = self.baseName
            if self.index and side:
                index = str(self.index) + '_'
            else:
                index = self.index
            self.name = prefixe + baseName + str(index) + side
            self.getElements()
            return self.name

    def increment(self):
        if self.index:
            index = int(self.index) + 1
        else:
            index = 1
        self.name = self.setIndex(index)
        if mc.objExists(self.name):
            self.increment()
        return self.name
