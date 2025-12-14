import os
from PyPDF2 import PdfMerger, PdfReader, PdfWriter

def merge_pdfs(pdf_list, output_name):
    merger = PdfMerger()

    for pdf in pdf_list:
        # Check file exists
        if not os.path.exists(pdf):
            print(f"❌ Error: File not found -> {pdf}")
            print("Please check the file name and try again.")
            merger.close()
            return

        # Check file is not empty
        if os.path.getsize(pdf) == 0:
            print(f"❌ Error: File is empty -> {pdf}")
            print("Open the file and check if it is a valid PDF.")
            merger.close()
            return

        try:
            merger.append(pdf)
        except Exception as e:
            print(f"❌ Error while reading {pdf}: {e}")
            merger.close()
            return

    merger.write(output_name)
    merger.close()
    print(f"✅ Merged file saved as: {output_name}")

def split_pdf(input_pdf):
    # ensure file exists
    if not os.path.exists(input_pdf):
        print(f"❌ Error: File not found -> {input_pdf}")
        return

    if os.path.getsize(input_pdf) == 0:
        print(f"❌ Error: File is empty -> {input_pdf}")
        return

    try:
        reader = PdfReader(input_pdf)
    except Exception as e:
        print(f"❌ Error while opening {input_pdf}: {e}")
        return

    num_pages = len(reader.pages)
    if num_pages == 0:
        print("❌ This PDF has no pages.")
        return

    base_name = os.path.splitext(os.path.basename(input_pdf))[0]

    print(f"ℹ️ {input_pdf} has {num_pages} pages.")
    print("Each page will be saved as a separate PDF.")

    for i in range(num_pages):
        writer = PdfWriter()
        writer.add_page(reader.pages[i])
        out_name = f"{base_name}_page_{i+1}.pdf"
        with open(out_name, "wb") as f:
            writer.write(f)
        print(f"✅ Saved: {out_name}")

    print("🎉 Splitting complete!")

def extract_range(input_pdf, start_page, end_page, output_name):
    # file checks
    if not os.path.exists(input_pdf):
        print(f"❌ Error: File not found -> {input_pdf}")
        return

    if os.path.getsize(input_pdf) == 0:
        print(f"❌ Error: File is empty -> {input_pdf}")
        return

    try:
        reader = PdfReader(input_pdf)
    except Exception as e:
        print(f"❌ Error while opening {input_pdf}: {e}")
        return

    num_pages = len(reader.pages)
    if num_pages == 0:
        print("❌ This PDF has no pages.")
        return

    # validate range (user input is 1-based)
    if start_page < 1 or end_page < 1 or start_page > end_page or end_page > num_pages:
        print(f"❌ Invalid page range. This PDF has {num_pages} pages.")
        print("Make sure: 1 <= start <= end <= total pages.")
        return

    writer = PdfWriter()

    # convert to 0-based index
    for i in range(start_page - 1, end_page):
        writer.add_page(reader.pages[i])

    with open(output_name, "wb") as f:
        writer.write(f)

    print(f"✅ Saved selected pages {start_page}-{end_page} as: {output_name}")

def handle_merge():
    print("\n--- MERGE PDFs ---")
    count = int(input("How many PDF files do you want to merge? : "))

    pdf_files = []

    for i in range(count):
        file_name = input(f"Enter PDF file {i+1} name (with or without .pdf) : ").strip()

        # If user forgot .pdf, add it
        if not file_name.lower().endswith(".pdf"):
            file_name = file_name + ".pdf"

        pdf_files.append(file_name)

    output_name = input("Enter output PDF file name (with or without .pdf): ").strip()
    if not output_name.lower().endswith(".pdf"):
        output_name = output_name + ".pdf"

    merge_pdfs(pdf_files, output_name)

def handle_split():
    print("\n--- SPLIT PDF INTO SINGLE PAGES ---")
    file_name = input("Enter PDF file name to split (with or without .pdf): ").strip()
    if not file_name.lower().endswith(".pdf"):
        file_name = file_name + ".pdf"

    split_pdf(file_name)

def handle_extract_range():
    print("\n--- EXTRACT PAGE RANGE ---")
    file_name = input("Enter PDF file name (with or without .pdf): ").strip()
    if not file_name.lower().endswith(".pdf"):
        file_name = file_name + ".pdf"

    try:
        start_page = int(input("Enter start page (1-based): ").strip())
        end_page = int(input("Enter end page (1-based): ").strip())
    except ValueError:
        print("❌ Please enter valid numbers for pages.")
        return

    output_name = input("Enter output file name (with or without .pdf): ").strip()
    if not output_name.lower().endswith(".pdf"):
        output_name = output_name + ".pdf"

    extract_range(file_name, start_page, end_page, output_name)

def main():
    while True:
        print("\n==============================")
        print("   PDF TOOL v4 - MAIN MENU")
        print("==============================")
        print("1) Merge PDFs")
        print("2) Split PDF into single pages")
        print("3) Extract selected page range")
        print("4) Exit")
        choice = input("Enter your choice (1/2/3/4): ").strip()

        if choice == "1":
            handle_merge()
        elif choice == "2":
            handle_split()
        elif choice == "3":
            handle_extract_range()
        elif choice == "4":
            print("👋 Exiting... Bye!")
            break
        else:
            print("❌ Invalid choice, please enter 1, 2, 3, or 4.")

if __name__ == "__main__":
    main()
