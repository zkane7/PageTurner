import sys
import logging

from PySide6.QtWidgets import QApplication

from mainwindow import MainWindow


def setup_logging():
    logging.basicConfig(
        filename="musicviewer.log",
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )

    logging.info("Starting PageTurner")


def main():
    setup_logging()

    app = QApplication(sys.argv)

    app.setApplicationName("PageTurner")
    app.setOrganizationName("PageTurner")

    window = MainWindow()
    window.show()

    logging.info("Application window created")

    sys.exit(app.exec())


if __name__ == "__main__":
    main()