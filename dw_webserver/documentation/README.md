Home

# Digital Wolfram Webserver developer documentation
This documentation serves to clarify the structure and contents of the various components of the digital wolfram data logger, with a focus on the Webserver and its corresponding browser-based client.

## Content
1. [Structure](./structure.md)
    1. [Webserver](./webserver.md)
    2. [Algoritm](./algorithm.md)
2. [Demonstration](./demo.md)

## Links
Other Documentation items that may be relevant for interactions with he webserver:
- Primary [README](/README.md) of the Application
- [Configuration](/dw_webserver/config/) files of the application

# Git hooks
A pre-commit Hook was used to conver this markdown documentation to pdf for better accesssability.
This hook requires the packages pandoc and texlive-xetex.
```
sudo apt-get install pandoc
sudo apt-get install texlive-xetex
```
The pre-commit hook was written as a shell script:
```
#!/bin/sh
# Directory containing Markdown files
MD_DIR="./dw_webserver/documentation"  # ; needed for system agnostic behavior
PDF_DIR="./dw_webserver/documentation/pdf"
mkdir -p "$PDF_DIR"
# Loop through all markdown files and convert to PDF
for file in "$MD_DIR"/*.md; do
    [ -e "$file" ] || continue  # skip if no markdown files
    base=$(basename "$file" .md)
    echo "Converting $file → $PDF_DIR/$base.pdf"
    pandoc "$file" --pdf-engine=xelatex -o "$PDF_DIR/$base.pdf"
    if [ $? -ne 0 ]; then
        echo "PDF generation failed for $file. Aborting commit."
        exit 1
    fi
done
```
It should be placed in a file  <code>\<project root\>/.git/hooks/pre-commit</code>. (That is pre-commit without file ending!). If editing in windows, make sure to have the whitespace set to only append Linefeed (= \\n) at the end of the line! (standard for windows is carriage return and linefeed = \\r\\n)
