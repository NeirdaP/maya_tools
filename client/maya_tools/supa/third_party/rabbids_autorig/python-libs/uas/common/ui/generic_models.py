"""
Simplify the use of Tree and Table Models in a generic fashion.
Those models relies on the class ItemStruct which describes the columns and the behavior to adopt on different qt roles.
"""

from uas.common.ui.qt_abstraction import QAbstractTableModel, Qt, QModelIndex, QAbstractItemModel

class RoleDesc ( object ):

    def __init__ ( self, role, attrname, callback=None ):
        self.roles = {}
        self.add_role(role, attrname, callback)

    def add_role(self, role, attrname, callback=None):
        self.roles[role] = {
            'attrname': attrname,
            'callback': callback
        }
        return self



class ItemStruct ( object ):
    """
    Describes the columns of the models and the action to take on qt events/roles.

    .. code:: python

        model_spec = ItemStruct ( )
        model_spec.append_column ( "Cast",
                                   ItemStruct.build_role ( Qt.DisplayRole, "name" ).build_role ( Qt.BackgroundColorRole, "color" ),
                                   None,
                                   Qt.ItemIsSelectable | Qt.ItemIsEnabled )
        model_spec.append_column ( "Vertigo",
                                   ItemStruct.build_role ( Qt.BackgroundColorRole, "vertigo" ),
                                   None,
                                   Qt.ItemIsEnabled )

    """
    def __init__(self):
        self.columns = list ()

    def append_column ( self,
                        column_name,
                        data_roles,
                        setData_roles,
                        flags ):
        """
        Append a column.

        :param str column_name: Name of the new column, which will appear on header.
        :param RoleDesc data_roles: eg: Item_struct.build_role(Qt.DisplayRole, 'shotname').add_role(Qt.CheckStateRole, 'checked')
        :param RoleDesc setData_roles: eg: Item_struct.build_role(Qt.CheckStateRole, 'checked', None)
        :param flags: Item flags. eg: ( Qt.ItemIsSelectable | Qt.ItemIsEnabled | Qt.ItemIsEditable )
        """

        if data_roles is None:
            data_roles = {}
        for role, role_desc in data_roles.roles.items ( ):
            if role_desc['callback'] is None:
                role_desc['callback'] = self._gen_getter()

        if setData_roles is not None:
            for role, role_desc in setData_roles.roles.items ( ):
                if role_desc['callback'] is None:
                    role_desc['callback'] = self._gen_setter()

        if flags is None:
            flags = Qt.NoItemFlags

        self.columns.append ( {
            'data_roles' : data_roles,
            'setData_roles' : setData_roles,
            'flags' : flags,
            'header' : column_name
        } )

    @staticmethod
    def build_role ( role, attrname, callback=None ):
        """
        Create a RoleDesc. Can be chained. eg Item_struct.build_role(Qt.DisplayRole, 'shotname').add_role(Qt.CheckStateRole, 'checked')

        :param role: The role eg: Qt.DisplayRole, Qt.CheckStateRole.
        :param str attrname: The key in the models datas.
        :param callback: An optionnal function called when accessing or setting the data. If none provided a simple getter/setter is called.
        :return: The new Role.
        :rtype: RoleDesc
        """
        return RoleDesc ( role, attrname, callback )

    def _gen_setter(self):
        def setter(item, attrname, value):
            item[attrname] = value
            return True
        return setter

    def _gen_getter(self):
        def getter ( item, attrname ):
            return item[attrname]
        return getter

    def header ( self, column ):
        return self.columns[column]['header']

    def flags ( self, column ):
        return self.columns[column]['flags']

    def num_columns ( self ):
        return len ( self.columns )

    def data ( self, column, role, item ):
        col_struct = self.columns[column]
        roles = col_struct[ 'data_roles' ].roles
        if role in roles:
            try:
                return roles[role]['callback'] ( item, roles[role]['attrname'] )
            except:
                pass


    def setData ( self, column, role, item, value ):
        col_struct = self.columns[column]
        roles = col_struct[ 'setData_roles' ].roles
        if role in roles:
            return roles[role]['callback'] ( item, roles[role]['attrname'], value )



class GenericTableModel ( QAbstractTableModel ):
    """
    A Generic table models.

    .. code:: python

        model_spec = ItemStruct ( )
        model_spec.append_column ( "Cast",
                                   ItemStruct.build_role ( Qt.DisplayRole, "name" ),
                                   None,
                                   Qt.ItemIsSelectable | Qt.ItemIsEnabled )
        model_spec.append_column ( "Vertigo",
                                   ItemStruct.build_role ( Qt.BackgroundColorRole, "vertigo" ),
                                   None,
                                   Qt.ItemIsEnabled )


        self.casting_tableModel = GenericTableModel ( model_spec )
        self.casting_tableModel.setup ( [ dict ( name = value1, vertigo = value2 ) ] )

    """
    def __init__ ( self, item_struct, parent = None ):
        QAbstractTableModel.__init__ ( self, parent )
        self.entries = list ( )
        self.item_struct = item_struct

    def setup ( self, datas ):
        """
        Sets the table data which is a list of dict which keys corresponds to the ones in ItemStruct.build_roles

        :param list[dict[T]] datas: list of dicts ( list of lines )
        """
        for data in datas:
            self.insertRow ( data )

    def flags ( self, index ):
        col = index.column ( )
        return self.item_struct.flags ( col )

    def headerData ( self, section, orientation, role ):
        if role == Qt.DisplayRole:
            return self.item_struct.header ( section )

    def rowCount ( self, parent ):
        return len ( self.entries )

    def columnCount ( self, parent ):
        return self.item_struct.num_columns ( )

    def data ( self, index, role ):
        row = index.row ( )
        col = index.column ( )
        item = self.entries[ row ]
        return self.item_struct.data ( col, role, item )

    def setData ( self, index, value, role = Qt.EditRole ):
        row = index.row ( )
        col = index.column ( )
        item = self.entries[ row ]
        return self.item_struct.setData ( col, role, item, value )

    def insertRow ( self, item ):
        parent = QModelIndex ( )
        row = len ( self.entries )
        self.beginInsertRows ( parent, row, row )
        self.entries.insert ( row, item )
        self.endInsertRows ( )
        return True

    def clear ( self ):
        self.beginResetModel ( )
        self.entries = [ ]
        self.endResetModel ( )


class GenericTreeModel ( QAbstractItemModel ):
    """
    A Generic Tree Model.

    Similar to the GenericTableModel excet that the datas are not dict but Tree_data.

    .. code:: python

        root = mui.Tree_data ( "" )

        will_be_added_data = mui.Tree_data ( { "casting": "Will be added",
                                               "count"  : 0,
                                               "font"   : QFont ( "Helvetica [Cronyx]", 9, QFont.Bold ),
                                               "color"  : QColor ( 59, 203, 224 ), }, root )
        will_be_updated_data = mui.Tree_data ( { "casting": "Will be updated",
                                                 "count"  : 0,
                                                 "font"   : QFont ( "Helvetica [Cronyx]", 9, QFont.Bold ),
                                                 "color"  : QColor ( 59, 203, 224 ) }, root )

    """
    CMP_ROLE  = Qt.UserRole + 1000
    def __init__ ( self,
                   item_struct,
                   parent = None ):
        QAbstractItemModel.__init__ ( self, parent )
        self.root = Tree_data ( None, None )
        self.item_struct = item_struct

    def setup ( self, datas ):
        """
        Sets the tree data which is a list of dict which keys corresponds to the ones in ItemStruct.build_roles

        :param list[dict[T]] datas: list of dicts ( list of lines )
        """
        # Setup all the tree, datas is the root item with all its children.
        self.beginInsertRows(QModelIndex (), 0, 1)
        self.root = datas
        self.endInsertRows()

    def flags ( self, index ):
        col = index.column ( )
        return self.item_struct.flags ( col )

    def headerData ( self, section, orientation, role ):
        if role == Qt.DisplayRole:
            return self.item_struct.header ( section )

    def index(self, row, column, parentIndex):
        if not self.hasIndex(row, column, parentIndex):
            return QModelIndex()

        if not parentIndex.isValid():
            parentItem = self.root
        else:
            parentItem = parentIndex.internalPointer()

        childItem = parentItem.children[row]
        if childItem:
            return self.createIndex(row, column, childItem)
        return QModelIndex()

    def parent(self, index):
        if not index.isValid():
            return QModelIndex()

        childItem = index.internalPointer()
        parentItem = childItem.parentItem
        if parentItem == self.root:
            return QModelIndex()
        return self.createIndex(parentItem.row(), 0, parentItem)

    def rowCount(self, index):
        if index.column() > 0:
            return 0
        if not index.isValid():
            item = self.root
        else:
            item = index.internalPointer()
        if item:
            return len ( item.children )

        return 0


    def columnCount ( self, parent ):
        return self.item_struct.num_columns ( )

    def data (self, index, role):
        if not index.isValid():
            return
        item = index.internalPointer()
        return self.item_struct.data ( index.column (), role, item.data )


    def setData ( self, index, value, role = Qt.EditRole ):
        if not index.isValid():
            return
        item = index.internalPointer()
        col = index.column ( )

        return self.item_struct.setData ( col, role, item.data, value )

    def insertRow(self, row, data, parent_item ):
        parentIndex = self.match(QModelIndex(), GenericTreeModel.CMP_ROLE, parent_item )
        if len ( parentIndex ) == 1:
            parentIndex = parentIndex[0]
        else:
            parentIndex = self.index( 0, 0, QModelIndex () )

        self.beginInsertRows(parentIndex, row, row + 1)
        item = Tree_data ( data, parent_item )
        self.endInsertRows()

        return item


    def append_data ( self, data, parent = None ):
        if parent is None:
            parent = self.root
        row = len ( parent.children )
        item = self.insertRow ( row, data, parent )

        return item


    """def removeRows(self, row, count, parentIndex=None):
        self.beginRemoveRows(parentIndex, row, row + count - 1)
        if not parentIndex:
            parentIndex = QModelIndex()
            parentItem = self.rootItem
        else:
            parentItem = parentIndex.internalPointer()

        for k in range(row, row + count):
            parentItem.removeChild(k)
        self.endRemoveRows()
        return True"""

    def clear ( self ):
        self.beginResetModel ( )
        self.root.children = list ()
        self.endResetModel ( )


class Tree_data ( object ):
    def __init__ ( self, data, parent = None ):
        self.data = data
        self.parentItem = parent
        self.children = []
        if parent is not None:
            self.parentItem.children.append ( self )

    def row(self):
        if self.parentItem:
            return self.parentItem.children.index(self)

        return 0