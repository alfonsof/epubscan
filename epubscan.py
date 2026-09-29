# epubscan.py
# This utility allows to get metadata information from a EPUB file

import sys
import os
import argparse
from epub_metadata_lib import (
    get_epub_metadata,
    print_epub_metadata,
    detect_metadata_style,
    get_ordered,
    get_file_as_dc,
    detect_isbn,
    get_epub_dc_metadata,
    print_content,
    get_epub_opf_metadata,
    get_epub_meta_metadata
)


def get_epub_info(file_path):
    """
    Extracts and displays metadata information
    from an epub file using the EbookLib library.
    """
    print(f"\n{'='*50}")
    print(f"ANALYZING FILE: {os.path.basename(file_path)}")
    print(f"{'='*50}\n")

    try:
        book = get_epub_metadata(file_path)

        print_epub_metadata(book)

        epub_version = book.version
        print("\n")
        print(f"{'EPUB version':<20}: {epub_version}")
      
        print("\n=== METADATA - DUBLIN CORE ===")

        dc_metadata = get_epub_dc_metadata(book)
        print_content(dc_metadata)

        style = detect_metadata_style(book)
        print(f"{'Metadata style':<20}: {style}")

        if style in ("mixed", "opf-attributes"):
            print(f"{'Title file-as DC':<20}: {get_file_as_dc(book, 'title')}")
            print(f"{'Author file-as DC':<20}: {get_file_as_dc(book, 'creator')}")

        if style in ("mixed", "refinements"):
            print(f"{'Title file-as':<20}: {get_ordered(book, 'title')}")
            print(f"{'Author file-as':<20}: {get_ordered(book, 'creator')}")

        isbn = detect_isbn(file_path)
        print("\nISBN detected:", isbn)

        print("\n=== METADATA - OPF ===")

        opf_metadata = get_epub_opf_metadata(book)
        print_content(opf_metadata)

        print("\n=== METADATA - EXTENDED ===")

        meta_metadata = get_epub_meta_metadata(book)
        print_content(meta_metadata)

    except Exception as e:
        print(f"\n❌ An error occurred while processing the file: {e}")

    print(f"\n{'='*50}\n")


if __name__ == "__main__":
    # Command-line argument parser setup
    parser = argparse.ArgumentParser(
        description="Extracts and displays metadata information from an epub file."
    )
    parser.add_argument(
        "epub_file", 
        type=str, 
        help="The full path to the epub file to analyze."
    )
    
    args = parser.parse_args()

    epub_file = args.epub_file

    if not os.path.exists(epub_file):
        print(f"❌ Error: The file '{epub_file}' was not found.")
        sys.exit(1)

    get_epub_info(epub_file)
