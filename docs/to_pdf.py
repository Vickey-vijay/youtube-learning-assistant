"""Opens the report in Microsoft Word, refreshes the table of contents and saves DOCX and PDF."""
import os
import win32com.client

here = os.path.dirname(os.path.abspath(__file__))
docx = os.path.join(here, "YouTube_Learning_Assistant_Report.docx")
pdf = os.path.join(here, "YouTube_Learning_Assistant_Report.pdf")
word = win32com.client.Dispatch("Word.Application")
word.Visible = False
try:
    d = word.Documents.Open(docx)
    d.Repaginate()
    for toc in d.TablesOfContents:
        toc.Update()
    d.Fields.Update()
    d.Repaginate()
    d.Save()
    d.ExportAsFixedFormat(pdf, 17)
    print("pages:", d.ComputeStatistics(2))
    d.Close(False)
finally:
    word.Quit()
