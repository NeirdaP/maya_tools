import inspect
import os

from stl_window_lib.stl_generalUtilities import stl_generalUtilities as gut

filePath  = inspect.getsourcefile(lambda: 0)
path      = os.path.dirname(os.path.abspath(filePath))
pathClean = path.replace('\\', '/')

class stl_countUse:
    def __init__(self):
        self.user = gut().get_user()
        self.time_actual = gut().get_hour().replace('h','')

        self.path_user = pathClean.replace('stl_window_lib', 'stl_user_lib/' + self.user + '_useCount.json')

    def define_defaultData(self):
        data = {self.user : [self.time_actual, 1]}
        return data

    def write_defaultData(self):
        if not os.path.isfile(self.path_user):
            gut().write_JsonText(self.define_defaultData(), self.path_user)
            print((self.path_user))

    def read_userData(self):
        file_data = gut().read_JsonText(self.path_user)
        state = 1
        try:
            file_user = file_data[self.user]
            time_last = file_user[0].replace('h', '')
            time_next = str(int(time_last) + 1)
            count     = file_user[1]
            if time_last == self.time_actual:
                if count < 3:
                    data_new = {self.user : [time_last, count + 1]}
                    #print('New data : ', data_new)
                    gut().write_JsonText(data_new, self.path_user)
                elif count >= 3:
                    #print('Stop procrastinating')
                    state = 0

            else:
                print('Reset Count')
                time_new = self.time_actual
                data_new = {self.user: [time_new, 1]}
                #print('New data : ', data_new)
                gut().write_JsonText(data_new, self.path_user)

        except:
            print(('No data for user : ', self.user))
            self.write_defaultData()

        return state
