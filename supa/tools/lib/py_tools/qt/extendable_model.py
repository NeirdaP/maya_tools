"""Extendable Model."""
print 'extendable_model module loaded.'

SPACE = ' ' * 4


class ExtendableModel(object):
    """Extendable Model."""

    def __init__(self):
        """Constructor."""
        super(ExtendableModel, self).__init__()

    def extend_model(self, new_model):
        """Extend Model."""
        for key, value in new_model.__dict__.iteritems():
            if key not in self.__dict__.iterkeys():
                self.__dict__[key] = value
        return True
