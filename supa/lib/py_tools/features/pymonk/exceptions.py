from smks_core.src.pymonk.core.exceptions import PymonkException


class NoAssetError(PymonkException): pass


class MoreThaOneLimbError(PymonkException): pass


class MoreThaOneAnimError(PymonkException): pass


class GraphFocusError(PymonkException): pass


class NotInitialiazedJobError(PymonkException): pass


class MissingDialogError(PymonkException): pass
