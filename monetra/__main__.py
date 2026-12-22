"""Desktop entry point."""

import sys
from pathlib import Path


def main():
    from PySide6.QtCore import QUrl, QStandardPaths, QCoreApplication
    from PySide6.QtGui import QGuiApplication, QIcon
    from PySide6.QtQml import QQmlApplicationEngine
    from .controller import Controller

    app = QGuiApplication(sys.argv)
    QCoreApplication.setOrganizationName("Monetra")
    QCoreApplication.setApplicationName("Monetra")
    QCoreApplication.setApplicationVersion("0.2.0")
    root = Path(
        QStandardPaths.writableLocation(
            QStandardPaths.StandardLocation.AppLocalDataLocation
        )
    )
    controller = Controller(root)
    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("backend", controller)
    base = Path(__file__).parent
    logo = base / "assets" / "monetra-logo.png"
    if logo.exists():
        app.setWindowIcon(QIcon(str(logo)))
    engine.load(QUrl.fromLocalFile(str(base / "qml" / "Main.qml")))
    if not engine.rootObjects():
        return 1
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
