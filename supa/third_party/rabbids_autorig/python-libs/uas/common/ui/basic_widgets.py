#-*- coding: utf-8 -*-
import os
from uas.common.ui.qt_abstraction import QWidget, QHBoxLayout, QLineEdit, QPushButton, QFileDialog

class FilepathField ( QWidget ):
    def __init__ ( self,
                   parent = None,
                   mode = "w",
                   default_path = "",
                   button_text = "...",
                   extensions_filter = "" ):
        """
        A simple text field with a button to open a file explorer.

        :param str mode: r for "opening" a file, w for getSaveFileName
        :param parent: Parent Widget
        :param str default_path: Path to the file.
        :param str button_text: The Text to show on the button
        :param str extensions_filter: Extension filter following qt notation ( https://doc.qt.io/qt-5/qfiledialog.html )
        """
        QWidget.__init__ ( self, parent = parent )
        self._mode = mode
        self._filepath = default_path
        self._filters = extensions_filter
        self._lineedit = QLineEdit ( )
        self._btn = QPushButton ( button_text )
        self._btn.setFixedSize ( 24, 24 )
        self.filepath = self._filepath

        l = QHBoxLayout ( )
        l.addWidget ( self._lineedit )
        l.addWidget ( self._btn )
        self.setLayout ( l )

        self._lineedit.textEdited.connect ( self._on_lineedit_edited )
        self._btn.clicked.connect ( self._open_file_browser )

    @property
    def filepath ( self ):
        return self._filepath

    @filepath.setter
    def filepath ( self, path ):
        """
        Set the filepath value and update the ui.

        :param str path: New file path
        :return:
        """
        self._filepath = path
        self._lineedit.setText ( path )

    def _on_lineedit_edited ( self, text ):
        self._filepath = text

    def _open_file_browser ( self ):
        filename = ""
        if self._mode == "r":
            filename, _ = QFileDialog.getOpenFileName ( self,
                                                        "Output directory",
                                                        os.path.dirname ( self._filepath ),
                                                        self._filters )
        elif self._mode == "w":
            filename, _ = QFileDialog.getSaveFileName ( self,
                                                       "Output directory",
                                                       os.path.dirname ( self._filepath ),
                                                       self._filters )
        self.filepath = str ( filename )