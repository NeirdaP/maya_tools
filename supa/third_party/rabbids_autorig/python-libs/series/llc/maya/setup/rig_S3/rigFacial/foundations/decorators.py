'''
Created on 17 mars 2015

@author: ogeorges
'''
import sys
import time
import cProfile
import pstats
import StringIO
import maya.cmds as cmds


__author__ = 'Olivier Georges'
__copyright__ = 'Copyright (C) 2015 - UBISOFT MOTION PICTURES'
__maintainer__ = 'Olivier Georges'
__email__ = 'olivier.georges@ubisoft.com'
__status__ = 'Alpha 0.1'


def undoable(function):
    """A decorator that will make commands undoable in maya
    :param function: the function to decorate
    :return The decorated code
    :rtype: function
    """
    def decoratorCode(*args, **kwargs):
        name = function.__name__
        cmds.undoInfo(openChunk=True, chunkName=name)
        functionReturn = None
        try:
            functionReturn = function(*args, **kwargs)
        except:
            print sys.exc_info()[1]

        finally:
            cmds.undoInfo(closeChunk=True)
            return functionReturn

    return decoratorCode


def time_usage(function):
    def wrapper(*args, **kwargs):
        beg_ts = time.time()
        functionReturn = None
        try:
            functionReturn = function(*args, **kwargs)
        except:
            print sys.exc_info()[1]

        finally:
            end_ts = time.time()
            print('elapsed time: {0}'.format((end_ts - beg_ts)))
            return functionReturn
    return wrapper


def profile(function):
    def wrapper(*args, **kwargs):
        pr = cProfile.Profile()
        pr.enable()
        functionReturn = None
        try:
            functionReturn = function(*args, **kwargs)
        except:
            print sys.exc_info()[1]
        finally:
            pr.disable()
            s = StringIO.StringIO()
            sortby = 'cumulative'
            ps = pstats.Stats(pr, stream=s).sort_stats(sortby)
            ps.print_stats()
            print s.getvalue()
            return functionReturn
    return wrapper
