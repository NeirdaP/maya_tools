"""Extendable Model."""
import logging

SPACE = ' ' * 4


class ExtendableModel(object):
    """Extendable Model."""

    def __init__(self):
        """Constructor."""
        super(ExtendableModel, self).__init__()

        logger = logging.getLogger('ExtendableModel.__init__')
        logger.setLevel(logging.INFO)

        logger.debug('New model initialized:')
        logger.debug('{} {}'.format(SPACE, self))

    def extend_model(self, new_model):
        """Extend Model."""
        logger = logging.getLogger('ExtendableModel.extend_model')
        logger.setLevel(logging.INFO)

        # update dict
        logger.debug(
            'Parsing new_model {} parameters...'.format(new_model))
        new_parameters = []
        for key, value in new_model.__dict__.iteritems():
            logger.debug('{}{}: {}'.format(SPACE, key, value))
            if key not in self.__dict__.iterkeys():
                logger.debug(
                    '{}Adding new key {} to model dict...'.format(
                        SPACE * 2, key))
                self.__dict__[key] = value
                new_parameters.append(key)

        amount = len(new_parameters)
        if amount:
            plural = False
            if amount > 1:
                plural = True
            logger.debug(
                'Successfully added {} new_parameter{} from model {}'.format(
                    amount, 's' * plural, new_model))
            for p in new_parameters:
                logger.debug('{}- {}: {}'.format(SPACE, p, self.__dict__[p]))
        else:
            logger.debug(
                'No new parameter to add from model {}.'.format(new_model))
        return True
