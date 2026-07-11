import logging

import fitz  # PyMuPDF

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QHBoxLayout,
    QSizePolicy,
)

from cache import PageCache


class PDFViewer(QWidget):
    def __init__(self):
        super().__init__()

        logging.info("Creating PDF viewer")

        self.document = None
        self.current_page = 0

        self.cache = PageCache(
            max_pages=10,
            zoom=5.0
        )

        self.left_page = QLabel()
        self.right_page = QLabel()

        self._setup_labels()

        layout = QHBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        layout.addWidget(self.left_page)
        layout.addWidget(self.right_page)

        self.setLayout(layout)

        self.setStyleSheet(
            """
            QWidget {
                background-color: black;
            }
            """
        )

    def _setup_labels(self):
        for label in (
            self.left_page,
            self.right_page
        ):
            label.setAlignment(
                Qt.AlignCenter
            )

            label.setSizePolicy(
                QSizePolicy.Expanding,
                QSizePolicy.Expanding
            )

            label.setStyleSheet(
                """
                QLabel {
                    background-color: black;
                }
                """
            )

    def load_pdf(self, filename):

        logging.info(
            f"Loading PDF: {filename}"
        )

        self.document = fitz.open(filename)

        self.current_page = 0

        self.cache.set_document(
            self.document
        )

        self.render_pages()

        # Start filling cache around first page
        self.cache.preload(
            self.current_page
        )

    def render_pages(self):

        if not self.document:
            return

        self._display_page(
            self.current_page,
            self.left_page
        )

        self._display_page(
            self.current_page + 1,
            self.right_page
        )

        # Prepare upcoming pages
        self.cache.preload(
            self.current_page
        )

    def _display_page(
        self,
        page_number,
        label
    ):

        pixmap = self.cache.get_page(
            page_number
        )

        if pixmap is None:
            label.clear()
            return

        scaled = pixmap.scaled(
            label.contentsRect().size(),
            #Qt.KeepAspectRatio,
            Qt.IgnoreAspectRatio,
            Qt.SmoothTransformation
            #Qt.FastTransformation
        )

        label.setPixmap(
            scaled
        )

    def next_page(self):

        if not self.document:
            return

        if self.current_page + 2 < len(
            self.document
        ):

            self.current_page += 2

            logging.info(
                f"Next spread: "
                f"{self.current_page + 1}"
            )

            self.render_pages()

    def previous_page(self):

        if not self.document:
            return

        if self.current_page >= 2:

            self.current_page -= 2

            logging.info(
                f"Previous spread: "
                f"{self.current_page + 1}"
            )

            self.render_pages()

    def resizeEvent(self, event):

        # Only rescale existing images
        if self.document:
            self._display_page(
                self.current_page,
                self.left_page
            )

            self._display_page(
                self.current_page + 1,
                self.right_page
            )

        super().resizeEvent(event)

    def go_to_page(self, page_number):
        """
        Jump to a specific PDF page.

        User enters pages starting at 1.
        Internally pages start at 0.
        """

        if not self.document:
            return

        # Convert human page number to zero-based
        target = page_number - 1

        if target < 0:
            target = 0

        if target >= len(self.document):
            target = len(self.document) - 1

        # Make even pages start a spread
        self.current_page = target

        if self.current_page % 2 != 0:
            self.current_page -= 1

        logging.info(
            f"Jumping to page {self.current_page + 1}"
        )

        self.render_pages()