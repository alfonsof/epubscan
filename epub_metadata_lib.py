# epub_metadata_lib.py
# This module has funstions to get metadata information
# from a EPUB file using ebooklib

import re
from ebooklib import epub

NON_EXISTS_MESSAGE = "It does not exist"

# Regular expressions for ISBN-10 and ISBN-13
REGEX_ISBN_10 = re.compile(r"\b\d{9}[\dX]\b")
REGEX_ISBN_13 = re.compile(r"\b97[89]\d{10}\b")


def get_epub_metadata(file_path):
    book = epub.read_epub(file_path)
    return book


def print_epub_metadata(book):

    print("=== EPUB METADATA ===\n")

    for item in book.metadata: # item es una tupla de longitud variable
        print(item)
        
    print("\n=== METADATA END ===")


def get_dc(book, tag):
    """Extract Dublin Core metadata"""
    return book.get_metadata('DC', tag)


def get_opf(book, tag):
    """Extract OPF metadata"""
    return book.get_metadata('OPF', tag)


def get_meta(book, tag):
    """Extract extended metadata"""
    return book.get_metadata('META', tag)


def detect_metadata_style(book):
    has_opf_attributes = False
    has_refinements = False

    # 1) Detectar atributos OPF en DC (EPUB 2)
    for tag in ("title", "creator", "contributor"):
        items = book.get_metadata("DC", tag)
        for item in items:
            if len(item) == 2:
                value, attrs = item
                if isinstance(attrs, dict):
                    for k in attrs.keys():
                        if "file-as" in k or "role" in k:
                            has_opf_attributes = True

    # 2) Detectar refinements EPUB 3 en book.metadata
    for meta in book.metadata:
        if isinstance(meta, tuple) and len(meta) == 4:
            ns, prop, value, attrs = meta
            if isinstance(attrs, dict) and "refines" in attrs:
                has_refinements = True

    if has_opf_attributes and has_refinements:
        return "mixed"
    elif has_opf_attributes:
        return "opf-attributes"
    elif has_refinements:
        return "refinements"
    else:
        return "none"


def get_file_as_for_id(book, element_id):
    for meta in book.metadata:

        # 1. Saltar todo lo que NO sea tupla
        if not isinstance(meta, tuple):
            continue

        # 2. Saltar tuplas que no tengan 4 elementos
        if len(meta) != 4:
            continue

        ns, prop, value, attrs = meta

        # 3. attrs debe ser un dict
        if not isinstance(attrs, dict):
            continue

        # 4. Refinement correcto
        if attrs.get("refines") == f"#{element_id}" and prop == "file-as":
            return value

    return None


def get_ordered(book, tag):
    items = book.get_metadata("DC", tag)
    if not items:
        return None

    # items[0] puede tener 3 o 4 elementos
    if len(items[0]) == 4:
        _, _, value, attrs = items[0]
    elif len(items[0]) == 3:
        _, _, value = items[0]
        attrs = {}
    else:
        return None

    element_id = attrs.get("id") if isinstance(attrs, dict) else None

    if not element_id:
        return value

    file_as = get_file_as_for_id(book, element_id)
    return file_as or value


def get_file_as_dc(book, tag):
    items = book.get_metadata("DC", tag)
    if not items:
        return None

    value, attrs = items[0]

    if isinstance(attrs, dict):
        for k, v in attrs.items():
            if k.endswith("file-as"):
                return v

    return value


def detect_isbn(epub_file):
    book = epub.read_epub(epub_file)
    ids = book.get_metadata('DC', 'identifier')

    if not ids:
        return None

    # 1. Search for an identifier whose scheme attribute is ISBN
    for valor, atributos in ids:
        for k, v in atributos.items():
            if "scheme" in k.lower() and v.lower() == "isbn":
                return valor

    # 2. If there is no scheme=ISBN, search for an ISBN by pattern
    for valor, atributos in ids:
        if REGEX_ISBN_13.search(valor):
            return REGEX_ISBN_13.search(valor).group(0)
        if REGEX_ISBN_10.search(valor):
            return REGEX_ISBN_10.search(valor).group(0)

    # 3. If nothing is found
    return None


def extract_cover(book):
    for item in book.get_items():
        if item.get_type() == epub.ITEM_COVER:
            with open("extracted_cover.jpg", "wb") as f:
                f.write(item.get_content())
            print("Cover extracted successfully.")


def clear_list(lista):
    """
    Convert:
        [('Value', {...})]
    to:
        'Value'
    or in a list of values if there are several.
    """
    if not lista:
        return None

    # If there is only one element, it returns the value directly
    if len(lista) == 1:
        return lista[0][0]

    # If there are multiple (as in Identifier), it returns a list of values
    return [item[0] for item in lista]



def get_epub_dc_metadata(book):
    """Get Dublin Core metadata"""
    try:
        return {
            "Title": get_dc(book, 'title'),
            "Creator": get_dc(book, 'creator'),
            "Title": clear_list(get_dc(book, 'title')),
            "Author": clear_list(get_dc(book, 'creator')),
            "Subject": clear_list(get_dc(book, 'subject')),
            "Description": clear_list(get_dc(book, 'description')),
            "Publisher": clear_list(get_dc(book, 'publisher')),
            "Contributor": clear_list(get_dc(book, 'contributor')),
            "Date": clear_list(get_dc(book, 'date')),
            "Type": clear_list(get_dc(book, 'type')),
            "Format": clear_list(get_dc(book, 'format')),
            "Identifier": clear_list(get_dc(book, 'identifier')),
            "Source": clear_list(get_dc(book, 'source')),
            "Language": clear_list(get_dc(book, 'language')),
            "Relation": clear_list(get_dc(book, 'relation')),
            "Coverage": clear_list(get_dc(book, 'coverage')),
            "Rights": clear_list(get_dc(book, 'rights')),
            "Genre": clear_list(get_dc(book, 'genre'))
        }
    except Exception:
        return {
            "DC Metadata": NON_EXISTS_MESSAGE
        }


def get_epub_opf_metadata(book):
    """Get OPF metadata"""  
    try:
        return {
            "Cover": clear_list(get_opf(book, 'cover')),
            "Meta": clear_list(get_opf(book, 'meta')),
            "Manifest": clear_list(get_opf(book, 'manifest')),
            "Spine": clear_list(get_opf(book, 'spine')),
            "Guide": clear_list(get_opf(book, 'guide')),
            "Package": clear_list(get_opf(book, 'package')),
            "Metadata": clear_list(get_opf(book, 'metadata')),
            "Relationship": clear_list(get_opf(book, 'relationship')),
            "Sequence": clear_list(get_opf(book, 'sequence')),
            "Annotation": clear_list(get_opf(book, 'annotation')),
            "Note": clear_list(get_opf(book, 'note')),
            "Layout": clear_list(get_opf(book, 'layout')),
            "Media": clear_list(get_opf(book, 'media')),
            "Properties": clear_list(get_opf(book, 'properties')),
            "Project": clear_list(get_opf(book, 'project')),
            "Resource": clear_list(get_opf(book, 'resource')),
            "Stylesheet": clear_list(get_opf(book, 'stylesheet')),
            "Term": clear_list(get_opf(book, 'term'))
        }
    except Exception:
        return {
            "OPF Metadata": NON_EXISTS_MESSAGE
        }


def get_epub_meta_metadata(book):
    """Get extended metadata"""
    try:
        return {
            "Cover": clear_list(get_meta(book, 'cover')),
            "Meta": clear_list(get_meta(book, 'meta')),
            "Manifest": clear_list(get_meta(book, 'manifest')),
            "Spine": clear_list(get_meta(book, 'spine')),
            "Guide": clear_list(get_meta(book, 'guide')),
            "Package": clear_list(get_meta(book, 'package')),
            "Metadata": clear_list(get_meta(book, 'metadata')),
            "Relationship": clear_list(get_meta(book, 'relationship')),
            "Sequence": clear_list(get_meta(book, 'sequence')),
            "Annotation": clear_list(get_meta(book, 'annotation')),
            "Note": clear_list(get_meta(book, 'note')),
            "Layout": clear_list(get_meta(book, 'layout')),
            "Media": clear_list(get_meta(book, 'media')),
            "Properties": clear_list(get_meta(book, 'properties')),
            "Project": clear_list(get_meta(book, 'project')),
            "Resource": clear_list(get_meta(book, 'resource')),
            "Stylesheet": clear_list(get_meta(book, 'stylesheet')),
            "Term": clear_list(get_meta(book, 'term'))
        }
    except Exception:
        return {
            "Extended Metadata": NON_EXISTS_MESSAGE
        }


def print_content(variable):
    """
    Prints the content of a dictionary.
    """
    for  key, value in variable.items():
        print(f"{key.ljust(20)}: {value}")

