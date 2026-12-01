import sys
import unittest

from qgis.core import QgsFeedback, QgsGeocoderResult, QgsLocatorContext, QgsRectangle
from qgis.gui import QgsLocatorWidget
from qgis.PyQt import sip
from qgis.PyQt.QtCore import QModelIndex
from qgis.PyQt.QtTest import QSignalSpy
from qgis.PyQt.QtWidgets import QDockWidget, QTreeView, QWidget
from qgis.utils import iface, plugins

from qsitg.qsitg import Qsitg


class SmokeTests(unittest.TestCase):
    def test_plugin_loads(self):
        """Smoketest to ensure the plugin correctly loads."""
        self.assertIn("qsitg", plugins.keys())


class MainTests(unittest.TestCase):
    def setUp(self):
        self._oldhook = sys.excepthook
        # collect exceptions from other thread to facilitate debugging
        self.errors = []
        sys.excepthook = lambda t, v, tb: self.errors.append(v)

    def tearDown(self):
        sys.excepthook = self._oldhook
        if self.errors:
            raise self.errors[0]

    def test_reconfigure_populates_browser(self) -> None:
        """Testing that reconfiguring geoservices correctly populates the browser."""
        qsitg: Qsitg = plugins["qsitg"]

        browser = iface.mainWindow().findChild(QDockWidget, "Browser")
        browser.show()
        treeview = browser.findChild(QTreeView)
        model = treeview.model()

        def _visit_browser_items(parent_index=None, path="", result=None):
            if parent_index is None:
                parent_index = QModelIndex()
            if result is None:
                result = []
            for row in range(model.rowCount(parent_index)):
                index = model.index(row, 0, parent_index)
                name = index.data()
                current = f"{path}/{name}" if path else str(name)
                result.append(current)
                _visit_browser_items(index, current, result)
            return result

        original_list = _visit_browser_items()

        # reconfiguring correctly populates the browser
        qsitg.do_reset_geoservices(with_auth=False)
        self.assertCountEqual(
            _visit_browser_items(),
            [
                *original_list,
                "Vector Tiles/SITG - Plan SITG (clair)",
                "Vector Tiles/SITG - Plan SITG (défaut)",
                "Vector Tiles/SITG - Plan SITG (gris)",
                "Vector Tiles/SITG - Plan SITG (sombre)",
                "ArcGIS REST Servers/SITG - raster.sitg.ge.ch",
                "ArcGIS REST Servers/SITG - thematic.sitg.ge.ch",
                "ArcGIS REST Servers/SITG - vector.sitg.ge.ch",
            ],
        )

        # reconfiguring again this time with auth updates the browser
        qsitg.do_reset_geoservices(with_auth=True)
        self.assertCountEqual(
            _visit_browser_items(),
            [
                *original_list,
                "Vector Tiles/SITG - Plan SITG (clair)",
                "Vector Tiles/SITG - Plan SITG (défaut)",
                "Vector Tiles/SITG - Plan SITG (gris)",
                "Vector Tiles/SITG - Plan SITG (sombre)",
                "ArcGIS REST Servers/SITG - raster.sitg.ge.ch - [auth]",
                "ArcGIS REST Servers/SITG - thematic.sitg.ge.ch - [auth]",
                "ArcGIS REST Servers/SITG - vector.sitg.ge.ch - [auth]",
            ],
        )

    def test_geocoding(self) -> None:
        """Testing that geocoding finds results."""
        # Get hold of the QgsLocator instance
        widget = None
        for widget in iface.mainWindow().findChildren(QWidget):
            if widget.metaObject().className() == "QgsLocatorWidget":
                break
        else:
            raise RuntimeError("Locator widget not found")
        locator = sip.cast(widget, QgsLocatorWidget).locator()

        # Tests a search
        found: list[QgsGeocoderResult] = []
        locator.foundResult.connect(found.append)
        finished = QSignalSpy(locator.finished)

        ctx = QgsLocatorContext()
        ctx.targetExtent = QgsRectangle(5.95, 46.13, 6.30, 46.37)
        feedback = QgsFeedback()
        locator.fetchResults("quai du rhone 12", ctx, feedback)

        if not len(finished):
            finished.wait(10000)

        # FIXME: for some reason, the root error displays when running docker locally but not on gitlab ci...
        self.assertTrue(
            len(found) > 0,
            "Found no results, there was likely an error in geocodeString (which may not show in the test logs)",
        )
        self.assertIn("Quai du Rhône, 12", found[0].displayString)
