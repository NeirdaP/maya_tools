from enum import Enum

PROJECT_NAME = 'JOBS'

class SubDataKey:
    PRIORITY = 'priority'

class Priority(Enum):
    """Enum for JOBS Kitsu dict data keys"""
    CAMARADE = 'Camarade'
    METIER = 'Metier'
    SECONDARY = 'Secondary'
