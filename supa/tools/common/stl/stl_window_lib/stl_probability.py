from random import randint

from stl_window_lib.stl_textEdit import stl_textEdit

class stl_probability:
    def add_toList(self, listVar, var, value):
        for i in range(value):
            listVar.append(var)
        return listVar

    def define_randChoice(self, total):
        choice = randint(0, total-1)
        return choice

    def define_emotion(self):
        happy = 1
        sad   = 2
        total = happy + sad

        list_prob = []

        self.add_toList(list_prob, 'happy', happy)
        self.add_toList(list_prob, 'sad', sad)

        choice = self.define_randChoice(total)
        return list_prob[choice]

    def define_fileType(self):
        text = 0
        meme = 2
        gif  = 1
        total = text + meme + gif

        list_prob = []

        #self.add_toList(list_prob, 'text', text)
        list_prob = self.add_toList(list_prob, 'meme', meme)
        list_prob = self.add_toList(list_prob, 'gif', gif)

        choice = self.define_randChoice(total)
        return list_prob[choice]

    def get_test(self):
        emot = self.define_emotion()
        typ  = self.define_fileType()
        print(('emot :', emot, '\ntype :', typ))

        path_text = stl_textEdit().define_pathText()
        data      = stl_textEdit().read_JsonText(path_text)
        print(data)