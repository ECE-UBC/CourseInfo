# UBC ECE CourseInfo

We maintain course syllabi and templates for Electrical and Computer Engineering (ECE) courses at the University of British Columbia (UBC). The templates provide fields for the syllabus content required by UBC Senate Policy V-130 and for engineering accreditation details such as graduate attributes and accreditation units. [UBC Senate Policy V-130](https://vancouver.calendar.ubc.ca/campus-wide-policies-and-regulations/content-and-distribution-course-syllabi)

## Start a syllabus

Copy the template for the format you want to edit.

| Format | Template |
| --- | --- |
| Word | [Syllabus.docx](syllabus/templates/Syllabus.docx) |
| LaTeX | [Syllabus.tex](syllabus/templates/Syllabus.tex) |
| Markdown | [Syllabus.md](syllabus/templates/Syllabus.md) |

Each template has seven sections, with tables for graduate attributes, accreditation units, and 13 teaching weeks. Replace the placeholders with verified course information and adjust the weekly table to match the course schedule. Use week numbers and relative assessment periods if you plan to reuse the syllabus across offerings.

### Fonts

The templates use IBM Plex Sans for body text, IBM Plex Serif for the course title, and IBM Plex Mono for labels. The LaTeX template uses Charis SIL for the Musqueam name in the place-of-learning statement. The font directories contain the files and their SIL Open Font License notices. [IBM Plex](syllabus/fonts/ibm-plex/) · [Charis SIL](syllabus/fonts/charis-sil/)

For Word, install the bundled IBM Plex OpenType (`.otf`) files through your operating system and reopen Word. Each IBM Plex family comes in Regular, Bold, Italic, and Bold Italic.

To build a Portable Document Format (PDF) copy from the self-contained LaTeX template, install XeLaTeX and `latexmk`, then run the following command from the repository root.

```sh
OPENTYPEFONTS="$PWD/syllabus/fonts/ibm-plex:" \
TTFONTS="$PWD/syllabus/fonts/charis-sil:" \
latexmk -xelatex syllabus/templates/Syllabus.tex
```

The two variables put the bundled fonts first in XeLaTeX's search paths. The trailing colons retain the default search paths. To build a course syllabus, substitute its `.tex` file for the template path. If you move the template outside the repository, then use absolute paths to the font directories or install the fonts on your system. The template falls back to Latin Modern when IBM Plex is unavailable and requires Charis SIL for the place-of-learning statement.

## Convert a syllabus

The converter takes a Word, Markdown, or LaTeX syllabus and writes it in either of the other two formats. It requires Python 3.10 or later and Pandoc 3.x.

### Install Pandoc

Use the command for your operating system.

| Operating system | Installation command |
| --- | --- |
| macOS with Homebrew | `brew install pandoc` |
| Windows with WinGet | `winget install --source winget --exact --id JohnMacFarlane.Pandoc` |
| Debian or Ubuntu | `sudo apt install pandoc` |

If your package manager offers Pandoc 2.x or you prefer an installer, then download the Pandoc 3.x package for your operating system and processor. Open the `.pkg` installer on macOS or the `.msi` installer on Windows. On Debian or Ubuntu, run `sudo dpkg -i` followed by the path to the downloaded `.deb` file. For other Linux distributions, follow the tarball instructions. [Pandoc releases](https://github.com/jgm/pandoc/releases) · [Pandoc installation guide](https://pandoc.org/installing.html)

Open a new terminal and run `pandoc --version`. The first line should report Pandoc 3.x. The converter looks for `pandoc` on your terminal's `PATH`.

### Set up the converter

Run these commands from the repository root to install the Python dependency in a virtual environment and display the converter's options.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r syllabus/requirements.txt
python syllabus/convert.py --help
```

Pass the input path and a new output path in an existing directory. The converter selects the formats from the filename extensions and refuses to overwrite an existing file. The commands below use the CPEN 211 syllabus as input.

| From | To | Command |
| --- | --- | --- |
| Markdown | Word | `python syllabus/convert.py courses/CPEN211/CPEN211_Syllabus.md CPEN211_FromMarkdown.docx` |
| Markdown | LaTeX | `python syllabus/convert.py courses/CPEN211/CPEN211_Syllabus.md CPEN211_FromMarkdown.tex` |
| Word | Markdown | `python syllabus/convert.py courses/CPEN211/CPEN211_Syllabus.docx CPEN211_FromWord.md` |
| Word | LaTeX | `python syllabus/convert.py courses/CPEN211/CPEN211_Syllabus.docx CPEN211_FromWord.tex` |
| LaTeX | Markdown | `python syllabus/convert.py courses/CPEN211/CPEN211_Syllabus.tex CPEN211_FromLaTeX.md` |
| LaTeX | Word | `python syllabus/convert.py courses/CPEN211/CPEN211_Syllabus.tex CPEN211_FromLaTeX.docx` |

The converter carries text, headings, tables, links, and ordinary inline formatting across formats. Each format controls its own typography and page breaks. Keep one editable copy as your source. If you edit copies in two formats, then compare them before incorporating changes from both. To build a PDF, compile the LaTeX file with XeLaTeX or export from Word to use the Word layout.

### Editing files for conversion

Keep the structure that the converter uses to identify headings, text, and tables. Review markup in Word, custom LaTeX commands, figures, and merged or nested tables fall outside the supported syllabus format.

- For Markdown, keep the metadata header at the top of the file, the comments that mark content blocks, and the section order. Use a course code without spaces in `course_code` (for example, `ELEC201`) and put the displayed code, title, and credits in the title heading. Keep the template's table columns and add or remove body rows as needed. Use `<br>` for a line break inside a cell and `\|` for a literal vertical bar.
- For Word, keep the template's paragraph and table styles and resolve tracked changes and review comments before converting. For Word output, the converter uses the bundled Word syllabus if it finds one for the course code. Otherwise, it uses the blank Word template. Pass `--reference path/to/layout.docx` to use a Word file with the same structure as your input, such as a capstone layout with a second weekly table.
- For LaTeX, edit the document body and retain the syllabus commands, block comments, and markup around each table. If a header row repeats across pages, then update both copies of the row in the source. The converter reads the first copy. It accepts the LaTeX files in `courses/` and the files it generates.

## Course files

The [courses directory](courses/) has one folder per course code. Each folder contains the editable `<COURSE>_Syllabus.md`, `<COURSE>_Syllabus.docx`, and `<COURSE>_Syllabus.tex` files. The Word export is `<COURSE>_Syllabus.pdf`, and the LaTeX export is `<COURSE>_Syllabus_LaTeX.pdf`.
