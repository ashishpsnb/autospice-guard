import re

MOCK_PAGES = [
    {
        "id": "101",
        "title": "SYS-01: LKA System Requirements Specification",
        "type": "system_requirement",
        "content": """
        <h1>LKA System Requirements Specification</h1>
        <p>This document specifies the system-level requirements for the Lane Keep Assist (LKA) system.</p>
        
        <h2>Requirements List</h2>
        <ul>
            <li><strong>SYS_REQ_001</strong>: The LKA system shall automatically detect lane departures using forward-facing cameras.</li>
            <li><strong>SYS_REQ_002</strong>: The LKA system shall apply corrective steering torque to keep the vehicle within the lane boundaries.</li>
            <li><strong>SYS_REQ_003</strong>: The LKA system shall immediately suppress steering assistance when the driver indicates a lane change via the turn signal or when driver steering torque exceeds 2.5 Nm.</li>
            <li><strong>SYS_REQ_004</strong>: The LKA system shall notify the driver via haptic warning on the steering wheel and visual alert on the instrument cluster when lane markings are lost or confidence is low.</li>
        </ul>
        """,
        "metadata": {"author": "Dr. Hans Schmidt", "last_updated": "2026-01-15", "views": 150}
    },
    {
        "id": "201",
        "title": "SWE-01: LKA Software Requirements Specification",
        "type": "software_requirement",
        "content": """
        <h1>LKA Software Requirements Specification</h1>
        <p>This document details the software requirements (SWE.1) for LKA, tracing back to SYS-01.</p>
        
        <h2>Software Requirements</h2>
        <div class="requirement" id="LKA_SWR_001">
            <h3>LKA_SWR_001: Lane Detection Processing Rate</h3>
            <p><strong>Description:</strong> The lane detection module software shall process incoming camera video frames at a rate of 30 Hz &plusmn; 2 Hz.</p>
            <p><strong>Traceability:</strong> Traces to SYS_REQ_001</p>
        </div>
        
        <div class="requirement" id="LKA_SWR_002">
            <h3>LKA_SWR_002: Steering Torque Intervention Trigger</h3>
            <p><strong>Description:</strong> When the vehicle's lateral offset from the lane center exceeds 0.3 meters and the turn signal is inactive, the controller software shall initiate a steering torque request.</p>
            <p><strong>Traceability:</strong> Traces to SYS_REQ_002, SYS_REQ_003</p>
        </div>
        
        <div class="requirement" id="LKA_SWR_003">
            <h3>LKA_SWR_003: Torque Ramp-up Limit</h3>
            <p><strong>Description:</strong> The software steer controller shall limit the ramp rate of the steering torque request to a maximum of 3.0 Nm/s to ensure driver comfort.</p>
            <p><strong>Traceability:</strong> Traces to SYS_REQ_002</p>
        </div>
        
        <div class="requirement" id="LKA_SWR_004">
            <h3>LKA_SWR_004: Steering Smoothness (DEFECT: Ambiguous)</h3>
            <p><strong>Description:</strong> The LKA steer control algorithm should execute lane keeping very smoothly and fast under normal driving conditions so that the driver feels comfortable.</p>
            <p><strong>Traceability:</strong> Traces to SYS_REQ_002</p>
        </div>
        
        <div class="requirement" id="LKA_SWR_005">
            <h3>LKA_SWR_005: Store User Cabin Temp (DEFECT: Out of Scope / Orphaned)</h3>
            <p><strong>Description:</strong> The steering wheel controller software shall store the driver's preferred heating temperature and restore it upon vehicle ignition.</p>
            <p><strong>Traceability:</strong> None</p>
        </div>
        """,
        "metadata": {"author": "Elena Rostova", "last_updated": "2026-03-22", "views": 84}
    },
    {
        "id": "301",
        "title": "SWE-02: LKA Software Architectural Design",
        "type": "architecture",
        "content": """
        <h1>LKA Software Architectural Design Description</h1>
        <p>Architectural design (SWE.2) showing modules and interfaces for LKA controller software.</p>
        
        <h2>Architectural Components</h2>
        <ul>
            <li><strong>LKA_ARCH_001 (Lane Marker Processing Module)</strong>: Responsible for reading video frames and computing lane polynomial coefficients. Implements LKA_SWR_001.</li>
            <li><strong>LKA_ARCH_002 (LKA Steer Logic Module)</strong>: Contains decision logic to trigger torque requests. Implements LKA_SWR_002 and LKA_SWR_003.</li>
            <li><strong>LKA_ARCH_003 (Driver Notification Module)</strong>: Triggers warnings on the steering wheel haptic motor. (DEFECT: Implements SYS_REQ_004 directly, skipping SWE.1 software requirements specification).</li>
        </ul>
        """,
        "metadata": {"author": "Dieter Bohlen", "last_updated": "2026-02-10", "views": 45}
    },
    {
        "id": "401",
        "title": "SWE-06: LKA Software Test Specification",
        "type": "test_case",
        "content": """
        <h1>LKA Software Verification Specification (SWE.6)</h1>
        <p>Test cases for verifying the software requirements listed in SWE-01.</p>
        
        <h2>Test Cases</h2>
        <table border="1">
            <tr>
                <th>Test ID</th>
                <th>Test Description</th>
                <th>Verifies Requirement</th>
                <th>Expected Result</th>
            </tr>
            <tr>
                <td><strong>LKA_TC_001</strong></td>
                <td>Feed a simulated video stream at 30Hz and verify processing rate is met.</td>
                <td>LKA_SWR_001</td>
                <td>Frame processing time is consistently &lt; 33.3ms.</td>
            </tr>
            <tr>
                <td><strong>LKA_TC_002</strong></td>
                <td>Simulate vehicle drift to lateral offset 0.35m with turn signal OFF.</td>
                <td>LKA_SWR_002</td>
                <td>Steering torque request is sent within 50ms of departure detection.</td>
            </tr>
            <tr>
                <td><strong>LKA_TC_003</strong></td>
                <td>Command maximum lateral correction and log steering torque ramp rate.</td>
                <td>LKA_SWR_003</td>
                <td>Calculated torque slope does not exceed 3.0 Nm/s.</td>
            </tr>
        </table>
        """,
        "metadata": {"author": "Amelie Poulin", "last_updated": "2026-04-01", "views": 62}
    }
]

class MockConfluenceClient:
    """Mock client mimicking the atlassian-python-api Confluence client for space queries."""
    
    def __init__(self):
        self.pages = MOCK_PAGES
        
    def get_space_pages(self, space_key="ADAS"):
        return self.pages

    def get_page_by_id(self, page_id):
        for p in self.pages:
            if p["id"] == page_id:
                return p
        return None
        
    def update_page(self, page_id, title, body):
        for p in self.pages:
            if p["id"] == page_id:
                p["title"] = title
                p["content"] = body
                return True
        return False

def parse_mock_space_structure():
    """Helper to parse the requirements, designs, and tests from mock data into structured objects."""
    sys_reqs = []
    sw_reqs = []
    archs = []
    test_cases = []
    
    for page in MOCK_PAGES:
        content = page["content"]
        
        if page["type"] == "system_requirement":
            # Extract SYS_REQ_XXX
            matches = re.findall(r"<strong>(SYS_REQ_\d+)</strong>:\s*(.*?)(?=</li>|</ul>)", content, re.DOTALL)
            for m in matches:
                sys_reqs.append({
                    "id": m[0],
                    "text": m[1].strip(),
                    "source_page_id": page["id"]
                })
                
        elif page["type"] == "software_requirement":
            # Extract LKA_SWR_XXX
            matches = re.finditer(r'<div class="requirement" id="(LKA_SWR_\d+)">\s*<h3>.*?: (.*?)</h3>\s*<p><strong>Description:</strong>\s*(.*?)</p>\s*<p><strong>Traceability:</strong>\s*(.*?)</p>', content, re.DOTALL)
            for m in matches:
                req_id = m.group(1)
                title = m.group(2)
                desc = m.group(3)
                trace = m.group(4)
                
                # Parse traces
                trace_links = [t.strip() for t in re.findall(r'SYS_REQ_\d+', trace)]
                sw_reqs.append({
                    "id": req_id,
                    "title": title,
                    "text": desc.strip(),
                    "traceability": trace_links,
                    "source_page_id": page["id"]
                })
                
        elif page["type"] == "architecture":
            # Extract LKA_ARCH_XXX
            matches = re.findall(r"<strong>(LKA_ARCH_\d+)\s*\((.*?)\)</strong>:\s*(.*?)(?=\. Implements\s*(.*?)\.|</li>|</ul>)", content, re.DOTALL)
            # Match implements links in the text
            implements_matches = re.finditer(r"<strong>(LKA_ARCH_\d+).*?Implements\s*(.*?)\.", content, re.DOTALL)
            impl_dict = {}
            for im in implements_matches:
                arch_id = im.group(1)
                impl_str = im.group(2)
                impl_links = [x.strip() for x in re.findall(r'(?:LKA_SWR_\d+|SYS_REQ_\d+)', impl_str)]
                impl_dict[arch_id] = impl_links
                
            for m in matches:
                arch_id = m[0]
                name = m[1]
                desc = m[2]
                archs.append({
                    "id": arch_id,
                    "name": name,
                    "text": desc.strip(),
                    "implements": impl_dict.get(arch_id, []),
                    "source_page_id": page["id"]
                })
                
        elif page["type"] == "test_case":
            # Extract test cases from table
            rows = re.findall(r"<tr>\s*<td><strong>(LKA_TC_\d+)</strong></td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*</tr>", content, re.DOTALL)
            for r in rows:
                tc_id = r[0]
                desc = r[1]
                verifies = [v.strip() for v in re.findall(r'LKA_SWR_\d+', r[2])]
                expected = r[3]
                test_cases.append({
                    "id": tc_id,
                    "text": desc.strip(),
                    "verifies": verifies,
                    "expected": expected.strip(),
                    "source_page_id": page["id"]
                })
                
    return {
        "system_requirements": sys_reqs,
        "software_requirements": sw_reqs,
        "architecture_components": archs,
        "test_cases": test_cases
    }
