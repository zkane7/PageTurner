import logging
from collections import OrderedDict

import fitz
from PySide6.QtGui import QImage, QPixmap


class PageCache:
    """
    Simple LRU cache for rendered PDF pages.

    Stores QPixmaps so page changes are instant.
    """

    def __init__(self, max_pages=10, zoom=5.0):
        self.max_pages = max_pages
        self.zoom = zoom

        self.cache = OrderedDict()

        self.document = None

    def set_document(self, document):
        logging.info("Page cache attached to document")

        self.document = document
        self.cache.clear()

    def get_page(self, page_number):
        if not self.document:
            return None

        if page_number < 0 or page_number >= len(self.document):
            return None

        # Already rendered
        if page_number in self.cache:
            logging.info(
                f"Cache hit page {page_number + 1}"
            )

            self.cache.move_to_end(page_number)

            return self.cache[page_number]

        logging.info(
            f"Rendering page {page_number + 1}"
        )

        pixmap = self._render_page(page_number)

        self.cache[page_number] = pixmap

        self.cache.move_to_end(page_number)

        # Remove oldest entries
        while len(self.cache) > self.max_pages:
            removed, _ = self.cache.popitem(
                last=False
            )

            logging.info(
                f"Removed cached page {removed + 1}"
            )

        return pixmap

    def preload(self, center_page):
        """
        Render pages around current position.
        """

        if not self.document:
            return

        start = max(
            0,
            center_page - 3
        )

        end = min(
            len(self.document),
            center_page + 6
        )

        for page in range(start, end):

            if page not in self.cache:
                self.get_page(page)

    def _render_page(self, page_number):

        page = self.document.load_page(
            page_number
        )

        matrix = fitz.Matrix(
            self.zoom,
            self.zoom
        )

        pix = page.get_pixmap(
            matrix=matrix,
            alpha=False
            #colorspace=fitz.csGRAY
        )

        image = QImage(
            pix.samples,
            pix.width,
            pix.height,
            pix.stride,
            QImage.Format_RGB888
            #QImage.Format_Grayscale8
        )

        return QPixmap.fromImage(image)