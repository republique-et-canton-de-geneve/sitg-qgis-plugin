import os
from typing import Any

from qgis.core import Qgis
from qgis.PyQt import QtWidgets, uic

# This loads your .ui file so that PyQt can populate your plugin with the elements from Qt Designer
FORM_CLASS: Any
FORM_CLASS, _ = uic.loadUiType(os.path.join(os.path.dirname(__file__), "qsitg_dialog_base.ui"))


class QsitgDialog(QtWidgets.QDialog, FORM_CLASS):
    """Main dialog window for the QSITG plugin."""

    def __init__(self, parent=None) -> None:
        """Initialize the dialog and load the Qt Designer interface."""
        super().__init__(parent)
        self.setupUi(self)
        if Qgis.versionInt() >= 40200:
            self.oldVersionLabel.setVisible(False)
