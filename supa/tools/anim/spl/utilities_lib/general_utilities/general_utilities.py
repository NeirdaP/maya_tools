import getpass
import json
import os
import glob
import pickle

class general_utilities:
    ### CHECK ###
    def check_fileExists(self, path):
        return os.path.isfile(path)

    ### GET ###
    def get_user(self):
        return getpass.getuser()

    def get_allFiles(self, folderPath, extension):
        files = folderPath + '/*.' + extension
        return glob.glob(files)

    def get_folders(self, folderPath):
        os.chdir(folderPath)
        allFolders = []

        for folder in os.listdir("."):
            if os.path.isdir(folder):
                allFolders.append(folder)
        return allFolders

    ### READ ###
    def read_JsonText(self, fileName):
        fileJson = open(fileName, 'r')
        textJson = fileJson.read()
        convert  = json.loads(textJson)
        return convert
    def read_JSTParameter(self, fileName, parameter):
        convert = self.read_JsonText(fileName)
        return convert[parameter]

    def read_pyFile(self, filePath):
        file_ =  open(filePath, 'r')
        return file_.readlines()[0]
    def read_pyFileData(self, filePath):
        text = self.read_pyFile(filePath)

    def read_binF(self, filepath):
        if self.check_fileExists(filepath):
            input_file = open(filepath, 'rb')
            myList = pickle.load(input_file)
            input_file.close()
        return myList

    ## WRITE ###
    def write_JsonText(self, lbl, data, fileName):
        jsonRoot = json.dumps(data, sort_keys=True, indent=4, separators=(',', ': '))

        print('\nWriting preferences ...')
        fileJson = open(fileName, 'w')
        fileJson.write(jsonRoot)
        fileJson.close()
        print('>> ' + lbl + ' saved to : ', fileName)

    def write_pyFile(self, text, filePath):
        file_ = open(filePath, 'w')
        file_.write(text)
        file_.close()