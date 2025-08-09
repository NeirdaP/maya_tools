# -*- coding: utf-8 -*-

# Copyright (c) 2016 Ubisoft Motion Pictures

import os, json, webbrowser
from pprint import pprint


def levenshtein(s, t):
    # Christopher P. Matthews
    # christophermatthews1985@gmail.com
    # Sacramento, CA, USA
    ''' From Wikipedia article; Iterative with two matrix rows. '''
    if s == t: return 0
    elif len(s) == 0: return len(t)
    elif len(t) == 0: return len(s)
    v0 = [None] * (len(t) + 1)
    v1 = [None] * (len(t) + 1)
    for i in range(len(v0)):
        v0[i] = i
    for i in range(len(s)):
        v1[0] = i + 1
        for j in range(len(t)):
            cost = 0 if s[i] == t[j] else 1
            v1[j + 1] = min(v1[j] + 1, v0[j + 1] + 1, v0[j] + cost)
        for j in range(len(v0)):
            v0[j] = v1[j]
    return v1[len(t)]

def import_module(moduleName, fromlist=None):
    """
    
    :param str moduleName: 
    :param list fromlist: fromList as defined in __import__ doc
    :return: 
    """
    fromlist = [''] if not fromlist else fromlist
    try:
        module = __import__(moduleName, globals(), locals(), fromlist)
    except Exception as err:
        pprint('Could not import {}: {}'.format(moduleName, err))
        return None
    if fromlist[0]:
        return getattr(module, fromlist[0])
    return module

def json_to_dict(json_path):
    """
    
    :param str json_path: 
    :return: 
    :rtype: dict
    """
    if not os.path.exists(json_path):
        pprint('** {} does not exist'.format(json_path))
        return {}
    with open(json_path) as json_file:
        data = json.load(json_file)
    return data

def dict_to_json(data, json_path, indent=None, sort_keys=True):
    """
    
    :param dict data: 
    :param str json_path: 
    :param int indent: 
    :param bool sort_keys: 
    """
    json.dump(data, open(json_path, 'w'), indent=indent, sort_keys=sort_keys)

def string_to_dict(string):
    json_acceptable_string = string.replace("'", "\"")
    return json.loads(json_acceptable_string)

def dict_to_string(dict_data):
    return json.dumps(dict_data)

def snakecase_to_camelcase(str):
    """
    
    :param str str: 
    :return: 
    :rtype: str
    """
    if not str:
        return ''
    if len(str) == 1:
        return str.lower()
    str = ''.join([s.capitalize() for s in str.split('_')])
    return str[0].lower() + str[1:] 

def copy_to_clipboard(string):
    """
    Copies given string to clipboard. Needs to import QApplication.
    
    :param str string: 
    :return: 
    """
    from uas.common.ui.qt_abstraction import QApplication
    QApplication.clipboard().setText(string)

def mailto(recipents, subject, body=''):
    webbrowser.open('mailto:{}?subject={}&body={}'.format(recipents, subject, body))

def create_path(filename):
    """
    Creates the directory hierarchy for the specified file if it doesn't exists    
    If filename is a folder the whole folder hierarchy will be created

    :param str filename: path of the file 
    """
    folder = os.path.dirname(filename) if os.path.splitext(filename)[1] else filename
    if not os.path.exists(folder):
        os.makedirs(folder)
