import os
import subprocess
from tools.mock_adas_space import parse_mock_space_structure
from agent.aspice_rules import AutoSPICEAuditor
from reports.pdf_generator import generate_aspice_pdf_report

def main():
    print("🚗 AutoSPICE-Guard: Running compliance audit...")
    
    # 1. Load mock ADAS Confluence data
    data = parse_mock_space_structure()
    
    # 2. Initialize the Auditor
    auditor = AutoSPICEAuditor()
    
    # 3. Audit Traceability
    G, findings = auditor.audit_traceability(data)
    print(f"  - Traceability Audit: Found {len(findings)} compliance gaps.")
    
    # 4. Audit Requirements Quality
    print("  - Evaluating Software Requirements text quality (SWE.1)...")
    qual_results = {}
    for req in data["software_requirements"]:
        res = auditor.evaluate_requirement_quality(req["id"], req["title"], req["text"])
        qual_results[req["id"]] = res
        status = res.get("status", "Compliant")
        print(f"    * {req['id']}: {status}")
        
    # 5. Generate and Save PDF Report
    print("  - Generating PDF compliance scorecard...")
    pdf_content = generate_aspice_pdf_report(data, findings, qual_results)
    
    pdf_filename = "AutoSPICE_Guard_Compliance_Report.pdf"
    with open(pdf_filename, "wb") as f:
        f.write(pdf_content)
        
    output_path = os.path.abspath(pdf_filename)
    print(f"\n✅ Report generated successfully at:\n{output_path}")
    
    # 6. Try to open the PDF automatically
    print("  - Opening PDF report...")
    try:
        os.startfile(output_path)
    except AttributeError:
        # Fallback for non-Windows systems
        if os.name == 'posix':
            subprocess.call(('open', output_path))
        else:
            print("Please open the PDF manually from the folder.")
    except Exception as e:
        print(f"Could not open PDF automatically: {e}. You can open it manually in your file manager.")

if __name__ == "__main__":
    main()
