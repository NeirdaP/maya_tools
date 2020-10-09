import json
import os
import glob
import getpass
import pickle
import shutil


class SplGeneralUt(object):
    def __init__(self):
        super(SplGeneralUt, self).__init__()

    # GET USER
    def get_user(self):
        return getpass.getuser()

    # GET PROJECT
    def get_folders(self, filePath):
        os.chdir(filePath)
        allFiles = []

        for folder in os.listdir("."):
            if os.path.isdir(folder):
                allFiles.append(folder)
        return allFiles

    def get_files_from_path(self, path, extension):
        files = path + '/*.' + extension
        return glob.glob(files)

    # JSON FILE
    def write_pose(self, data, filePath):
        self.write_JSONfile(data, filePath)

    def write_JSONfile(self, data, fileName):
        jsonRoot = json.dumps(
            data, sort_keys=True, indent=4, separators=(',', ': '))
        fileJson = open(fileName, 'w')
        fileJson.write(jsonRoot)
        fileJson.close()

    def read_JSONParameter(self, filePath, parameter):
        convert = self.read_JSONfile(filePath)
        return convert[parameter]

    def read_JSONfile(self, fileName):
        if not os.path.isfile(fileName):
            raise NameError("fileName '{}' does not exist.".format(fileName))

        fileJson = open(fileName, 'r')
        textJson = fileJson.read()
        convert = json.loads(textJson)
        return convert

    # PROJECT FOLDERS
    def check_folderEx(self, filePath, project):
        projectDir = filePath + '/' + project
        if os.path.exists(projectDir):
            return 1
        else:
            return 0

    def create_projectFolder(self, filePath, project):
        projectDir = filePath + '/' + project
        self.create_folder(projectDir)

    def create_folder(self, folderpath):
        if not os.path.exists(folderpath):
            os.makedirs(folderpath)

    # FILES
    def check_fileEx(self, filePath):
        ex = 0
        if os.path.isfile(filePath):
            ex = 1
        return ex

    def copy_file(self, path_source, path_dest):
        if self.check_fileEx(path_dest):
            return False
        else:
            shutil.copyfile(path_source, path_dest)

    # RENAME FILE
    def rename_file(self, filePath, oldFile, newFile):
        oldDir = filePath + '/' + oldFile
        newDir = filePath + '/' + newFile
        if os.path.exists(oldDir):
            os.rename(oldDir, newDir)

    # DELETE FILE
    def delete_file(self, file):
        if os.path.exists(file):
            os.remove(file)

    # BINARY FILES
    def write_binF(self, data, filePath):
        output_file = open(filePath, 'wb')
        pickle.dump(data, output_file, pickle.HIGHEST_PROTOCOL)
        output_file.close()

    def read_binF(self, filePath):
        myList = []
        if self.check_fileEx(filePath):
            input_file = open(filePath, 'rb')
            myList = pickle.load(input_file)
            input_file.close()

        return myList
