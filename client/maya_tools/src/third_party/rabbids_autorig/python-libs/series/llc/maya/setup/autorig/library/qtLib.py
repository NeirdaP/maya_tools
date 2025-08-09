## Author : Juline BRETON ##
############ WIP ###########

from uas.common.ui.qt_abstraction import load_ui, Qt, QTreeWidgetItem, QIcon
import os
import maya.cmds as mc

def shiftExpand(qTreeWidget, item):
    print 'TO DO'

def shiftPressEvent(event):
    if (event.key() == Qt.Key_Shift and currentIndex().column() == 0):
        print 'toto'

## exemple NET : ave espace

def keyPressEvent(self, event):
    if (event.key() == QtCore.Qt.Key_Space and self.currentIndex().column() == 0):
        shift = event.modifiers() & QtCore.Qt.ShiftModifier
        if shift:
            self.expand_all(self.currentIndex())
        else:
            expand = not (self.isExpanded(self.currentIndex()))
            self.setExpanded(self.currentIndex(), expand)

# ---------------------------------------------------------------------------
def expand_all(self, index):
    """
    Expands/collapses all the children and grandchildren etc. of index.
    """
    expand = not (self.isExpanded(index))
    if not expand:  # if collapsing, do that first (wonky animation otherwise)
        self.setExpanded(index, expand)
    childCount = index.internalPointer().get_child_count()
    self.recursive_expand(index, childCount, expand)
    if expand:  # if expanding, do that last (wonky animation otherwise)
        self.setExpanded(index, expand)

# ---------------------------------------------------------------------------
def recursive_expand(self, index, childCount, expand):
    """
    Recursively expands/collpases all the children of index.
    """
    for childNo in range(0, childCount):
        childIndex = index.child(childNo, 0)
        if expand:  # if expanding, do that first (wonky animation otherwise)
            self.setExpanded(childIndex, expand)
        subChildCount = childIndex.internalPointer().get_child_count()
        if subChildCount > 0:
                self.recursive_expand(childIndex, subChildCount, expand)