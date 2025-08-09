__author__ = 'Remy Dereux'


def isIterable(obj):
    """
    :returns: True if an object is iterable and not a string type,
    False otherwise
    :rtype: bool
    """
    if isinstance(obj, basestring):
        return False
    try:
        iter(obj)
    except TypeError:
        return False
    else:
        return True


def convertToList(args):
    """ Converts *args parameters to a simple list.
    :returns: args converted to list
    :rtype: list
    """
    if len(args) == 1 and isIterable(args[0]):
        return tuple(args[0])
    if not isIterable(args):
        return [args]
    return args


def getKwargs(kwargs, longName, shortName=None, defaultValue=None):
    """ Convenience functions to get keywords arguments. """
    return kwargs.get(longName, kwargs.get(shortName or longName, defaultValue))