

class AbstractLimb(object):
    def __init__(self):
        super(AbstractLimb, self).__init__()

    @property
    def name(self):
        return self.__class__.__name__


class CenterLimb(AbstractLimb):
    def __init__(self):
        super(CenterLimb, self).__init__()
        self.side = 'Center'


class SideLimb(AbstractLimb):
    def __init__(self):
        super(SideLimb, self).__init__()
        self.side = 'Left'
