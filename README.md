# PDF Assistant

A local web-based PDF utility tool built with Streamlit and Python.

This application helps teams quickly process PDF documents through an easy-to-use browser interface.

---

# Features

## PDF Splitter
- Upload a PDF
- Split every page into separate PDFs
- Download all pages in a ZIP file

---

## ID Checker
- Upload an Excel workbook
- Upload PDF files named with ID numbers
- Compare uploaded PDFs against IDs in Excel
- Detect:
  - Matched IDs
  - Missing IDs
  - Extra PDFs

---

## PDF Renamer
- Upload an Excel workbook
- Batch rename PDFs using Excel mappings
- Automatically removes everything after `_` before matching
- Download renamed PDFs as ZIP

---

## Filename Cleaner
- Upload PDF files
- Removes everything after the first underscore `_`

Example:

```text
1234567890_John_Doe.pdf
```

becomes:

```text
1234567890.pdf
```

- Download cleaned PDFs as ZIP

---

# Technologies Used

- Python
- Streamlit
- PyPDF2
- Pandas
- OpenPyXL
- ZipFile

---

# How to Run the App

## 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/PDF-Splitter.git
```

## 2. Navigate to the Project Folder

```bash
cd PDF-Splitter
```

## 3. Install Requirements

```bash
pip install -r requirements.txt
```

## 4. Run the Application

```bash
streamlit run app.py
```

---

# Project Structure

```text
PDF-Splitter/
│
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

---

# Future Improvements

- PDF Merger
- Password-protected PDFs
- Folder uploads
- CSV export reports
- Dark mode UI
- Internal deployment

---

# Author

Built with 💻 by Palesa for the team ✨
