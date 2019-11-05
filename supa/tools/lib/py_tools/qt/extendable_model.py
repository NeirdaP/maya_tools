"""Extendable Model."""
print 'extendable_model module'
import logging

SPACE = ' ' * 4

class ExtendableModel(object):
    """Extendable Model."""

    def __init__(self):
        """Constructor."""
        super(ExtendableModel, self).__init__()

        logging.debug('New model initialized:')
        logging.debug('{} {}'.format(SPACE, self))

    def extend_model(self, new_model):
        """Extend Model."""
        # update dict
        logging.debug(
            'Parsing new_model {} parameters...'.format(new_model))
        new_parameters = []
        for key, value in new_model.__dict__.iteritems():
            logging.debug('{}{}: {}'.format(SPACE, key, value))
            if key not in self.__dict__.iterkeys():
                logging.debug(
                    '{}Adding new key {} to model dict...'.format(
                        SPACE * 2, key))
                self.__dict__[key] = value
                new_parameters.append(key)

        amount = len(new_parameters)
        if amount:
            plural = False
            if amount > 1:
                plural = True
            logging.debug(
                'Successfully added {} new_parameter{} from model {}'.format(
                    amount, 's' * plural, new_model))
            for p in new_parameters:
                logging.debug('{}- {}: {}'.format(SPACE, p, self.__dict__[p]))
        else:
            logging.debug(
                'No new parameter to add from model {}.'.format(new_model))
        return True
