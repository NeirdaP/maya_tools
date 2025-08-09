# -*- coding: utf-8 -*-
import sys
import os
import fnmatch


def reloadModules(*args):
    '''
    fournir modules ou package
    '''
    for x in sorted(sys.modules):
        if any([True for t in args if t in x]):
            print x
            del sys.modules[x]


def isIterable(obj):
    '''
    :returns: bool -- True if an object is iterable and not a string type,
    False otherwise
    '''
    if isinstance(obj, basestring):
        return False
    try:
        iter(obj)
    except TypeError:
        return False
    else:
        return True


def convertListArgs(args):
    """Converts *args parameters to a simple list.
    :returns: args converted to list
    :rtype: list
    """
    if len(args) == 1 and isIterable(args[0]):
        return tuple(args[0])
    return args


def getKWargs(kwargs, longName, shortName=None, defaultValue=None):
    """Convenience functions to get keywords arguments.
    """
    return kwargs.pop(longName, kwargs.pop(shortName or longName, defaultValue))


def walk(root='.', recurse=True, pattern='*'):
    """
        Generator for walking a directory tree.
        Starts at specified root folder, returning files
        that match our pattern. Optionally will also
        recurse through sub-folders.
    """
    for path, subdirs, files in os.walk(root):
        for name in files:
            if fnmatch.fnmatch(name, pattern):
                yield os.path.join(path, name)
        if not recurse:
            break


def linesOfCodeCounter(root='', sourceExt='*.py', recurse=True):
    """
        Counts lines of code in two ways:
            maximal size (source LOC) with blank lines and comments
            minimal size (logical LOC) stripping same

        Sums all Python files in the specified folder.
        By default recurses through subfolders.
    """
    count_mini, count_maxi = 0, 0
    for fspec in walk(root, recurse, sourceExt):
        skip = False
        for line in open(fspec).readlines():
            count_maxi += 1

            line = line.strip()
            if line:
                if line.startswith('#'):
                    continue
                if line.startswith('"""'):
                    skip = not skip
                    continue
                if not skip:
                    count_mini += 1

    return count_mini, count_maxi
