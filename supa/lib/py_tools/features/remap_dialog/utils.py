from smks_core.src.logging import LOGGER, get_


def remap_dict_is_valid(remap_dict, missing_influences):
    LOGGER.info('Checking if remap_dict is valid...')
    result = all([_ in remap_dict.keys() for _ in missing_influences])
    LOGGER.info(f'{get_(1)}result: {result}')

