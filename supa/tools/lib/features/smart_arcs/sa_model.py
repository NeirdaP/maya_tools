"""Smart Arcs Model."""
import pprint

class SmartArcsModel(object):
    """Smart Arc Object."""

    def __init__(self):
        """Constructor."""
        super(SmartArcsModel, self).__init__()

        self.center_loc = None

    def print_model(self):
        """Print Model."""
        logging.debug('SmartArcsModel: {}'.format(self))
        pprint.pprint(self.__dict__)
