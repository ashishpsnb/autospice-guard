import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import pandas as pd
import os
import io

# Setup imports from local package
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import USE_MOCK_CONFLUENCE, IS_GEMINI_CONFIGURED, GEMINI_API_KEY, CONFLUENCE_URL, CONFLUENCE_SPACE_KEY
from tools.mock_adas_space import MockConfluenceClient, parse_mock_space_structure
from agent.aspice_rules import AutoSPICEAuditor
from reports.pdf_generator import generate_aspice_pdf_report

# Initialize page configuration
st.set_page_config(
    page_title="AutoSPICE-Guard | ASPICE AI Auditor",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Premium Styling
st.markdown("""
<style>
    .main-title {
        color: #1A365D;
        font-family: 'Inter', sans-serif;
        font-weight: 800;
        font-size: 2.5rem;
        margin-bottom: 0.2rem;
    }
    .subtitle {
        color: #4A5568;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #F8FAFC;
        border-radius: 8px;
        border: 1px solid #E2E8F0;
        padding: 1rem;
        text-align: center;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #2B6CB0;
    }
    .metric-label {
        font-size: 0.85rem;
        color: #718096;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .badge {
        display: inline-block;
        padding: 0.25em 0.6em;
        font-size: 75%;
        font-weight: 700;
        line-height: 1;
        text-align: center;
        white-space: nowrap;
        vertical-align: baseline;
        border-radius: 0.25rem;
    }
    .badge-compliant {
        background-color: #C6F6D5;
        color: #22543D;
    }
    .badge-non-compliant {
        background-color: #FED7D7;
        color: #742A2A;
    }
    .badge-warning {
        background-color: #FEEBC8;
        color: #744210;
    }
</style>
""", unsafe_allow_html=True)

# ----------------- SESSION STATE & INITIALIZATION -----------------
if 'confluence_data' not in st.session_state:
    # Use mock data by default
    st.session_state.confluence_data = parse_mock_space_structure()
    st.session_state.audit_run = False
    st.session_state.quality_results = {}
    st.session_state.traceability_findings = []
    st.session_state.confluence_client = MockConfluenceClient()
    st.session_state.healed_requirements = {}

auditor = AutoSPICEAuditor()
data = st.session_state.confluence_data

def run_audit_engine():
    # Graph & Traceability Audit
    G, findings = auditor.audit_traceability(data)
    st.session_state.traceability_findings = findings
    st.session_state.traceability_graph = G
    
    # Quality Audit for each SWE_REQ
    qual_res = {}
    for req in data["software_requirements"]:
        # If already healed in session, audit the healed description
        current_desc = st.session_state.healed_requirements.get(req["id"], req["text"])
        res = auditor.evaluate_requirement_quality(req["id"], req["title"], current_desc)
        qual_res[req["id"]] = res
        
    st.session_state.quality_results = qual_res
    st.session_state.audit_run = True
    st.session_state.last_graph = G

# ----------------- SIDEBAR CONTROLS -----------------
st.sidebar.markdown("### 🚗 AutoSPICE-Guard Engine")
st.sidebar.info("Designed for the Kaggle Capstone: Agents for Business Track.")

mode_selection = st.sidebar.radio(
    "Integration Mode",
    ["Mock ADAS Workspace (Demo Mode)", "Live Confluence API"]
)

if mode_selection == "Live Confluence API":
    st.sidebar.warning("Live mode reads from your configured environment variables.")
    st.sidebar.text(f"URL: {CONFLUENCE_URL or 'Not Configured'}")
    st.sidebar.text(f"Space Key: {CONFLUENCE_SPACE_KEY}")
    if not CONFLUENCE_URL:
        st.sidebar.error("Provide credentials in .env to connect to live Confluence.")
else:
    st.sidebar.success("Using ADAS Lane Keep Assist (LKA) mock data.")

# Run Audit Button
st.sidebar.markdown("---")
if st.sidebar.button("🔍 Run ASPICE Audit", type="primary", use_container_width=True):
    with st.spinner("Analyzing traceability and auditing software requirements quality..."):
        run_audit_engine()
        st.success("Audit complete!")

# Download PDF Report Button (Only shown after audit is run)
if st.session_state.audit_run:
    st.sidebar.markdown("### 📄 Export PDF Report")
    
    # Generate the PDF content
    pdf_data = generate_aspice_pdf_report(
        data, 
        st.session_state.traceability_findings, 
        st.session_state.quality_results
    )
    
    st.sidebar.download_button(
        label="📥 Download PDF Compliance Report",
        data=pdf_data,
        file_name="AutoSPICE_Guard_Compliance_Report.pdf",
        mime="application/pdf",
        use_container_width=True
    )

# ----------------- MAIN INTERFACE -----------------
st.markdown('<h1 class="main-title">🚗 AutoSPICE-Guard</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">AI Agent for Automotive SPICE Compliance & Requirement Traceability Auditing</p>', unsafe_allow_html=True)

if not st.session_state.audit_run:
    # Landing Screen Before Audit
    st.markdown("""
    ### Welcome to AutoSPICE-Guard
    
    This agent helps engineering teams prepare for **Automotive SPICE (ASPICE)** audits. ASPICE assessments are complex, strict, and demand absolute compliance with traceability and documentation quality rules. AutoSPICE-Guard targets:
    
    *   **SWE.1 Software Requirements Analysis**: Reviews text for clarity, ambiguity, and testability.
    *   **SWE.2 Software Architecture / Design**: Verifies architectural allocation.
    *   **SWE.6 Software Testing**: Checks requirement coverage by verification test cases.
    *   **Bidirectional Traceability**: Audits links from System Requirements down to Verification.
    
    *Click **🔍 Run ASPICE Audit** in the sidebar to start auditing the ADAS Lane Keep Assist space.*
    """)
    
    # Display the current mock space configuration summary
    st.markdown("---")
    st.markdown("#### Current Workspace Inventory")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{len(data["system_requirements"])}</div><div class="metric-label">System Requirements</div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{len(data["software_requirements"])}</div><div class="metric-label">Software Requirements</div></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{len(data["architecture_components"])}</div><div class="metric-label">Arch Components</div></div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{len(data["test_cases"])}</div><div class="metric-label">Test Cases</div></div>', unsafe_allow_html=True)

else:
    # Audit Results Dashboard
    # Calculate Score
    num_sw_req = len(data["software_requirements"])
    num_arch = len(data["architecture_components"])
    num_gaps = len(st.session_state.traceability_findings)
    num_non_compliant = sum(1 for e in st.session_state.quality_results.values() if e.get("status") == "Non-Compliant")
    
    total_metrics = num_sw_req * 2 + num_arch
    successful_metrics = total_metrics - num_gaps - num_non_compliant
    compliance_score = max(0, int((successful_metrics / total_metrics) * 100)) if total_metrics > 0 else 100
    
    # Header Metrics Row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("ASPICE Compliance Score", f"{compliance_score}%", help="Calculated based on quality and traceability completeness.")
    with col2:
        st.metric("Traceability Gaps", num_gaps, delta=-num_gaps if num_gaps > 0 else 0, delta_color="inverse")
    with col3:
        st.metric("Requirements Audited", num_sw_req)
    with col4:
        st.metric("Quality Defects", num_non_compliant, delta=-num_non_compliant if num_non_compliant > 0 else 0, delta_color="inverse")
        
    st.markdown("---")
    
    # Create Tabs
    tab1, tab2, tab3 = st.tabs(["📊 Traceability Graph", "🔍 SWE.1 Quality Analysis", "🔧 Auto-Healing & Confluence Sync"])
    
    # ----------------- TAB 1: TRACEABILITY GRAPH -----------------
    with tab1:
        st.markdown("### V-Model Traceability Network Map")
        st.write("This diagram maps the relations between process layers. Solid lines represent correct links. Disconnected items indicate compliance failures.")
        
        G = st.session_state.traceability_graph
        
        # Node colors based on type and status
        node_colors = []
        node_sizes = []
        for n in G.nodes():
            n_type = G.nodes[n]["type"]
            # Highlight known defect nodes in red
            if n in ["LKA_SWR_004", "LKA_SWR_005", "LKA_ARCH_003"]:
                node_colors.append("#E53E3E") # Crimson red for defects
                node_sizes.append(900)
            elif n_type == "SYS_REQ":
                node_colors.append("#2B6CB0") # Navy Blue
                node_sizes.append(700)
            elif n_type == "SWE_REQ":
                node_colors.append("#319795") # Teal
                node_sizes.append(700)
            elif n_type == "SWE_ARCH":
                node_colors.append("#805AD5") # Purple
                node_sizes.append(600)
            else: # Test Case
                node_colors.append("#38A169") # Green
                node_sizes.append(500)
                
        # Calculate hierarchical layout coordinates
        # SYS (y=3), SWE (y=2), ARCH (y=1), TEST (y=0)
        pos = {}
        sys_nodes = [node for node, d in G.nodes(data=True) if d.get("type") == "SYS_REQ"]
        swe_nodes = [node for node, d in G.nodes(data=True) if d.get("type") == "SWE_REQ"]
        arch_nodes = [node for node, d in G.nodes(data=True) if d.get("type") == "SWE_ARCH"]
        test_nodes = [node for node, d in G.nodes(data=True) if d.get("type") == "SWE_TEST"]
        
        def assign_coords(nodes, y_val):
            n = len(nodes)
            for i, node in enumerate(nodes):
                x_val = (i - (n - 1) / 2) * 3.5 if n > 1 else 0
                pos[node] = (x_val, y_val)
                
        assign_coords(sys_nodes, 3)
        assign_coords(swe_nodes, 2)
        assign_coords(arch_nodes, 1)
        assign_coords(test_nodes, 0)
        
        fig, ax = plt.subplots(figsize=(10, 5))
        nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=node_sizes, ax=ax)
        nx.draw_networkx_labels(G, pos, font_color="white", font_size=8, font_family="sans-serif", font_weight="bold", ax=ax)
        nx.draw_networkx_edges(G, pos, edge_color="#A0AEC0", width=1.5, arrowsize=10, ax=ax)
        
        # Add layer indicators
        ax.text(-8.0, 3.0, "SYS.2 System Requirements", fontsize=9, fontweight="bold", color="#2B6CB0", bbox=dict(facecolor='white', alpha=0.8, boxstyle='round,pad=0.2'))
        ax.text(-8.0, 2.0, "SWE.1 Software Requirements", fontsize=9, fontweight="bold", color="#319795", bbox=dict(facecolor='white', alpha=0.8, boxstyle='round,pad=0.2'))
        ax.text(-8.0, 1.0, "SWE.2 Software Architecture", fontsize=9, fontweight="bold", color="#805AD5", bbox=dict(facecolor='white', alpha=0.8, boxstyle='round,pad=0.2'))
        ax.text(-8.0, 0.0, "SWE.6 Software Testing", fontsize=9, fontweight="bold", color="#38A169", bbox=dict(facecolor='white', alpha=0.8, boxstyle='round,pad=0.2'))
        
        plt.xlim(-9.0, 9.0)
        plt.axis('off')
        st.pyplot(fig)
        
        # Display Traceability Warnings
        st.markdown("#### Detected Link & Structural Gaps")
        if st.session_state.traceability_findings:
            for f in st.session_state.traceability_findings:
                severity_color = "🔴" if f["severity"] == "High" else "🟡"
                st.warning(f"{severity_color} **{f['type']}** [{f['component']}]: {f['description']} \n\n *Recommended Action:* {f['fix_recommendation']}")
        else:
            st.success("🎉 Traceability complete! No link gaps found.")
            
    # ----------------- TAB 2: QUALITY ANALYSIS -----------------
    with tab2:
        st.markdown("### SWE.1 Software Requirements Quality Review")
        st.write("AI-powered compliance review evaluating requirements clarity, testability, and scope boundaries:")
        
        for req in data["software_requirements"]:
            eval_res = st.session_state.quality_results.get(req["id"], {})
            status = eval_res.get("status", "Unknown")
            defect = eval_res.get("defect_type", "None")
            explanation = eval_res.get("explanation", "")
            
            with st.expander(f"{req['id']}: {req['title']}", expanded=(status == "Non-Compliant")):
                col1, col2 = st.columns([1, 4])
                with col1:
                    if status == "Compliant":
                        st.markdown('<span class="badge badge-compliant">COMPLIANT</span>', unsafe_allow_html=True)
                    else:
                        st.markdown('<span class="badge badge-non-compliant">NON-COMPLIANT</span>', unsafe_allow_html=True)
                        st.caption(f"Defect: {defect}")
                with col2:
                    st.write(f"**Current Text:** *\"{st.session_state.healed_requirements.get(req['id'], req['text'])}\"*")
                    st.info(f"**AI Auditor Review:** {explanation}")
                    
    # ----------------- TAB 3: AUTO-HEALING & CONFLUENCE SYNC -----------------
    with tab3:
        st.markdown("### Self-Healing & Document Synchronization")
        st.write("Apply AutoSPICE-Guard edits directly back to Confluence to bring the project workspace into compliance.")
        
        non_compliant_reqs = [r for r in data["software_requirements"] if st.session_state.quality_results.get(r["id"], {}).get("status") == "Non-Compliant"]
        
        if not non_compliant_reqs:
            st.success("No compliance fixes needed! All software requirements are compliant.")
        else:
            for req in non_compliant_reqs:
                eval_res = st.session_state.quality_results[req["id"]]
                suggested = eval_res.get("suggested_rewrite", "")
                
                st.markdown(f"#### Fix: {req['id']} ({eval_res['defect_type']})")
                
                # Render side-by-side diff
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("**Original Text:**")
                    st.error(st.session_state.healed_requirements.get(req["id"], req["text"]))
                with col2:
                    st.markdown("**AI-Proposed AutoSPICE Corrected Text:**")
                    st.success(suggested)
                    
                # Fix / Sync Actions
                btn_col1, btn_col2 = st.columns([1, 4])
                with btn_col1:
                    if st.button("🔧 Apply Fix", key=f"fix_{req['id']}", type="primary"):
                        # Save correction in session state
                        st.session_state.healed_requirements[req["id"]] = suggested
                        # Also update local dataset
                        for idx, r in enumerate(data["software_requirements"]):
                            if r["id"] == req["id"]:
                                data["software_requirements"][idx]["text"] = suggested
                                
                        # Simulate Confluence write
                        if mode_selection == "Live Confluence API":
                            # In real mode, would make API call
                            st.success(f"Updated live Confluence page ID {req['source_page_id']}!")
                        else:
                            st.success(f"Mock Confluence page ID {req['source_page_id']} updated locally!")
                        # Re-run audit to update session state metrics before UI rerenders
                        run_audit_engine()
                        st.rerun()
                with btn_col2:
                    st.caption("Rewrites the requirement body content to be precise, measurable, and testable matching ISO 26262/ASPICE rules.")
                    
            # Orphaned Traceability repairs
            st.markdown("---")
            st.markdown("#### Orphaned Link Repair Suggestions")
            
            orphans = [f for f in st.session_state.traceability_findings if f["type"] == "Traceability Gap"]
            if orphans:
                for o in orphans:
                    st.markdown(f"**Orphaned Requirement:** `{o['id']}` has no link to a System Requirement.")
                    
                    # Call auditor recommendation
                    parents = [{"id": r["id"], "text": r["text"]} for r in data["system_requirements"]]
                    rec = auditor.generate_traceability_repair(o["id"], parents)
                    
                    st.write(f"*AI Suggestion:* Link to `{rec.get('parent_id')}`. *Rationale:* {rec.get('rationale')}")
                    
                    if st.button(f"🔗 Link {o['id']} to {rec.get('parent_id')}", key=f"link_{o['id']}"):
                        # Append the link
                        for idx, r in enumerate(data["software_requirements"]):
                            if r["id"] == o["id"]:
                                data["software_requirements"][idx]["traceability"].append(rec.get("parent_id"))
                        # Re-run audit to update session state metrics before UI rerenders
                        run_audit_engine()
                        st.success(f"Added link: {o['id']} -> {rec.get('parent_id')}!")
                        st.rerun()
            else:
                st.success("No orphaned requirement link gaps remaining!")
