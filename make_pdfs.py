from fpdf import FPDF
import os

# Create the data folder if it doesn't exist yet
os.makedirs('./data', exist_ok=True)

print("Generating PDFs...")

# 1. Generate HR_Policy.pdf
pdf_hr = FPDF()
pdf_hr.add_page()
pdf_hr.set_font("Arial", size=12)
pdf_hr.cell(200, 10, txt="Enterprise Employee Leave Policy", ln=1, align='C')
pdf_hr.ln(10)
pdf_hr.multi_cell(0, 10, txt="This document outlines the official leave guidelines for all full-time employees. Employees are eligible for 24 paid leaves annually. Paid leaves accrue on a monthly basis and must be approved by a direct manager at least two weeks in advance.")
pdf_hr.output("./data/HR_Policy.pdf")
print(" - Created HR_Policy.pdf")

# 2. Generate Customer_Policy.pdf
pdf_customer = FPDF()
pdf_customer.add_page()
pdf_customer.set_font("Arial", size=12)
pdf_customer.cell(200, 10, txt="Customer Return and Refund Guidelines", ln=1, align='C')
pdf_customer.ln(10)
pdf_customer.multi_cell(0, 10, txt="We strive to provide the best experience for our users. If a client is unsatisfied with their purchase, refunds are allowed within 30 days of the original transaction date. A valid receipt or invoice is required to process any refund requests.")
pdf_customer.output("./data/Customer_Policy.pdf")
print(" - Created Customer_Policy.pdf")

print("Success! You can now run your ingest.py script.")