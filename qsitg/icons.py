import os

from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import (
    QApplication,
    QStyle,
)

ICON_GE = QIcon(os.path.join(os.path.dirname(__file__), "resources", "icon.png"))
ICON_WEB = QIcon(os.path.join(os.path.dirname(__file__), "resources", "catalog.png"))
_icon_enum = QStyle.StandardPixmap if hasattr(QStyle, "StandardPixmap") else QStyle
ICON_HELP = QApplication.style().standardIcon(_icon_enum.SP_TitleBarContextHelpButton)
