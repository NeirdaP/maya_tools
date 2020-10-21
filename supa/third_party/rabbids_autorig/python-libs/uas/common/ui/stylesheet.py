# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

import os

cssPath = os.path.join(os.path.dirname(__file__), 'stylesheet.css')
cssFile = open(cssPath)
_css = cssFile.read().replace("%UAS_SCRIPTS_ROOT%", os.environ['UAS_SCRIPTS_ROOT'].replace("\\", "/"))
cssFile.close()

def apply(widget):
    """
    Applies stylesheet to given widget
    :param widget:
    :return:
    """
    widget.setStyleSheet(_css)
