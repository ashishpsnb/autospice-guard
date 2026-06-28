import os
import json
import networkx as nx
from google import genai
from google.genai import types
from google.genai.errors import APIError
from config import GEMINI_API_KEY, IS_GEMINI_CONFIGURED

# Fallback mock evaluations when Gemini is not configured or fails
MOCK_GEMINI_EVALUATIONS = {
    "LKA_SWR_001": {
        "status": "Compliant",
        "defect_type": "None",
        "explanation": "Clear, measurable (30 Hz +- 2 Hz) and defines a single processing rate.",
        "suggested_rewrite": ""
    },
    "LKA_SWR_002": {
        "status": "Compliant",
        "defect_type": "None",
        "explanation": "Unambiguous condition (lateral offset > 0.3 meters) and clear activation logic.",
        "suggested_rewrite": ""
    },
    "LKA_SWR_003": {
        "status": "Compliant",
        "defect_type": "None",
        "explanation": "Clear maximum limit of 3.0 Nm/s, which is a measurable engineering value.",
        "suggested_rewrite": ""
    },
    "LKA_SWR_004": {
        "status": "Non-Compliant",
        "defect_type": "Ambiguity & Untestability",
        "explanation": "Contains vague adjectives: 'very smoothly', 'fast', and 'normal driving conditions'. These cannot be verified or measured in a test environment. ASPICE SWE.1 requires requirements to be clear, precise, and verifiable.",
        "suggested_rewrite": "The LKA steer control software shall request a corrective torque command where the torque rate of change does not exceed 3.0 Nm/s, and the lateral alignment settling time shall be less than 1.5 seconds following a lane departure trigger of 0.35m."
    },
    "LKA_SWR_005": {
        "status": "Non-Compliant",
        "defect_type": "Out of Scope / Orphaned",
        "explanation": "This requirement specifies storing cabin temperature preferences. This belongs to the HVAC (Heating, Ventilation, and Air Conditioning) or Body Controller system, not the Lane Keep Assist (LKA) system. It has no parent requirement in SYS-01.",
        "suggested_rewrite": "This requirement should be moved to the Body Control Module (BCM) requirements space and removed from LKA SWE.1."
    }
}

class AutoSPICEAuditor:
    def __init__(self):
        self.api_key = GEMINI_API_KEY
        self.client = None
        if IS_GEMINI_CONFIGURED:
            try:
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                print(f"Error initializing Gemini Client: {e}. Falling back to demo mode.")

    def audit_traceability(self, parsed_space):
        """Constructs a NetworkX graph to detect missing/orphaned traceability links."""
        G = nx.DiGraph()
        
        # Add nodes with metadata
        for r in parsed_space["system_requirements"]:
            G.add_node(r["id"], type="SYS_REQ", text=r["text"], page_id=r["source_page_id"])
            
        for r in parsed_space["software_requirements"]:
            G.add_node(r["id"], type="SWE_REQ", text=r["text"], title=r["title"], page_id=r["source_page_id"])
            
        for a in parsed_space["architecture_components"]:
            G.add_node(a["id"], type="SWE_ARCH", text=a["text"], name=a["name"], page_id=a["source_page_id"])
            
        for t in parsed_space["test_cases"]:
            G.add_node(t["id"], type="SWE_TEST", text=t["text"], expected=t["expected"], page_id=t["source_page_id"])
            
        # Add edges based on traceability metadata
        for r in parsed_space["software_requirements"]:
            for trace_id in r["traceability"]:
                if G.has_node(trace_id):
                    G.add_edge(r["id"], trace_id, relation="refers_to_sys")
                    
        for a in parsed_space["architecture_components"]:
            for impl_id in a["implements"]:
                if G.has_node(impl_id):
                    G.add_edge(a["id"], impl_id, relation="implements_req")
                    
        for t in parsed_space["test_cases"]:
            for ver_id in t["verifies"]:
                if G.has_node(ver_id):
                    G.add_edge(t["id"], ver_id, relation="verifies_req")
                    
        # Analyze findings
        findings = []
        
        # Check SWE_REQ Traceability to SYS_REQ (SWE.1.BP5 - Establish Bidirectional Traceability)
        for node, data in G.nodes(data=True):
            if data["type"] == "SWE_REQ":
                parents = [target for source, target in G.out_edges(node) if G.nodes[target]["type"] == "SYS_REQ"]
                if not parents:
                    findings.append({
                        "id": node,
                        "type": "Traceability Gap",
                        "component": "SWE.1 Requirements Analysis",
                        "severity": "High",
                        "description": f"Software Requirement {node} does not trace to any System Requirement (SYS.2). It is orphaned.",
                        "fix_recommendation": f"Add a traceability link mapping {node} to a corresponding SYS_REQ."
                    })
                    
                # Check for Test Verification Traceability (SWE.6.BP4)
                test_links = [source for source, target in G.in_edges(node) if G.nodes[source]["type"] == "SWE_TEST"]
                if not test_links:
                    findings.append({
                        "id": node,
                        "type": "Verification Gap",
                        "component": "SWE.6 Software Testing",
                        "severity": "Medium",
                        "description": f"Software Requirement {node} has no associated software test cases (SWE.6). Incomplete verification plan.",
                        "fix_recommendation": f"Create a test specification verifying the conditions of {node}."
                    })
                    
            elif data["type"] == "SWE_ARCH":
                # Check SWE_ARCH implements SWE_REQ (SWE.2.BP7 - Establish Bidirectional Traceability)
                req_links = [target for source, target in G.out_edges(node) if G.nodes[target]["type"] == "SWE_REQ"]
                if not req_links:
                    findings.append({
                        "id": node,
                        "type": "Architectural Traceability Gap",
                        "component": "SWE.2 Software Architecture",
                        "severity": "Medium",
                        "description": f"Architectural Component {node} ({data['name']}) has no trace to SWE.1 software requirements.",
                        "fix_recommendation": f"Link this component to the software requirement(s) it implements."
                    })
                    
        return G, findings

    def evaluate_requirement_quality(self, req_id, title, desc):
        """Uses Gemini to evaluate software requirement quality against ASPICE standards."""
        if not self.client:
            # Fall back to mock response for demo usability
            mock_eval = MOCK_GEMINI_EVALUATIONS.get(req_id, {
                "status": "Compliant",
                "defect_type": "None",
                "explanation": "Requirement is clear and structured.",
                "suggested_rewrite": ""
            })
            # If the description has been updated to the healed version, mark as compliant
            if mock_eval.get("status") == "Non-Compliant" and desc == mock_eval.get("suggested_rewrite"):
                return {
                    "status": "Compliant",
                    "defect_type": "None",
                    "explanation": "Self-healed requirement is clear, measurable, and testable.",
                    "suggested_rewrite": ""
                }
            return mock_eval
            
        prompt = f"""
        Evaluate the following automotive software requirement (from a Confluence page) for compliance with the ASPICE SWE.1 standard (Requirements Analysis).
        
        ASPICE requirements must be:
        1. Clear and unambiguous (avoid vague terms like 'smoothly', 'fast', 'appropriate', 'efficient').
        2. Testable and measurable (must have quantitative parameters where possible).
        3. Atomic (should define a single functional detail, not cluster multiple operations).
        4. Appropriate (relevant to the scope of the system/software).
        
        Requirement ID: {req_id}
        Title: {title}
        Description: {desc}
        
        Output the result in a clean JSON format matching this schema:
        {{
            "status": "Compliant" or "Non-Compliant",
            "defect_type": "None" or a short string naming the defect (e.g. "Ambiguity", "Untestability", "Out of Scope"),
            "explanation": "A detailed explanation of why it is compliant or non-compliant.",
            "suggested_rewrite": "A rewritten version of the description that is fully compliant with ASPICE (only if Non-Compliant, otherwise leave empty)"
        }}
        """
        
        try:
            response = self.client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.1
                )
            )
            
            # Parse the JSON response
            return json.loads(response.text.strip())
        except APIError as e:
            print(f"Gemini API error: {e}. Falling back to mock data.")
            return MOCK_GEMINI_EVALUATIONS.get(req_id)
        except Exception as e:
            print(f"General error calling Gemini API: {e}. Falling back.")
            return MOCK_GEMINI_EVALUATIONS.get(req_id)

    def generate_traceability_repair(self, orphaned_id, parent_options):
        """Uses Gemini to recommend the best system requirement to link to an orphaned software requirement."""
        if not self.client:
            # Return a default recommendation
            if orphaned_id == "LKA_SWR_005":
                return {"parent_id": "None", "rationale": "This requirement appears to be out of scope for Lane Keep Assist. Recommend moving to a body controller space."}
            return {"parent_id": "SYS_REQ_002", "rationale": "Recommend linking to SYS_REQ_002 based on LKA steering correction context."}

        options_str = "\n".join([f"- {opt['id']}: {opt['text']}" for opt in parent_options])
        prompt = f"""
        We have an orphaned Software Requirement (SWE.1) with no parent System Requirement (SYS.2).
        Orphaned Requirement: {orphaned_id}
        
        Here are the available System Requirements:
        {options_str}
        
        Task:
        1. Identify if any of the available System Requirements should be the parent.
        2. If a match is found, output the ID and a brief rationale.
        3. If it seems out of scope (e.g., HVAC or body controls in an LKA system), state that it should be deleted/moved.
        
        Output the response in JSON:
        {{
            "parent_id": "SYS_REQ_XXX" or "None",
            "rationale": "A brief explanation of the recommendation."
        }}
        """
        try:
            response = self.client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.1
                )
            )
            return json.loads(response.text.strip())
        except Exception:
            if orphaned_id == "LKA_SWR_005":
                return {"parent_id": "None", "rationale": "Out of scope. Refers to HVAC temperature preferences, which does not belong to LKA."}
            return {"parent_id": "SYS_REQ_002", "rationale": "Matches steering torque context."}
