import json
import getpass
import time
import os
from qtpy import QtCore, QtGui, QtWidgets


class stl_generalUtilities:
    def get_user(self):
        return getpass.getuser()

    def get_hour(self):
        tmps = time.strftime("%Hh")
        return tmps

    def get_hourValue(self):
        hour = self.get_hour()
        return hour.replace('h','')

    def read_JsonText(self, fileName):
        fileJson = open(fileName, 'r')
        textJson = fileJson.read()
        convert = json.loads(textJson)
        return convert

    def write_JsonText(self, data, fileName):
        jsonRoot = json.dumps(data, sort_keys=True, indent=4, separators=(',', ': '))

        try:
            os.makedirs(os.path.dirname(fileName))
        except OSError:
            pass
        fileJson = open(fileName, 'w')
        fileJson.write(jsonRoot)
        fileJson.close()

    def get_allFiles(self, path):
        os.chdir(path)
        all_files = []

        for f in os.listdir("."):
            if not 'Thumb' in f:
                all_files.append(f)
        return all_files

    def set_font(self, wid, size):
        font = QtGui.QFont()
        font.setPixelSize(size)
        wid.setFont(font)

    def default_userValues(self):
        return {self.get_user() : [self.get_hourValue(), 0]}

    def check_fileExists(self, path):
        if os.path.isfile(path):
            data = self.read_JsonText(path)
        else:
            self.write_JsonText(self.default_userValues(), path)
            data = self.read_JsonText(path)
