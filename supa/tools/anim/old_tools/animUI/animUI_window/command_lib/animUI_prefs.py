## PREFERENCES
import getpass
import json
import os

from ...path import path

import maya.cmds as cmds


class pref:
    def __init__(self):
        self.fileName = self.prefsFile()

    def getUser(self):
        return getpass.getuser()

    def readJsonText(self, fileName):
        print(fileName)
        fileJson = open(self.fileName, 'r')
        textJson = fileJson.read()
        convert = json.loads(textJson)
        return convert

    def readJSTParameter(self, fileName, parameter):
        convert = self.readJsonText(fileName)
        return convert[parameter]

    def readAllParameters(self):
        convert = {}
        if os.path.isfile(self.fileName):
            convert = self.readJsonText(self.fileName)
        else:
            convert = self.writePrefs()
        return convert

    def prefsFile(self):
        userName = self.getUser()
        fileName = path + '/animUI_prefs/animUIPrefs_' + userName + '.json'
        return fileName

    def writePrefs(self):
        side     = self.getDockATside()
        winState = self.getWindowState()
        tweenCB  = self.getTweenCBState()
        pref     = {'winState':winState, 'dockAT_side':side, 'tweenCBState':tweenCB}

        jsonRoot = json.dumps(pref, sort_keys=True, indent=4, separators=(',', ': '))

        print('Writing preferences ...')
        fileJson = open(self.fileName, 'w')
        fileJson.write(jsonRoot)
        fileJson.close()
        print('>> Preferences saved')

    # GET PREFERENCES
    def getWindowState(self):
        state = 'window'

        for obj in ["animUI_Window", "animUI_Window_dock", "animUI_tab"]:
            if cmds.window(obj, ex=True):
                state = 'window'
            elif cmds.dockControl(obj, ex=True):
                state = 'dockAT'
            elif cmds.layout(obj, ex=True):
                state = 'dockCB'
        if not state and os.path.isfile(self.fileName):
            state = self.readJSTParameter(self.fileName, 'winState')
        return state

    def getDockATside(self):
        myWindow = 'animUI_Window'
        side = 'right'
        if cmds.dockControl(myWindow + '_dock', exists=True):
            side = cmds.dockControl(myWindow + '_dock', q=True, area=True)
        else:
            if os.path.isfile(self.fileName):
                side = self.readJSTParameter(self.fileName, 'dockAT_side')
            else:
                side = 'right'
        return side

    def getTweenCBState(self):
        tweenCBState = 0
        if cmds.checkBox('animUI_tweenCB', q=True, ex=True):
            tweenCBState = cmds.checkBox('animUI_tweenCB', q=True, v=True)
        else:
            if os.path.isfile(self.fileName):
                tweenCBState = self.readJSTParameter(self.fileName, 'tweenCBState')
            else:
                tweenCBState = 0
        return tweenCBState