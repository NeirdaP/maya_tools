# -*- coding: utf-8 -*-
'''
Created on 4 mai 2016

@author: ogeorges
'''

__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2014 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"


def sortIntWeightedArray(array=[], weights=[]):
    sortedArray = []
    if len(array) and len(weights) and (len(array) == len(weights)):
        pairs = zip(array, weights)
        sortedPairs = sorted(pairs, key=lambda p: p[1])
        sortedArray = [p[0] for p in sortedPairs]

    return sortedArray