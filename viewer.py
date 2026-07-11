import logging

import fitz

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QWidget,
    QGraphicsView,
    QGraphicsScene,
    QGraphicsPixmapItem,
    QHBoxLayout,
)

from cache import PageCache


class PDFViewer(QWidget):

    def __init__(self):
        super().__init__()

        self.document = None
        self.current_page = 0

        self.cache = PageCache(
            max_pages=10,
            zoom=3.0
        )

        self.scene = QGraphicsScene()

        self.view = QGraphicsView(
            self.scene
        )

        self.view.setAlignment(
            Qt.AlignCenter
        )

        self.view.setBackgroundBrush(
            Qt.black
        )

        self.left_page_item = QGraphicsPixmapItem()
        self.right_page_item = QGraphicsPixmapItem()

        self.scene.addItem(
            self.left_page_item
        )

        self.scene.addItem(
            self.right_page_item
        )

        layout = QHBoxLayout()

        layout.addWidget(
            self.view
        )

        self.setLayout(
            layout
        )


    def load_pdf(self, filename):

        logging.info(
            f"Loading PDF {filename}"
        )

        self.document = fitz.open(
            filename
        )

        self.cache.set_document(
            self.document
        )

        self.current_page = 0

        self.render_pages()


    def render_pages(self):

        self.display_page(
            self.current_page,
            self.left_page_item
        )

        self.display_page(
            self.current_page + 1,
            self.right_page_item
        )

        self.cache.preload(
            self.current_page
        )


    def display_page(
        self,
        page_number,
        item
    ):

        pixmap = self.cache.get_page(
            page_number
        )

        if pixmap is None:
            item.setPixmap(
                QPixmap()
            )
            return

        item.setPixmap(
            pixmap
        )

        item.setOffset(
            0,
            0
        )


    def next_page(self):

        if not self.document:
            return

        if self.current_page + 2 < len(self.document):

            self.current_page += 2

            self.render_pages()


    def previous_page(self):

        if self.current_page >= 2:

            self.current_page -= 2

            self.render_pages()


    def go_to_page(self, page_number):

        if not self.document:
            return

        page = page_number - 1

        page = max(
            0,
            min(
                page,
                len(self.document)-1
            )
        )

        if page % 2:
            page -= 1

        self.current_page = page

        self.render_pages()