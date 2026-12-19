# epubScan utility in Python

**epubscan** is a Python CLI tool to inspect metadata, internal structure, and content details from **EPUB** and **EPUB 3** ebook files.

### Extracted Information
- EPUB publication metadata (e.g., title, author, identifiers, language)
- Internal package and archive structure
- Content and chapter/manifest details

## Requirements

* You must have the following installed:
  * Python 3

* The code was written for:
  * Python 3

## Use a Virtual Environment

A Python environment is a self-contained directory that includes a specific version of Python and a set of installed packages. It is recommended using Python virtual environments for each project.

1. Create a virtual environment

  Open your terminal and run:

  ```bash
  python -m venv .venv
  ```

  This creates a folder named `.venv` containing the environment.

2. Activate the environment

 On Windows:

 ```bash
.venv\Scripts\activate
 ```

 On macOS/Linux:

 ```bash
 source .venv/bin/activate
 ```

 Once activated, your terminal will show the environment name, like this:

 ```bash
 (.venv) $
 ```

3. Install packages inside the environment

 Now you can install packages without affecting your global Python setup:

 ```bash
pip install ebooklib
 ```

4. Deactivate the environment

 When you're done, simply run:

 ```bash
 deactivate
 ```

## Install library packages

Install the specified python packages.

  ```bash
  pip install -r requirements.txt
  ```

On the other hand, you can install individual library packages on a per-project basis depending on your needs.

The list of individual library package that the application uses:

* epub metadata
  
  * `EbookLib`

    Ebook library which can handle EPUB2/EPUB3 format.

    ```bash
    pip install ebooklib
    ```

## Using the utility

* This utility allows to read information from a EPUB file.

* Run the utility:

  ```bash
  python epubscan.py <epub_file_name>
  ```
  
## Running Tests

This project includes unit tests to verify the functionality of the script.

### Using the standard library test runner

From the project root:

```bash
python -m unittest discover -s tests -v
```

### Optional: using pytest

If you prefer pytest, install it first in your virtual environment:

```bash
pip install pytest
```

Execute the tests:

```bash
pytest -q
```

## License

This code is released under the MIT License. See LICENSE file.