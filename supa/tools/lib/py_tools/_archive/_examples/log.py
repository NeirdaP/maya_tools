#!/usr/bin/env python
# -*- coding: utf-8 -*-

import logging
import os
import traceback
# from logging.handlers import RotatingFileHandler


g_logger = None


def wipe_previous_log_file(log_file_path):
    try:
        print "Trying to delete file: {}".format(log_file_path)
        os.remove(log_file_path)
    except Exception:
        print "Unable to delete file: {}".format(log_file_path)
        traceback.print_exc()
        pass


def __create_logger():
    print 'Creating logger...\n'
    # création de l'objet logger qui va nous servir à écrire dans les logs
    logger = logging.getLogger()
    # on met le niveau du logger à DEBUG, comme ça il écrit tout
    # logger.setLevel(logging.DEBUG)

    # création d'un formateur qui va ajouter le temps, le niveau
    # de chaque message quand on écrira un message dans le log
    formatter = logging.Formatter(
        '%(asctime)s :: %(levelname)s :: %(message)s')
    # création d'un handler qui va rediriger une écriture du log vers
    # un fichier en mode 'append', avec 1 backup et une taille max de 1Mo
    log_file_path = os.path.join(
        'E:',
        os.path.sep,
        'system',
        'profiles',
        'simonreynaud.SUPAMONKS',
        '_scripts',
        'suparig',
        'supa.tools.lib.py_tools',
        'activity.log')

    wipe_previous_log_file(log_file_path)

    file_handler = logging.handlers.RotatingFileHandler(
        log_file_path,
        'a', 1000000, 1)
    # on lui met le niveau sur DEBUG, on lui dit qu'il doit utiliser
    # le formateur créé précédement et on ajoute ce handler au logger.
    # file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # création d'un second handler qui va rediriger chaque écriture de log
    # sur la console
    # stream_handler = logging.StreamHandler()
    # stream_handler.setLevel(logging.DEBUG)
    # logger.addHandler(stream_handler)

    logger.info('logger created: {}'.format(logger))
    logger.info('log_file_path: {}'.format(log_file_path))

    return logger


def test():
    # Après 3 heures, on peut enfin logguer
    # Il est temps de spammer votre code avec des logs partout :
    logger = __create_logger()
    logger.info('Hello')
    logger.warning('Testing %s', 'foo')


def get_logger():
    global g_logger
    if not g_logger:
        g_logger = __create_logger()
    return g_logger
