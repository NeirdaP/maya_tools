
class Data(object):

    def __init__(self):
        self._nodes = []
        self._observers = []

    def add_observer(self, obs):
        self._observers.append(obs)

    def create_node(self, node_name):
        self._nodes.append(node_name)
        # do stuff

        for obs in self._observers:
            obs('node_created', node_name, self)


class View(object):

    def __init__(self):
        self._data = None
        self._observers = []

    def set_data(self, data):
        self._data = data
        self._data.add_observer(self.handle_node_created)

    def handle_node_created(self, event_name, node_name, data_inst):
        print('a new node has been created {}'.format(node_name))


if __name__ == '__main__':
    data = Data()
    view = View()

    view.set_data(data)

    data.create_node(node_name='tralala')
