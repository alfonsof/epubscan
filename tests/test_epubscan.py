import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout

import epubscan
from ebooklib import epub
from epub_metadata_lib import (
    clear_list,
    detect_isbn,
    detect_metadata_style,
    get_dc,
    get_epub_dc_metadata,
    get_epub_meta_metadata,
    get_epub_opf_metadata,
    get_file_as_dc,
    get_file_as_for_id,
    get_meta,
    get_opf,
    get_ordered,
    print_content,
)


class FakeBook:
    def __init__(self, metadata_map=None, book_metadata=None):
        self._metadata_map = metadata_map or {}
        self.metadata = book_metadata or []

    def get_metadata(self, namespace, tag):
        return self._metadata_map.get((namespace, tag), [])


def create_valid_epub(
    path,
    identifier="9781234567890",
    title="Test Book",
    author="Author",
    isbn=None,
    extra_identifier=None,
):
    book = epub.EpubBook()
    book.set_identifier(identifier)
    book.set_title(title)
    book.add_author(author)

    if isbn is not None:
        book.add_metadata("DC", "identifier", isbn, {"scheme": "ISBN"})
    if extra_identifier is not None:
        book.add_metadata("DC", "identifier", extra_identifier, {})

    chapter = epub.EpubHtml(
        title="Chapter 1",
        file_name="chapter1.xhtml",
        content="<h1>Chapter 1</h1><p>Hello</p>",
    )
    book.add_item(chapter)
    book.toc = (chapter,)
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())
    book.spine = [chapter]

    epub.write_epub(path, book)
    return path


class TestEpubScan(unittest.TestCase):
    def test_clear_list_single_value(self):
        self.assertEqual(clear_list([("The Hobbit", {})]), "The Hobbit")

    def test_clear_list_multiple_values(self):
        self.assertEqual(
            clear_list([("The Hobbit", {}), ("The Silmarillion", {})]),
            ["The Hobbit", "The Silmarillion"],
        )

    def test_get_dc_and_get_epub_dc_metadata(self):
        book = FakeBook(
            metadata_map={
                ("DC", "title"): [("The Hobbit", {})],
                ("DC", "creator"): [("J.R.R. Tolkien", {})],
                ("DC", "identifier"): [("9781234567890", {})],
            }
        )

        self.assertEqual(get_dc(book, "title"), [("The Hobbit", {})])
        self.assertEqual(get_epub_dc_metadata(book)["Title"], "The Hobbit")
        self.assertEqual(get_epub_dc_metadata(book)["Author"], "J.R.R. Tolkien")

    def test_get_opf_meta_and_extended_metadata(self):
        book = FakeBook(
            metadata_map={
                ("OPF", "cover"): [("cover.jpg", {})],
                ("META", "meta"): [("meta-data", {})],
            }
        )

        self.assertEqual(get_opf(book, "cover"), [("cover.jpg", {})])
        self.assertEqual(get_epub_opf_metadata(book)["Cover"], "cover.jpg")
        self.assertEqual(get_epub_meta_metadata(book)["Meta"], "meta-data")

    def test_detect_metadata_style_mixed(self):
        book = FakeBook(
            metadata_map={
                ("DC", "title"): [("The Hobbit", {"opf:file-as": "Hobbit"})],
                ("DC", "creator"): [("John Doe", {"role": "aut"})],
            },
            book_metadata=[
                ("DCTERMS", "title", "The Hobbit", {"refines": "#title-1"}),
                ("DCTERMS", "file-as", "Hobbit", {"refines": "#title-1"}),
            ],
        )
        self.assertEqual(detect_metadata_style(book), "mixed")

    def test_detect_metadata_style_refinements(self):
        book = FakeBook(
            book_metadata=[
                ("DCTERMS", "title", "The Hobbit", {"refines": "#title-1"}),
                ("DCTERMS", "file-as", "Hobbit", {"refines": "#title-1"}),
            ]
        )
        self.assertEqual(detect_metadata_style(book), "refinements")

    def test_get_file_as_for_id_and_get_ordered(self):
        book = FakeBook(
            metadata_map={
                ("DC", "creator"): [("DC", "creator", "John Doe", {"id": "creator-1"})],
            },
            book_metadata=[
                ("DCTERMS", "file-as", "Doe, John", {"refines": "#creator-1"}),
            ],
        )

        self.assertEqual(get_file_as_for_id(book, "creator-1"), "Doe, John")
        self.assertEqual(get_ordered(book, "creator"), "Doe, John")

    def test_get_file_as_dc(self):
        book = FakeBook(
            metadata_map={
                ("DC", "title"): [("The Hobbit", {"dc:file-as": "Hobbit"})],
            }
        )
        self.assertEqual(get_file_as_dc(book, "title"), "Hobbit")

    def test_print_content_and_get_epub_info(self):
        book = FakeBook(
            metadata_map={
                ("DC", "title"): [("The Hobbit", {})],
                ("DC", "creator"): [("J.R.R. Tolkien", {})],
                ("DC", "identifier"): [("9781234567890", {"scheme": "ISBN"})],
            }
        )

        buffer = io.StringIO()
        with redirect_stdout(buffer):
            print_content({"Title": "The Hobbit"})

        self.assertIn("Title", buffer.getvalue())
        self.assertIn("The Hobbit", buffer.getvalue())

        with tempfile.NamedTemporaryFile(suffix=".epub", delete=False) as tmp:
            path = tmp.name

        try:
            create_valid_epub(path)
            with redirect_stdout(io.StringIO()) as captured:
                epubscan.get_epub_info(path)
            self.assertIn("ANALYZING FILE", captured.getvalue())
            self.assertIn("ISBN detected:", captured.getvalue())
        finally:
            if os.path.exists(path):
                os.remove(path)

    def test_detect_isbn_works_with_scheme_and_pattern(self):
        fd, path = tempfile.mkstemp(suffix=".epub")
        os.close(fd)

        try:
            create_valid_epub(
                path,
                identifier="9781234567890",
                title="Test Book",
                author="Author",
                isbn="9781234567890",
            )
            self.assertEqual(detect_isbn(path), "9781234567890")

            path2 = path + ".second.epub"
            create_valid_epub(
                path2,
                identifier="abc",
                title="Test Book 2",
                author="Author 2",
                extra_identifier="abc-9781234567890-def",
            )
            self.assertEqual(detect_isbn(path2), "9781234567890")
        finally:
            if os.path.exists(path):
                os.remove(path)
            if os.path.exists(path + ".second.epub"):
                os.remove(path + ".second.epub")


if __name__ == "__main__":
    unittest.main()
