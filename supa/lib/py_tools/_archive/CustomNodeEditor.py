from qtpy import QtWidgets, QtGui, QtCore


class NodeEditor(QtWidgets.QWidget):
    def __init__(self):
        super(NodeEditor, self).__init__()

        self.setWindowTitle("Custom Node Editor")
        self.setGeometry(100, 100, 800, 600)

        self.initUI()

    def initUI(self):
        # Create a layout for the main window
        layout = QtWidgets.QVBoxLayout()
        self.setLayout(layout)

        # Create a QGraphicsView widget for the node graph
        self.graphicsView = QtWidgets.QGraphicsView(self)
        layout.addWidget(self.graphicsView)

        # Create a QGraphicsScene to hold the nodes and connections
        self.scene = QtWidgets.QGraphicsScene()
        self.graphicsView.setScene(self.scene)

        # Create a sample node
        sample_node = Node("Sample Node")
        self.scene.addItem(sample_node)

        # Create a sample connection
        connection = Connection()
        self.scene.addItem(connection)

        # Center the view on the scene
        self.graphicsView.setSceneRect(self.scene.itemsBoundingRect())


class Node(QtWidgets.QGraphicsRectItem):
    def __init__(self, name):
        super(Node, self).__init__()

        self.setRect(0, 0, 150, 50)
        self.setFlag(QtWidgets.QGraphicsItem.ItemIsMovable)

        self.name = name
        self.label = QtWidgets.QGraphicsTextItem(name, self)
        self.label.setDefaultTextColor(QtGui.QColor(255, 255, 255))

        self.setPos(100, 100)


class Connection(QtWidgets.QGraphicsPathItem):
    def __init__(self):
        super(Connection, self).__init__()

        self.setFlag(QtWidgets.QGraphicsItem.ItemIsSelectable)

        # Define the path for the connection
        path = QtGui.QPainterPath()
        path.moveTo(0, 0)
        path.lineTo(50, 0)
        self.setPath(path)

        self.setPen(QtGui.QPen(QtGui.QColor(255, 255, 255), 2, QtCore.Qt.SolidLine))


# Create the node editor window
node_editor = NodeEditor()
node_editor.show()

