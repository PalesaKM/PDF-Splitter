import streamlit as st
from PyPDF2 import PdfReader, PdfWriter
import pandas as pd
import zipfile
import io
import os



st.set_page_config(
    page_title="PDF Assistant",
    layout="centered"
)

st.title("📄 PDF Assistant")



tab1, tab2, tab3, tab4 = st.tabs([
    "📄 PDF Splitter",
    "📑 ID Checker",
    "✏️ PDF Renamer",
    "🧼 Filename Cleaner"
])



with tab1:

    st.subheader("📄 PDF Splitter")

    uploaded_file = st.file_uploader(
        "Upload a PDF file",
        type="pdf",
        key="splitter_upload"
    )

    if uploaded_file:

        try:
            reader = PdfReader(uploaded_file)
            total_pages = len(reader.pages)

            st.success(f"✅ PDF uploaded successfully! Total pages: {total_pages}")

            
            zip_buffer = io.BytesIO()

            with zipfile.ZipFile(
                zip_buffer,
                mode="w",
                compression=zipfile.ZIP_DEFLATED
            ) as zip_file:

                for i, page in enumerate(reader.pages):

                    writer = PdfWriter()
                    writer.add_page(page)

                    page_bytes = io.BytesIO()
                    writer.write(page_bytes)
                    page_bytes.seek(0)

                    zip_file.writestr(
                        f"page_{i + 1}.pdf",
                        page_bytes.read()
                    )

            zip_buffer.seek(0)

            st.download_button(
                label="📦 Download Split PDFs",
                data=zip_buffer,
                file_name="split_pages.zip",
                mime="application/zip"
            )

            st.caption(
                "📁 The ZIP file will download to your browser's default Downloads folder."
            )

        except Exception as e:
            st.error(f"❌ Error: {e}")

    st.markdown("---")

    st.subheader("💬 Rate This Tool")

    rating = st.slider(
        "How useful was this tool?",
        min_value=1,
        max_value=5,
        value=3,
        format="%d ⭐",
        key="splitter_rating"
    )

    if st.button("Submit Rating", key="splitter_button"):
        st.success(f"Thank you for rating this tool {rating} out of 5 ⭐")



with tab2:

    st.subheader("📑 ID Checker")

    excel_file = st.file_uploader(
        "Upload Excel workbook",
        type=["xlsx", "xls"],
        key="id_excel"
    )

    pdf_files = st.file_uploader(
        "Upload PDF files named with ID numbers",
        type="pdf",
        accept_multiple_files=True,
        key="id_pdfs"
    )

    if excel_file and pdf_files:

        try:

            
            xlsx = pd.ExcelFile(excel_file)

            
            sheet = st.selectbox(
                "Select worksheet",
                xlsx.sheet_names,
                key="id_sheet"
            )

            df = pd.read_excel(xlsx, sheet_name=sheet)

           
            id_column = st.selectbox(
                "Select the column containing ID numbers",
                df.columns,
                key="id_column"
            )

            
            excel_ids = (
                df[id_column]
                .astype(str)
                .str.strip()
                .str.replace(r"\s+", "", regex=True)
                .str.replace("\u00A0", "")
                .tolist()
            )

            
            pdf_ids = [
                os.path.splitext(file.name)[0]
                .strip()
                .replace(" ", "")
                .replace("\u00A0", "")
                for file in pdf_files
            ]

            
            matched = set(pdf_ids) & set(excel_ids)
            missing = set(excel_ids) - set(pdf_ids)
            extra = set(pdf_ids) - set(excel_ids)

            st.success(f"✅ {len(matched)} matched")
            st.warning(f"⚠️ {len(missing)} missing")
            st.info(f"📎 {len(extra)} extra uploaded PDFs")

            with st.expander("✅ Matched IDs"):
                st.write(sorted(matched))

            with st.expander("⚠️ Missing IDs"):
                st.write(sorted(missing))

            with st.expander("📎 Extra Uploaded PDFs"):
                st.write(sorted(extra))

            with st.expander("🔍 Preview Cleaned Data"):
                st.write("Excel IDs:", excel_ids[:10])
                st.write("PDF IDs:", pdf_ids[:10])

        except Exception as e:
            st.error(f"❌ Error: {e}")



with tab3:

    st.subheader("✏️ PDF Renamer")

    excel_file = st.file_uploader(
        "Upload Excel workbook",
        type=["xlsx", "xls"],
        key="rename_excel"
    )

    pdf_files = st.file_uploader(
        "Upload PDFs to rename",
        type="pdf",
        accept_multiple_files=True,
        key="rename_pdfs"
    )

    if excel_file and pdf_files:

        try:

            
            xlsx = pd.ExcelFile(excel_file)

            
            sheet = st.selectbox(
                "Select worksheet",
                xlsx.sheet_names,
                key="rename_sheet"
            )

          
            df = pd.read_excel(xlsx, sheet_name=sheet)

            cols = df.columns.tolist()

            if len(cols) < 2:
                st.error(
                    "⚠️ Excel must contain at least 2 columns."
                )

            else:

                old_col = st.selectbox(
                    "Select current filename column",
                    cols,
                    key="old_col"
                )

                new_col = st.selectbox(
                    "Select new filename column",
                    cols,
                    index=1,
                    key="new_col"
                )

                
                rename_map = dict(zip(
                    df[old_col].astype(str).str.strip(),
                    df[new_col].astype(str).str.strip()
                ))

                renamed_zip = io.BytesIO()

                unmatched_files = []

                with zipfile.ZipFile(
                    renamed_zip,
                    "w",
                    zipfile.ZIP_DEFLATED
                ) as zipf:

                    for file in pdf_files:

                        
                        base_name = (
                            os.path.splitext(file.name)[0]
                            .split("_")[0]
                            .strip()
                        )

                        if base_name in rename_map:

                            new_name = (
                                rename_map[base_name] + ".pdf"
                            )

                            zipf.writestr(
                                new_name,
                                file.read()
                            )

                        else:
                            unmatched_files.append(file.name)

                renamed_zip.seek(0)

                st.download_button(
                    "📦 Download Renamed PDFs",
                    data=renamed_zip,
                    file_name="renamed_pdfs.zip",
                    mime="application/zip"
                )

                st.success("✅ PDFs renamed successfully!")

                with st.expander("🔍 Preview Renamed Files"):

                    for file in pdf_files[:10]:

                        cleaned = (
                            os.path.splitext(file.name)[0]
                            .split("_")[0]
                            .strip()
                        )

                        mapped_name = rename_map.get(
                            cleaned,
                            "❌ No match"
                        )

                        st.write(
                            f"{file.name} ➡️ {mapped_name}"
                        )

                if unmatched_files:

                    st.warning(
                        f"⚠️ {len(unmatched_files)} unmatched file(s)"
                    )

                    with st.expander("🚫 Unmatched Files"):
                        st.write(unmatched_files)

        except Exception as e:
            st.error(f"❌ Error: {e}")



with tab4:

    st.subheader(
        "🧼 Filename Cleaner"
    )

    st.caption(
        "Removes everything after the first underscore (_) in PDF filenames."
    )

    uploaded_files = st.file_uploader(
        "Upload PDF files",
        type="pdf",
        accept_multiple_files=True,
        key="cleaner_upload"
    )

    if uploaded_files:

        try:

            cleaned_zip = io.BytesIO()

            with zipfile.ZipFile(
                cleaned_zip,
                "w",
                zipfile.ZIP_DEFLATED
            ) as zipf:

                for file in uploaded_files:

                    original_name = file.name

                   
                    base_name = (
                        os.path.splitext(original_name)[0]
                        .split("_")[0]
                        .strip()
                    )

                    new_name = base_name + ".pdf"

                    zipf.writestr(
                        new_name,
                        file.read()
                    )

            cleaned_zip.seek(0)

            st.download_button(
                label="📦 Download Cleaned PDFs",
                data=cleaned_zip,
                file_name="cleaned_pdfs.zip",
                mime="application/zip"
            )

            st.success(
                f"✅ {len(uploaded_files)} file(s) cleaned successfully!"
            )

            with st.expander("🔍 Preview Cleaned Filenames"):

                for file in uploaded_files[:10]:

                    original = file.name

                    cleaned = (
                        os.path.splitext(original)[0]
                        .split("_")[0]
                        .strip()
                        + ".pdf"
                    )

                    st.write(
                        f"{original} ➡️ {cleaned}"
                    )

        except Exception as e:
            st.error(f"❌ Error: {e}")



st.markdown("---")

st.markdown(
    """
    <div style='text-align: center; color: gray;'>
        Built with 💻 by <strong>Palesa</strong> for automation
    </div>
    """,
    unsafe_allow_html=True
)