import getpass
import json
import os
import glob

class animUI_generalUtilities:
    def check_fileExists(self, path):
        return os.path.isfile(path)

    def check_folderExists(self, path):
        return os.path.exists(path)

    def create_folder(self, path):
        if not self.check_folderExists(path):
            os.makedirs(path)

    def get_user(self):
        return getpass.getuser()

    def get_allFiles(self, folderPath, extension):
        files = folderPath + '\\*.' + extension
        return glob.glob(files)

    def get_allFolders(self, filePath):
        os.chdir(filePath)
        allFolders = []

        for folder in os.listdir("."):
            if os.path.isdir(folder):
                allFolders.append(folder)
        return allFolders

    def read_JSTParameter(self, fileName, parameter):
        convert = self.read_JsonText(fileName)
        return convert[parameter]

    def read_JsonText(self, fileName):
        fileJson = open(fileName, 'r')
        textJson = fileJson.read()
        convert  = json.loads(textJson)
        return convert

    def write_JsonText(self, data, fileName):
        jsonRoot = json.dumps(data, sort_keys=True, indent=4, separators=(',', ': '))

        print('\nWriting preferences ...')
        fileJson = open(fileName, 'w')
        fileJson.write(jsonRoot)
        fileJson.close()
        print('>> Preferences saved to : ', fileName)

    def write_pyFile(self, text, filePath):
        file_ = open(filePath, 'w')
        file_.write(text)
        file_.close()

    def read_pyFile(self, filePath):
        file_ =  open(filePath, 'r')
        return file_.readlines()[0]

    def read_pyFileData(self, filePath):
        text = self.read_pyFile(filePath)

