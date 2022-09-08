

class ReleaseAutoMonk():
    '''
    Function that creates a release with current time
    '''

    def __init__(self):
        print("\nInit.")

    def get_release_time(self):
        from time import gmtime, strftime
        current_time_offset = 2
        hourInt = int(strftime("%H", gmtime())) + current_time_offset
        hourStr = str(hourInt)
        release_time = strftime("%Y-%m-%d_" + hourStr + "-%M-%S", gmtime())

        return release_time

    def check_path_exists(self, path):
        import os
        if os.path.exists(path):
            print("'" + path + "' exists\n")
            return 1
        else:
            print("'" + path + "' doesn't exist\n")
            return 0

    def create_release_folder(self):
        work_folder = r'E:/system/profiles/simonreynaud.SUPAMONKS/scripts/automonk/mel/releaseAutoMonk.py'
        backup_folder = r'E:/system/profiles/simonreynaud.SUPAMONKS/scripts/amBackup/'
        release_folder = backup_folder + 'am'

        release_time = self.get_release_time()
        print("release_time: " + release_time)

        release_file = release_folder + "_" + release_time
        print("release_file: " + release_file)

        print("checking if folders exist...")

        print("checking if backup_folder...")
        if self.check_path_exists(backup_folder):
            print("checking if release_file...")
            if self.check_path_exists(release_file):

                print("creating")
