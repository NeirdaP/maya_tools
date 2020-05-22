import logging
import maya.cmds as mc

SPACE = ' ' * 4


def add_cores(items):
    mc.select(cl=True)
    duplicate_items = []
    locators = []
    for item in items:
        name_parts = item.split('_')

        core_name_parts = list(name_parts)
        core_name_parts.insert(1, 'core')

        locator_name_parts = list(name_parts)
        locator_name_parts[1] = 'loc'

        locator = mc.spaceLocator(n='_'.join(locator_name_parts))[0]
        locators.append(locator)
        matrix = mc.xform(item, q=True, ws=True, matrix=True)

        logging.info('Applying {} matrix to {}...'.format(item, locator))
        mc.select(cl=True)
        mc.xform(locator, ws=True, matrix=matrix)
        duplicate_item = mc.duplicate(item, rr=True, name='_'.join(
            core_name_parts))[0]
        logging.info('{}- {}'.format(SPACE, duplicate_item))
        duplicate_items.append(duplicate_item)
    logging.info('items ({})'.format(len(items)))
    logging.info('duplicate_item ({})'.format(len(duplicate_item)))
    logging.info('locators ({})'.format(len(locators)))

    logging.info('Parenting items...')
    for item, duplicate_item, locator in zip(items, duplicate_items, locators):
        logging.info('{}- item: {}'.format(SPACE, item))
        logging.info('{}- duplicate_item: {}'.format(SPACE, duplicate_item))
        logging.info('{}- locator: {}'.format(SPACE, locator))
        logging.info('')

        for i, obj in enumerate([item, duplicate_item]):
            mc.parent(obj, locator, a=True)
            for channel in 'trs':
                for axis in 'xyz':
                    value = 0
                    if channel == 's':
                        value = 1
                        if i:
                            value = .5
                    mc.setAttr('{}.{}{}'.format(obj, channel, axis), value)
