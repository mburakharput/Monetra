"""Desktop entry point."""

import sys
from pathlib import Path


def main():
    from PySide6.QtCore import QUrl, QStandardPaths, QCoreApplication
    from PySide6.QtGui import QIcon
    from PySide6.QtWidgets import QApplication
    from PySide6.QtQml import QQmlApplicationEngine
    from .controller import Controller

    import os

    os.environ.setdefault("QT_QUICK_CONTROLS_STYLE", "Fusion")
    app = QApplication(sys.argv)
    QCoreApplication.setOrganizationName("Monetra")
    QCoreApplication.setApplicationName("Monetra")
    QCoreApplication.setApplicationVersion("0.16.0")
    root = Path(
        QStandardPaths.writableLocation(
            QStandardPaths.StandardLocation.AppLocalDataLocation
        )
    )
    from PySide6.QtCore import QLockFile

    root.mkdir(parents=True, exist_ok=True)
    lock = QLockFile(str(root / "monetra.lock"))
    lock.setStaleLockTime(0)
    if not lock.tryLock(100):
        return 2
    import logging
    from logging.handlers import RotatingFileHandler
    from .profile import active
    from PySide6.QtWidgets import QMessageBox

    logger = logging.getLogger("monetra")
    logger.addHandler(
        RotatingFileHandler(
            root / "monetra.log", maxBytes=512000, backupCount=3, encoding="utf8"
        )
    )
    try:
        controller = Controller(active(root), root)
    except Exception as exc:
        logger.error("Başlangıç hatası %s", type(exc).__name__)
        QMessageBox.critical(None, "Monetra", str(exc))
        return 3
    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("backend", controller)
    base = Path(__file__).parent
    icon = QIcon()
    for size in (16, 20, 24, 32, 40, 48, 64, 96, 128, 256, 512, 1024):
        icon.addFile(str(base / "assets" / f"monetra-{size}.png"))
    app.setWindowIcon(icon)
    engine.load(QUrl.fromLocalFile(str(base / "qml" / "Main.qml")))
    if not engine.rootObjects():
        return 1
    code = app.exec()
    import shiboken6

    shiboken6.delete(engine)
    return code


if __name__ == "__main__":
    sys.exit(main())
