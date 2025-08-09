from qtpy import QtWidgets, QtGui


class ColorsWindow(QtWidgets.QDialog):

    def __init__(self, controller, *args, **kwargs):
        super(ColorsWindow, self).__init__(*args, **kwargs)

        self.controller = controller
        self.list_buttons = []

        print("avant button_layout")

        self.setLayout(QtWidgets.QVBoxLayout())

        self.couleur_widget = QtWidgets.QLabel("La fenetre est de couleur : white")
        self.couleur_widget.setMargin(2)
        self.couleur_widget.setIndent(5)

        self.layout().addWidget(self.couleur_widget)

        # Bloc de boutons ----------------------------------
        button_widget = QtWidgets.QWidget()
        button_widget.setLayout(QtWidgets.QGridLayout())
        self.layout().addWidget(button_widget)


        print("apres button_layout")

        X = 10
        Y = 15

        for i in range(X):
            for j in range(Y):
                num_button = self._create_button(X, Y, i, j)
                if num_button != None:
                    button_widget.layout().addWidget(num_button, i, j)
                    self.list_buttons.append(num_button)

        print("end of creating buttons")
        # Bloc button end ---------------------

        print("ColorsWindow __init__")
        width = 500
        # height = 250
        # self.setFixedSize(width, height)
        self.setMinimumWidth(width)
        self.setMaximumWidth(int(width * 1.5))
        self.setWindowTitle("Color Window")

        # coucou_widget = QtWidgets.QLabel("Coucou ! La fenetre est de couleur :")
        # coucou_widget.setMargin(2)
        # coucou_widget.setIndent(5)
        # self.setMenuWidget(coucou_widget)

    def _handle_button_clicked(self, button, color, text=""):
        print(text)
        color_rgb = QtGui.QColor(color)
        # print(color_rgb)
        self.controller.change_bg_color(
            color_rgb.redF(), color_rgb.greenF(), color_rgb.blueF())

        # self.setStyleSheet("background-color: " + color)
        self.couleur_widget.setText("La fenetre est de couleur : " + str(color))

        # # -- adapt text color for readability -- # #
        # if color in (
        #         "black", "blue", "brown", "crimson", "indigo", "blueviolet", "dimgray", "dimgrey", "firebrick",
        #         "maroon",
        #         "mediumblue", "midnightblue", "navy", "purple", "saddlebrown", "sienna", "slateblue", "slategray",
        #         "slategrey",
        #         "transparent",) \
        #         or color.startswith("dark"):
        #     self.couleur_widget.setStyleSheet("color: white")
        # else:
        #     self.couleur_widget.setStyleSheet("color: black")
        # if color in ("darkturquoise", "darkgray", "darkkhaki", "darkorange", "darksalmon", "darkseagreen",):
        #     self.couleur_widget.setStyleSheet("color: black")

    def _create_button(self, X, Y, i, j):
        lencolors = len(QtGui.QColor.colorNames()) - 1
        numero = j + Y * i
        if numero < lencolors:
            # print("_create_button ", (3 - len(str(numero))) * "0", numero, sep='', end='   ')  # debug
            num_button = QtWidgets.QPushButton(str(numero))
            # couleur = QtGui.QColor.colorNames()[random.randint(0, lencolors)]
            couleur = QtGui.QColor.colorNames()[numero % lencolors]
            num_button.setStyleSheet("background-color: " + couleur)
            num_button.clicked.connect(lambda
                                           clicked=False,
                                           text="button " + str(numero)
                                                + " pressed\t  at\t" + "i: " + str(i) + "\tj: " + str(j)
                                                + "\t\tcolor " + couleur + " " * (15 - len(couleur)) + " set on window",
                                           color=couleur: self._handle_button_clicked(num_button, color, text)
                                       )
            return num_button
        else:
            return None
