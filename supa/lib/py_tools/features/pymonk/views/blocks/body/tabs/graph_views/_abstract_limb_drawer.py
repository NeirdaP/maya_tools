from abc import abstractmethod


class _AbstractLimbDrawer(object):
    """
    Class that handles the drawing of a limbs and all of it's sub contents, and
    updates the models accordingly.
    Properties:
        - models
    Methods:

    """
    def __init__(self):
        super(_AbstractLimbDrawer, self).__init__()
        self._model = None

    @property
    def model(self):
        return self._model

    def set_model(self, model):
        self._model = model

    @abstractmethod
    def draw(self):
        pass
