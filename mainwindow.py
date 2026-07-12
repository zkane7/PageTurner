import logging

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import (
    QMainWindow,
    QFileDialog,
    QToolBar,
    QMessageBox,
)
from settings import Settings
from midi import MIDIManager
from viewer import PDFViewer
from PySide6.QtWidgets import QDialog, QLabel, QVBoxLayout, QInputDialog

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        logging.info("Creating main window")

        self.setWindowTitle("PageTurner")
        self.resize(1400, 900)

        self.settings = Settings()

        self.viewer = PDFViewer()

        self.midi = MIDIManager(
            self.settings
        )
        self.learn_dialog = None

        self.midi.page_turn.connect(
            self.viewer.next_page
        )

        self.midi.midi_learned.connect(
            self.midi_learn_complete
        )

        self.midi.start()

        self.setCentralWidget(
            self.viewer
        )

        self._create_toolbar()
        self._apply_dark_theme()

        self.current_pdf = None

    def _create_toolbar(self):
        toolbar = QToolBar("Controls")
        toolbar.setMovable(False)

        self.addToolBar(toolbar)

        # Open PDF
        open_action = QAction("Open PDF", self)
        open_action.triggered.connect(self.open_pdf)
        toolbar.addAction(open_action)

        toolbar.addSeparator()

        learn_action = QAction(
            "Learn MIDI",
            self
        )

        learn_action.triggered.connect(
            self.start_midi_learn
        )

        toolbar.addAction(
            learn_action
        )

        # Previous page
        prev_action = QAction("Previous", self)
        prev_action.setShortcut(QKeySequence(Qt.Key_Left))
        prev_action.triggered.connect(self.viewer.previous_page)
        toolbar.addAction(prev_action)

        # Next page
        next_action = QAction("Next", self)
        next_action.setShortcut(QKeySequence(Qt.Key_Right))
        next_action.triggered.connect(self.viewer.next_page)
        toolbar.addAction(next_action)

        toolbar.addSeparator()

        # Fullscreen
        fullscreen_action = QAction("Fullscreen", self)
        fullscreen_action.setShortcut(QKeySequence("F11"))
        fullscreen_action.triggered.connect(self.toggle_fullscreen)
        toolbar.addAction(fullscreen_action)

        toolbar.addSeparator()

        # Go to page
        goto_action = QAction(
            "Go To Page",
            self
        )

        goto_action.triggered.connect(
            self.goto_page
        )

        toolbar.addAction(
            goto_action
        )

    def open_pdf(self):
        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Open Music PDF",
            "",
            "PDF Files (*.pdf)"
        )

        if not filename:
            return

        logging.info(f"Opening PDF: {filename}")

        try:
            self.viewer.load_pdf(filename)
            self.current_pdf = filename

        except Exception as e:
            logging.exception("Failed loading PDF")

            QMessageBox.critical(
                self,
                "Error",
                f"Could not open PDF:\n\n{e}"
            )

    def toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape and self.isFullScreen():
            self.showNormal()

        else:
            super().keyPressEvent(event)

    def _apply_dark_theme(self):
        self.setStyleSheet(
            """
            QMainWindow {
                background-color: #202020;
            }

            QToolBar {
                background-color: #303030;
                spacing: 8px;
            }

            QToolButton {
                color: white;
                padding: 5px;
            }
            """
        )

    def start_midi_learn(self):

        logging.info(
            "Starting MIDI learn"
        )

        self.learn_dialog = QDialog(
            self
        )

        self.learn_dialog.setWindowTitle(
            "MIDI Learn"
        )

        layout = QVBoxLayout()

        label = QLabel(
            "Press your pedal now..."
        )

        layout.addWidget(
            label
        )

        self.learn_dialog.setLayout(
            layout
        )

        self.learn_dialog.show()

        self.midi.begin_learning()


    def midi_learn_complete(self, mapping):

        logging.info(
            f"MIDI learned: {mapping}"
        )

        midi_settings = {
            "enabled": True,
            **mapping
        }

        self.settings.update_midi(
            midi_settings
        )

        if self.learn_dialog:
            self.learn_dialog.close()
            self.learn_dialog = None


        QMessageBox.information(
            self,
            "MIDI Learn",
            (
                "MIDI mapped successfully.\n\n"
                f"Controller: {mapping['controller']}\n"
                f"Channel: {mapping['channel']}"
            )
        )

    def closeEvent(self, event):

        logging.info(
            "Closing MIDI"
        )

        self.midi.stop()

        event.accept()

    def goto_page(self):

        if not self.viewer.document:
            return

        page_count = len(
            self.viewer.document
        )

        page, ok = QInputDialog.getInt(
            self,
            "Go To Page",
            f"Page number (1-{page_count}):",
            self.viewer.current_page + 1,
            1,
            page_count
        )

        if ok:
            self.viewer.go_to_page(page)


    def keyPressEvent(self, event):

        if event.key() == Qt.Key_P:

            self.viewer.view.enable_drawing(
                True
            )

            logging.info(
                "Drawing enabled"
            )

        elif event.key() == Qt.Key_Escape:

            self.viewer.view.enable_drawing(
                False
            )

            logging.info(
                "Drawing disabled"
            )

        else:
            super().keyPressEvent(event)