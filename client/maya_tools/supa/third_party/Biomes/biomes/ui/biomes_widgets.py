import re

from qtpy import QtWidgets, QtGui, QtCore
from biomes.utils import utils


class CustomValidator(QtGui.QIntValidator):

    def __init__(self, minimum, maximum, line_edit):
        super().__init__(minimum, maximum)
        self.line_edit = line_edit

    def validate(self, input, pos):
        if "." in input or "," in input:
            return self.Invalid
        return self.Intermediate

    def fixup(self, input):
        value = int(input)
        if value > self.top():
            value = self.top()
        self.line_edit.setText(str(value))
        self.line_edit.editingFinished.emit()


class CustomDoubleValidator(QtGui.QDoubleValidator):

    def __init__(self, minimum, maximum, decimals, line_edit):
        super().__init__(minimum, maximum, decimals)
        self.line_edit = line_edit

    def validate(self, input, pos):
        return self.Intermediate

    def fixup(self, input):
        value = float(input)
        if value > self.top():
            value = self.top()
        decimal = value - int(value)
        if decimal <= 0.0000001:
            value = int(value)
        self.line_edit.setText(str(value))
        self.line_edit.editingFinished.emit()


class FloatLineEdit(QtWidgets.QLineEdit):
    """
    A Line Edit accepting only digits
    You can drag horizontally to increase or decrease the value of line edit
    """
    def __init__(self,
                 default_value=0,
                 minimum=None,
                 maximum=None,
                 decimals=2,
                 multiplier=0.01,
                 draggable=False,
                 parent=None
                 ):
        """
        :param default_value: default value of line edit
        :param minimum: minimum value accepted by the line edit
        :param maximum: maximum value accepted by the line edit
        :param decimals: number of decimals (0 makes it an integer)
        :param multiplier: speed at which dragging will increase or decrease the value
        :param parent: parent widget
        """
        super().__init__(parent)
        long_max = 2147483647
        if minimum is None:
            minimum = - long_max
        if maximum is None:
            maximum = long_max
        self.draggable = draggable
        self.is_clicked = False
        self.is_dragging = False
        self.is_editing = False
        self.multiplier = multiplier
        self.ctrl_multiplier = multiplier / 10.0
        self.shift_multiplier = multiplier * 10.0
        self.current_multiplier = self.multiplier
        self.start_x_pos = 0
        self.start_value = default_value
        self.minimum = minimum
        self.maximum = maximum
        self.setText(default_value)
        if not decimals:
            validator = CustomValidator(minimum, maximum, self)
        else:
            validator = CustomDoubleValidator(minimum, maximum, decimals, self)
            validator.setNotation(QtGui.QDoubleValidator.StandardNotation)

        # Setting local to avoid scientific notation (like 3e^10)
        locale = QtCore.QLocale(QtCore.QLocale.English, QtCore.QLocale.UnitedStates)
        validator.setLocale(locale)
        self.setValidator(validator)

    def setText(self, text):
        """
        Override to convert int or float to string,
        :param int or float text: text
        """
        value = float(text)
        if value > self.maximum:
            value = self.maximum
        decimal = value - int(value)
        if decimal <= 0.0000001:
            value = int(value)
        super().setText(str(value))

    def text(self):
        """
        Override to convert the text from line edit to a float
        :return: line edit value
        :rtype: float
        """
        value = super().text()
        if value == "":
            value = 0
        return float(value)

    def mousePressEvent(self, e):
        super().mousePressEvent(e)
        if not self.draggable:
            return
        self.start_x_pos = e.pos().x()
        self.start_value = float(self.text())
        self.is_clicked = True

    def mouseMoveEvent(self, e):
        if not self.draggable:
            super().mouseMoveEvent(e)
            return
        if not self.is_editing:
            self.setCursor(QtCore.Qt.SizeHorCursor)
            if self.is_clicked:
                value_offset = (self.start_x_pos + e.pos().x()) * self.current_multiplier
                new_value = self.start_value + value_offset
                if new_value > self.maximum:
                    new_value = self.maximum
                elif new_value < self.minimum:
                    new_value = self.minimum
                self.setText(new_value)
                self.is_dragging = True
        else:
            super().mouseMoveEvent(e)

    def mouseReleaseEvent(self, e):
        super().mouseReleaseEvent(e)
        if not self.draggable:
            return
        if not self.is_dragging:
            self.is_editing = True
        self.is_clicked = False
        self.is_dragging = False

        self.setCursor(QtGui.QCursor(QtCore.Qt.IBeamCursor))

    def keyPressEvent(self, event):
        """
        Implement Shift drag and Ctrl drag
        Shift will go faster, Ctrl slower
        :param event: QEvent
        """
        if event.key() == QtCore.Qt.Key_Control:
            self.current_multiplier = self.ctrl_multiplier
        elif event.key() == QtCore.Qt.Key_Shift:
            self.current_multiplier = self.shift_multiplier
        super().keyPressEvent(event)

    def keyReleaseEvent(self, event):
        """
        Reset speed back to normal when Shift and Ctrl ar released
        :param event: QEvent
        """
        if not self.draggable:
            super().keyReleaseEvent(event)
            return
        if event.key() in (QtCore.Qt.Key_Control, QtCore.Qt.Key_Shift):
            self.current_multiplier = self.multiplier

        super().keyReleaseEvent(event)

    def focusOutEvent(self, event):
        super().focusOutEvent(event)
        if not self.draggable:
            return
        self.is_editing = False


class BaseButton(QtWidgets.QPushButton):
    """
    Base button for all Biomes buttons
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSizePolicy(QtWidgets.QSizePolicy.Maximum, QtWidgets.QSizePolicy.Maximum)


class NameItem(QtWidgets.QTableWidgetItem):
    """
    Item representing a name in a QTableWidget
    """
    def __init__(self, controller, main_window, name):
        super().__init__(name)
        self.controller = controller
        self.main_window = main_window
        self.name = name
        self.setTextAlignment(QtCore.Qt.AlignCenter)

    def name_changed(self):
        """
        Implement this when subclassing this
        Then connect the itemChanged signal of your QTabelWidget to this method
        """
        return


class NameLineEdit(QtWidgets.QLineEdit):
    """
    Called when editing a NameItem in a QTableWidget
    Implemented to match alignment of NameItem and setting a custom validator (see NameValidator)
    """
    def __init__(self, parent):
        super().__init__(parent)
        self.setAlignment(QtCore.Qt.AlignCenter)
        validator = NameValidator()
        self.setValidator(validator)


class NameDelegate(QtWidgets.QItemDelegate):
    """
    Delegate for name edition of a NameItem
    Calling NameLineEdit for edition
    """
    def createEditor(self, parent, option, index):
        return NameLineEdit(parent)


class NameValidator(QtGui.QValidator):
    """
    Validator to restrict user inputs
    Restrictions:
    - alphabetical characters
    - integers
    - underscores
    - Accepts spaces,but replace them by underscores when input is validated
    - The first character can't be an integer
    """
    def __init__(self):
        super().__init__()
        self.pattern = r"^(?=\s*$)|([a-zA-Z_])[a-zA-Z0-9_]*$"
        self.pattern_with_spaces = r"^[a-zA-Z_][a-zA-Z0-9_\s]*$"

    def validate(self, string, pos):
        if re.match(self.pattern, string):
            return QtGui.QValidator.Acceptable
        elif re.match(self.pattern_with_spaces, string):
            return QtGui.QValidator.Intermediate
        else:
            return QtGui.QValidator.Invalid

    def fixup(self, string):
        """
        This method is a Qt method
        It's supposed to return the fixed string, but this Pyside implementation
        of this method is bad and the result gets lost, so we set the text of the line edit directly
        :param str string: line edit content
        """
        return string.replace(" ", "_")


class MessageBox(QtWidgets.QMessageBox):
    """
    Base message box for displaying a message
    Does not trigger anything
    """
    def __init__(self, title="Message", text="Warning", parent=None):
        super().__init__(parent=parent)
        self.setWindowTitle(title)
        self.setText(text)
        if parent:
            try:
                self.setWindowIcon(parent.icon())
            except AttributeError:
                pass
        self.addButton(QtWidgets.QMessageBox.Ok)


class BaseConfirmDialog(QtWidgets.QMessageBox):
    """
    Base confirm dialog displaying a message with an ok button and a cancel button
    Implement on_ok_pressed (mandatory) and on_cancel_pressed method (optional)
    """
    def __init__(self,
                 title="Confirm",
                 label="Are you sure?",
                 parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setText(label)
        if parent:
            try:
                icon = parent.icon()
            except AttributeError:
                icon = parent.windowIcon()
            self.setWindowIcon(icon)
        self.addButton(QtWidgets.QMessageBox.No).clicked.connect(self._on_cancel_pressed)
        self.addButton(QtWidgets.QMessageBox.Yes).clicked.connect(self._on_ok_pressed)

    def _on_ok_pressed(self):
        raise NotImplementedError

    def _on_cancel_pressed(self):
        self.close()


class BaseInputDialog(QtWidgets.QDialog):
    """
    Base Input Dialog for Biomes inputs
    Implement on_ok_pressed (mandatory) and on_cancel_pressed method (optional)
    """
    def __init__(self, controller,
                 main_window,
                 title="Dialog",
                 label="Name",
                 default_text="",
                 select_text=False,
                 parent=None):
        super().__init__(parent)
        self.controller = controller
        self.main_window = main_window
        if parent:
            try:
                icon = parent.icon()
            except AttributeError:
                icon = parent.windowIcon()
            self.setWindowIcon(icon)
        self.setWindowTitle(title)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.layout().setSizeConstraint(QtWidgets.QLayout.SetFixedSize)
        self.error_message = QtWidgets.QLabel("")

        self.input_layout = QtWidgets.QHBoxLayout()
        self.buttons_layout = QtWidgets.QHBoxLayout()
        self.layout().addLayout(self.input_layout)
        self.layout().addLayout(self.buttons_layout)

        self.label = QtWidgets.QLabel(label)
        self.edit_line = QtWidgets.QLineEdit(default_text)
        if select_text:
            self.edit_line.selectAll()
        self.edit_line.setValidator(NameValidator())
        self.button_box = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        self.button_box.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        self.input_layout.addWidget(self.label)
        self.input_layout.addWidget(self.edit_line)
        self.buttons_layout.addWidget(self.button_box)

        self.button_box.accepted.connect(self._on_ok_pressed)
        self.button_box.rejected.connect(self._on_cancel_pressed)

    def _on_ok_pressed(self):
        """
        Triggered when ok button is pressed
        """
        raise NotImplementedError

    def _on_cancel_pressed(self):
        """
        Triggered when cancel button is pressed
        """
        self.close()

    def display_error_message(self, error_message):
        """
        Call this in _on_ok_pressed when input is not valid to display an error message
        :param str error_message: error message
        """
        self.layout().insertWidget(0, self.error_message)
        self.error_message.setText("<font color=orange> {} </font>".format(error_message))


class VisibilityCheckBox(QtWidgets.QCheckBox):
    """
    Base class for check boxes triggering visibilities
    Its appearance is changed in the biomes_css.py
    """
    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.main_window = main_window
        self.setObjectName("VisibilityCheckBox")
        self.table = parent
        self.visible_icon_path = utils.get_icon_path("visible.png")
        self.hidden_icon_path = utils.get_icon_path("hidden.png")
        self.setSizePolicy(QtWidgets.QSizePolicy.Maximum, QtWidgets.QSizePolicy.Maximum)
        self.clicked.connect(self.toggle_visibility)

    def toggle_visibility(self):
        pass


class SliderDelegate(QtWidgets.QStyledItemDelegate):
    """
    Slider delegate for QTableWidgets
    """
    def __init__(self, parent=None):
        super().__init__(parent)

    def paint(self, painter, option, index):
        # Create a slider widget and set its value to the data of the index
        slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        slider.setMinimum(0)
        slider.setMaximum(100)

        slider.setValue(index.data())
        slider.setGeometry(option.rect)

        # Draw the slider widget
        painter.save()
        painter.translate(option.rect.topLeft())
        slider.render(painter)
        painter.restore()

        # Draw the value of the slider as text in the center of the slider
        value_str = str(slider.value())
        font = QtGui.QFont('Arial', 10)
        painter.setFont(font)
        value_width = painter.fontMetrics().width(value_str)
        value_height = painter.fontMetrics().height()

        # Calculate the x-position of the text in the center of the slider
        text_x = option.rect.x() + (option.rect.width() - value_width) / 2

        # Calculate the y-position of the text in the center of the slider
        text_y = option.rect.y() + option.rect.height() / 2 + value_height / 2

        painter.drawText(text_x, text_y, value_str)

    def createEditor(self, parent, option, index):
        # Create a slider widget and set its value to the data of the index
        slider = QtWidgets.QSlider(QtCore.Qt.Horizontal, parent)
        slider.setMinimum(0)
        slider.setMaximum(100)
        slider.setValue(index.data())

        return slider

    def setEditorData(self, editor, index):
        value = index.data()
        editor.setValue(value)

    def setModelData(self, editor, model, index):
        value = editor.value()
        model.setData(index, value, QtCore.Qt.EditRole)


class TableWidget(QtWidgets.QTableWidget):

    """
    Base class for table widgets
    """
    def __init__(self, column_count=2, parent=None):
        super().__init__(parent)
        self.setColumnCount(column_count)
        self.setShowGrid(False)
        self.verticalHeader().hide()


class SliderLineEdit(QtWidgets.QLineEdit):
    """
    Used by PercentSlider to edit percentage when right clicking on the slider
    """
    def __init__(self, slider, parent=None):
        super().__init__(parent)
        self.slider = slider
        font = QtGui.QFont("Arial", 10)
        font.setBold(True)
        self.setFont(font)
        font_metrics = QtGui.QFontMetrics(font)
        percent_width = font_metrics.width(" %")
        self.setValidator(QtGui.QIntValidator())
        self.setFixedSize(self.parent().size().width() - percent_width, self.parent().size().height())
        self.setAlignment(QtCore.Qt.AlignCenter)
        self.setObjectName("SliderLineEdit")
        self.editingFinished.connect(self.editing_finished)

    def editing_finished(self):
        self.slider.edit_value(int(self.text()))
        self.hide()

    def focusOutEvent(self, event):
        self.editing_finished()


class PercentSlider(QtWidgets.QSlider):
    """
    Custom Slider displaying a text with percentage in the middle of the slider
    """
    def __init__(self, minimum=0, maximum=100, default_value=100, parent=None):
        super().__init__(parent)
        self.line_edit = SliderLineEdit(self, self)
        self.line_edit.hide()
        self.edited = False
        self.current_value = default_value
        self.setObjectName(self.__class__.__name__)
        self.setRange(minimum, maximum)
        self.setTickInterval(1)
        self.setOrientation(QtCore.Qt.Horizontal)
        self.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Preferred)
        self.setValue(default_value)
        self.sliderReleased.connect(self._slider_released)
        self.setContentsMargins(20, 0, 20, 0)

    def paintEvent(self, event):

        super().paintEvent(event)
        if self.edited:
            return
        painter = QtGui.QPainter(self)

        font = QtGui.QFont("Arial", 10)
        font.setBold(True)
        painter.setFont(font)
        value_str = "{} %".format(self.value())

        painter.setPen(QtCore.Qt.white)
        painter.drawText(self.rect(), QtCore.Qt.AlignCenter, value_str)

    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        if event.button() == QtCore.Qt.RightButton:
            self.line_edit.show()
            self.line_edit.setFixedSize(self.size())
            self.line_edit.setText(str(self.value()))
            self.line_edit.selectAll()
            self.line_edit.setFocus(QtCore.Qt.FocusReason.MouseFocusReason)

            self.edited = True

    def edit_value(self, value):
        self.setValue(value)
        self.edited = False

    def _slider_released(self):
        """
        Triggered when slider is released by user
        """


class Vector3(QtWidgets.QWidget):
    """
    Widget composed of 3 horizontal FloatLineEdit
    """
    value_changed = QtCore.Signal(float, float, float)

    def __init__(self, default_value=None, minimum=None, maximum=None, multiplier=0.01, decimals=2,
                 draggable=False, parent=None):
        super().__init__(parent)
        if not default_value:
            default_value = (0, 0, 0)
        self.setLayout(QtWidgets.QHBoxLayout())
        self.layout().setMargin(0)
        self.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Preferred)
        self.x_line_edit = FloatLineEdit(
            multiplier=multiplier,
            decimals=decimals,
            minimum=minimum,
            maximum=maximum,
            draggable=draggable,
            default_value=default_value[0]
        )

        self.y_line_edit = FloatLineEdit(
            multiplier=multiplier,
            decimals=decimals,
            minimum=minimum,
            maximum=maximum,
            draggable=draggable,
            default_value=default_value[1]
        )

        self.z_line_edit = FloatLineEdit(
            multiplier=multiplier,
            decimals=decimals,
            minimum=minimum,
            maximum=maximum,
            draggable=draggable,
            default_value=default_value[2]
        )

        for widget in (self.x_line_edit, self.y_line_edit, self.z_line_edit):
            widget.setSizePolicy(QtWidgets.QSizePolicy.Ignored, QtWidgets.QSizePolicy.Preferred)
            widget.setMinimumWidth(20)
            widget.editingFinished.connect(self._on_value_changed)
            self.layout().addWidget(widget)

    def get_x(self):
        return self.x_line_edit.text()

    def get_y(self):
        return self.y_line_edit.text()

    def get_z(self):
        return self.z_line_edit.text()

    def set_x(self, value):
        self.x_line_edit.setText(value)

    def set_y(self, value):
        self.y_line_edit.setText(value)

    def set_z(self, value):
        self.z_line_edit.setText(value)

    def get_vector(self):
        return self.get_x(), self.get_y(), self.get_z()

    def set_vector(self, vector):
        # Blocking first two line edits to avoid signal sending with a vector not fully set yet
        self.x_line_edit.blockSignals(True)
        self.y_line_edit.blockSignals(True)
        self.set_x(vector[0])
        self.set_y(vector[1])
        self.set_z(vector[2])
        self.x_line_edit.blockSignals(False)
        self.y_line_edit.blockSignals(False)

    def _on_value_changed(self):
        self.value_changed.emit(*self.get_vector())


class WidgetToolsMixin(object):
    """
    Tools mixin to mix with a QWidget that has a QFormLayout as its main layout
    Provides functions to add widgets associated with a label
    """
    LABEL_WIDTH = 60
    CTRL_WIDTH = 150
    VECTOR_WIDGET = 30
    MARGIN = 5
    SPACING = 5

    def add_group(self, name, checkable=False):
        group = SettingsGroup(name, self)
        group.setCheckable(checkable)
        self.layout().addRow(group)
        group.setLayout(QtWidgets.QFormLayout())

        return group

    def add_collapsible_group(self, name, checkable=False):
        collapsible_group = CollapsibleWidget(name, checkable)
        content_widget = collapsible_group.content_widget
        check_box = None
        if checkable:
            check_box = collapsible_group.header_widget.check_box
        self.layout().addWidget(collapsible_group)

        return check_box, content_widget

    def make_field_label(self, label):
        label = QtWidgets.QLabel(label)
        label.setAlignment(QtCore.Qt.AlignCenter | QtCore.Qt.AlignRight)
        label.setMinimumWidth(self.LABEL_WIDTH)
        return label

    def add_combo_box(self, label):
        label = self.make_field_label(label)
        combo_box = QtWidgets.QComboBox()
        combo_box.setMinimumWidth(self.CTRL_WIDTH)
        combo_box.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Preferred)
        self.layout().addRow(label, combo_box)
        return combo_box

    def add_check_box(self, label, checked=False):
        label = self.make_field_label(label)
        check_box = QtWidgets.QCheckBox()
        check_box.setChecked(checked)
        self.layout().addRow(label, check_box)
        return check_box

    def make_float(self, parent=None, value=0, multiplier=1.0, minimum=0, maximum=None, decimals=2, draggable=False):
        long_max = 2147483647
        if minimum is None:
            minimum = -long_max
        if maximum is None:
            maximum = long_max
        line_edit = FloatLineEdit(multiplier=multiplier,
                                  minimum=minimum, maximum=maximum,
                                  decimals=decimals, parent=parent,
                                  draggable=draggable)
        line_edit.setText(value)
        return line_edit

    def add_float(
            self,
            label,
            value=0,
            multiplier=0.01,
            minimum=None,
            maximum=None,
            decimals=2,
            draggable=False):

        label = self.make_field_label(label)

        line_edit = self.make_float(
            value=value,
            multiplier=multiplier,
            minimum=minimum,
            maximum=maximum,
            decimals=decimals,
            draggable=draggable
        )

        line_edit.setMinimumWidth(self.CTRL_WIDTH)
        self.layout().addRow(label, line_edit)

        return line_edit

    def add_vector_3(
            self,
            label,
            multiplier=0.01,
            minimum=None,
            maximum=None,
            decimals=2,
            draggable=False):

        label = self.make_field_label(label)
        vector_3 = Vector3(
            multiplier=multiplier,
            minimum=minimum,
            maximum=maximum,
            decimals=decimals,
            draggable=draggable
        )

        self.layout().addRow(label, vector_3)

        return vector_3

    def add_slider(self, label, minimum=0, maximum=100, default_value=100):
        label = self.make_field_label(label)

        slider = PercentSlider(minimum, maximum, default_value)
        self.layout().addRow(label, slider)
        return slider

    def set_widget_row_visibility(self, widget, visibility, parent=None):
        if not parent:
            parent = self
        layout = parent.layout()
        for index in range(layout.count()):
            item = layout.itemAt(index)
            if not item:
                continue
            row_widget = item.widget()
            if row_widget is not widget:
                continue
            label = layout.itemAt(index-1).widget()
            if visibility:
                row_widget.show()
                label.show()
            else:
                row_widget.hide()
                label.hide()


class Header(QtWidgets.QWidget):
    """
    Header class for collapsible group
    """

    def __init__(self, name, content_widget, checkable=False):
        """
        :param str name: name of header
        :param QtWidgets.QWidget content_widget: widget that will be collapsed
        :param bool checkable: If true, adds a checkbox to the header
        """
        super(Header, self).__init__()
        self.content = content_widget
        self.expand_ico = QtGui.QPixmap(":teDownArrow.png")
        self.collapse_ico = QtGui.QPixmap(":teRightArrow.png")
        self.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Fixed)
        self._check_box = None
        if checkable:
            self._check_box = CustomCheckBox()
            self._check_box.toggled.connect(self._toggle)
        stacked = QtWidgets.QStackedLayout(self)
        stacked.setStackingMode(QtWidgets.QStackedLayout.StackAll)
        background = QtWidgets.QLabel()
        background.setStyleSheet("QLabel{ background-color: rgb(93, 93, 93); border-radius:2px}")

        widget = QtWidgets.QWidget()
        layout = QtWidgets.QHBoxLayout(widget)

        self.icon = QtWidgets.QLabel()
        self.icon.setPixmap(self.expand_ico)

        layout.addWidget(self.icon)
        layout.setContentsMargins(11, 0, 11, 0)

        font = QtGui.QFont()
        font.setBold(True)
        self.label = QtWidgets.QLabel(name)
        self.label.setFont(font)

        layout.addWidget(self.label)
        layout.addItem(QtWidgets.QSpacerItem(0, 0, QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding))
        if checkable:
            layout.addWidget(self._check_box)
        stacked.addWidget(widget)
        stacked.addWidget(background)
        background.setMinimumHeight(layout.sizeHint().height() * 1.5)
        if checkable:
            self._toggle()

    @property
    def check_box(self):
        return self._check_box

    def mousePressEvent(self, *args):
        """
        Handle mouse events, call the function to toggle groups
        """
        self.expand() if not self.content.isVisible() else self.collapse()

    def expand(self):
        settings = QtCore.QSettings("Supamonks", "Biomes")
        settings.setValue("Biomes/{}/expanded".format(self.label.text()), 1)
        self.content.setVisible(True)
        self.icon.setPixmap(self.expand_ico)

    def collapse(self):
        settings = QtCore.QSettings("Supamonks", "Biomes")
        settings.setValue("Biomes/{}/expanded".format(self.label.text()), 0)
        self.content.setVisible(False)
        self.icon.setPixmap(self.collapse_ico)

    def is_expanded(self):
        return self.content.isVisible()

    def _toggle(self):
        self.content.setEnabled(self._check_box.isChecked())
        self.label.setEnabled(self._check_box.isChecked())


class CollapsibleWidget(QtWidgets.QWidget):
    """
    Class for creating a collapsible group similar to how it is implemented in Maya
    """
    def __init__(self, name, checkable, color_background=False):
        """
        Container Class Constructor to initialize the object
        :param str name: Name for the header
        :param bool color_background: if true, colors the background lighter like in maya
        """
        super(CollapsibleWidget, self).__init__()
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self._content_widget = CollapsibleContent()
        self._content_widget.setLayout(QtWidgets.QFormLayout())
        if color_background:
            self._content_widget.setStyleSheet(".QWidget{background-color: rgb(73, 73, 73); "
                                               "margin-left: 2px; margin-right: 2px}")

        self._header_widget = Header(name, self._content_widget, checkable)
        layout.addWidget(self._header_widget)
        layout.addWidget(self._content_widget)
        self.setLayout(layout)

        # assign header methods to instance attributes so they can be called outside of this class
        self.collapse = self._header_widget.collapse
        self.expand = self._header_widget.expand
        self.toggle = self._header_widget.mousePressEvent
        self.is_expanded = self._header_widget.is_expanded

        settings = QtCore.QSettings("Supamonks", "Biomes")
        expanded = settings.value("Biomes/{}/expanded".format(name))
        if expanded:
            self.expand()
        else:
            self.collapse()

    @property
    def content_widget(self):
        return self._content_widget

    @property
    def header_widget(self):
        return self._header_widget


class SettingsGroup(QtWidgets.QGroupBox, WidgetToolsMixin):
    pass


class CollapsibleContent(QtWidgets.QWidget, WidgetToolsMixin):
    pass


class SettingsWidget(QtWidgets.QWidget, WidgetToolsMixin):
    """
    This widget can create a variety of control
    widget on itself (or sometimes another widget).
    """

    def __init__(self, controller, main_window, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.main_window = main_window
        self.setLayout(QtWidgets.QFormLayout())


class CustomCheckBox(QtWidgets.QCheckBox):
    """
        Implemented to have toggle buttons instead of simple checkboxes
        """

    def __init__(self, parent=None):
        super(CustomCheckBox, self).__init__(parent)

        self.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))

        self.primary_color = QtCore.Qt.white
        self.secondary_color = QtGui.QColor("#AAAAAA")

        self.enabled_bg_color = QtGui.QColor("#007bff")
        self.disabled_bg_color = QtGui.QColor("#6c757d")

        self._current_bg_color = self.disabled_bg_color

        self.bg_animation = QtCore.QPropertyAnimation(self, b"background_color")
        self.bg_animation.setDuration(300)
        self.bg_animation.setStartValue(self.disabled_bg_color)
        self.bg_animation.setEndValue(self.enabled_bg_color)
        toggle_height = 18
        toggle_width = 35

        self.setMaximumSize(toggle_width, toggle_height)
        self.radius = int(self.height() / 2)
        self.circle_margin = int(self.radius / 5)

        self.circle_y_center = self.y() + self.radius
        self.disabled_point = QtCore.QPoint(self.x() + self.radius, self.circle_y_center)
        self.enabled_point = QtCore.QPoint(self.x() + self.width() - self.radius, self.circle_y_center)
        self.current_x_pos = self.disabled_point.x()

        self.switch_speed = 8
        self.switching = False
        self.timer = QtCore.QTimer()
        self.timer.setInterval(50)
        self.timer.timeout.connect(self.switch_transition)
        self.stateChanged.connect(self.on_state_changed)
        QtCore.QTimer.singleShot(0, self.init_start_pos)

    def get_background_color(self):
        return self._current_bg_color

    def set_background_color(self, background_color):

        self._current_bg_color = background_color
        self.update()

    background_color = QtCore.Property(QtGui.QColor, get_background_color, set_background_color)

    def init_start_pos(self):
        if self.isChecked():
            self.current_x_pos = self.enabled_point.x()
            self._current_bg_color = self.enabled_bg_color
        else:
            self.current_x_pos = self.disabled_point.x()
            self._current_bg_color = self.disabled_bg_color

    def on_state_changed(self):
        """
        Trigger switching animation for color and circle pos
        """
        self.switching = True
        self.timer.start()
        self.bg_animation.setStartValue(self._current_bg_color)
        if self.isChecked():
            self.bg_animation.setEndValue(self.enabled_bg_color)
        else:
            self.bg_animation.setEndValue(self.disabled_bg_color)
        self.bg_animation.start()

    def switch_transition(self):
        """
        Updates the color of background and position of circle
        """
        if self.switching:
            if self.isChecked():
                self.current_x_pos += self.switch_speed
                if self.current_x_pos >= self.enabled_point.x():
                    self.current_x_pos = self.enabled_point.x()
                    self.switching = False
            else:
                self.current_x_pos -= self.switch_speed
                if self.current_x_pos <= self.disabled_point.x():
                    self.current_x_pos = self.disabled_point.x()
                    self.switching = False

            self.update()
        else:
            self.timer.stop()

    def mouseReleaseEvent(self, event):
        self.click()
        event.accept()

    def mousePressEvent(self, event):
        event.accept()

    def sizeHint(self):
        return self.maximumSize()

    def paintEvent(self, event):
        # Initialize options with app settings
        painter = QtWidgets.QStylePainter(self)

        # Set antialiasing
        painter.setRenderHint(QtGui.QPainter.Antialiasing)
        painter.setPen(QtGui.QPen(QtCore.Qt.NoPen))

        # Background
        toggle_rect = self.rect()
        painter.setBrush(QtGui.QBrush(self.background_color))
        painter.drawRoundedRect(toggle_rect, toggle_rect.height() / 2, toggle_rect.height() / 2)

        # Center of circle
        center = QtCore.QPoint(self.current_x_pos, self.radius)

        # Main circle
        outer_gradient = QtGui.QLinearGradient(
            center.x(),
            center.y(),
            center.x() + self.radius,
            center.y() + self.radius
        )
        outer_gradient.setColorAt(0, self.primary_color)
        outer_gradient.setColorAt(1, self.secondary_color)
        painter.setBrush(outer_gradient)
        painter.drawEllipse(center, self.radius - self.circle_margin, self.radius - self.circle_margin)

        # Inner circle
        inner_radius = self.radius - self.circle_margin * 2
        inner_gradient = QtGui.QLinearGradient(
            center.x() - inner_radius,
            center.y() - inner_radius,
            center.x(),
            center.y()
        )
        inner_gradient.setColorAt(0, self.secondary_color)
        inner_gradient.setColorAt(1, self.primary_color)
        painter.setBrush(inner_gradient)
        painter.drawEllipse(center, inner_radius, inner_radius)


class LabelList(QtWidgets.QLabel):

    def __init__(self, text="", limit=5, separator=", ", parent=None):
        super().__init__(text, parent)
        self.limit = limit
        self.separator = separator
        self.full_text = text

    def setText(self, text):
        self.full_text = text
        text_list = text.split(self.separator)
        if len(text_list) > self.limit:
            text = self.separator.join(text_list[:self.limit])
        super().setText(text)

    def paintEvent(self, event):
        full_text = self.full_text
        painter = QtGui.QPainter(self)
        font_metrics = painter.fontMetrics()
        full_text_list = full_text.split(self.separator)
        text_list = full_text_list[:5]

        text_str = self.separator.join(text_list)
        if len(full_text_list) > self.limit:
            text_str += "..."
            self.setToolTip(full_text)
        else:
            self.setToolTip(None)
        text_rect = self.style().itemTextRect(
            font_metrics,
            self.rect(),
            QtCore.Qt.AlignCenter,
            self.isEnabled(),
            text_str
        )
        painter.drawText(text_rect, text_str)
