# AutoSPICE-Guard: Screenshot-Aligned Video Script & Storyboard

This video script is updated to match the **exact layout, scores, metrics, and transitions** shown in your running dashboard screenshots. Follow this script during your 3-4 minute YouTube demonstration.

---

## Storyboard Flow & Narration

### Section 1: Intro & Landing Screen (0:00 - 0:45)
- **Visual**: Show the Streamlit landing page as seen in **Screenshot 1**.
  *   Point out the title **🚗 AutoSPICE-Guard** and subtitle *AI Agent for Automotive SPICE Compliance & Requirement Traceability Auditing*.
  *   Highlight the **Current Workspace Inventory** showing:
      *   `4` System Requirements
      *   `5` Software Requirements
      *   `3` Arch Components
      *   `3` Test Cases
  *   Note the sidebar is in **Mock ADAS Workspace (Demo Mode)** with the green box showing *"Using ADAS Lane Keep Assist (LKA) mock data."*
- **Audio (What to say)**:
  > "Hello everyone! Welcome to this demonstration of AutoSPICE-Guard, built for the Kaggle AI Agents Capstone Project in the Agents for Business track.
  > 
  > In the automotive sector, winning OEM contracts requires strict compliance with Automotive SPICE standards. However, system specifications, architectural components, and test specifications naturally rot and drift over time. Manual audits of these documents take weeks of engineering time.
  > 
  > AutoSPICE-Guard solves this by utilizing AI agents to audit Confluence spaces, detect compliance gaps, and automatically heal them. Here is our dashboard displaying a mock ADAS Lane Keep Assist workspace. Let's start the analysis by clicking **Run ASPICE Audit** in the sidebar."

---

### Section 2: Audit Results & Gaps (0:45 - 1:45)
- **Visual**: Show the screen after the audit runs (**Screenshot 2** and **Screenshot 5**).
  *   Show the green *"Audit complete!"* banner.
  *   Point out the metrics scorecard:
      *   **ASPICE Compliance Score**: `53%`
      *   **Traceability Gaps**: `4`
      *   **Requirements Audited**: `5`
      *   **Quality Defects**: `2`
  *   Scroll down to the **Traceability Graph** tab and the **Detected Link & Structural Gaps** list (**Screenshot 5**):
      *   Highlight the **1 Red Traceability Gap** (orphaned requirement `LKA_SWR_005` that doesn't trace to any System Requirement).
      *   Highlight the **2 Yellow Verification Gaps** (unverified requirements `LKA_SWR_004` and `LKA_SWR_005` missing test cases).
      *   Highlight the **1 Yellow Architectural Traceability Gap** (`LKA_ARCH_003` missing software requirements allocation).
- **Audio (What to say)**:
  > "The audit is complete! Our initial compliance scorecard shows a baseline score of just **53%**.
  > 
  > AutoSPICE-Guard has mapped the relationships in our V-Model Traceability Network. As we scroll down to our Link & Structural Gaps, we see the agent has flagged **4 critical gaps**:
  > 
  > We have an orphaned Software Requirement LKA_SWR_005 which fails to trace back to any parent System Requirement. We also see two verification gaps where requirements have no test cases defined, and an architectural mismatch where our Driver Notification Module is missing software requirement allocations. 
  > 
  > These issues represent standard ASPICE audit failures. Let's see how our AI agent helps us resolve them."

---

### Section 3: AI Quality Auditing & Auto-Healing (1:45 - 3:00)
- **Visual**: Show the transition from **53%** to **61%** (**Screenshot 3**), and then to **69%** (**Screenshot 4**).
  *   Click on the **Auto-Healing & Confluence Sync** tab.
  *   Under the first defect (`LKA_SWR_004`), show the AI evaluation highlighting ambiguity (vague words like "smoothly" and "fast") and the proposed precise rewrite.
  *   Click **`🔧 Apply Fix`** for `LKA_SWR_004`. The page refreshes: show the score rise to **61%** and Quality Defects drop to **1** (**Screenshot 3**).
  *   Next, click **`🔧 Apply Fix`** for the second quality defect (`LKA_SWR_005`). Show the score rise to **69%** and Quality Defects drop to **0**, rendering the green banner: *"No compliance fixes needed! All software requirements are compliant."* (**Screenshot 4**).
- **Audio (What to say)**:
  > "Let's click on the Auto-Healing & Confluence Sync tab. Here, our Gemini 2.5 agent reviews non-compliant requirements. 
  > 
  > For example, LKA_SWR_004 was flagged for ambiguity because it used unmeasurable terms like 'smoothly' and 'fast'. The agent proposes a self-healed version specifying precise torque rates and settling times.
  > 
  > I'll click **Apply Fix** for this requirement. The agent automatically writes this update, and our compliance score immediately rises to **61%**.
  > 
  > Next, let's address our second quality defect LKA_SWR_005. Once I click **Apply Fix** for it as well, our quality defects drop to zero, and our overall compliance score climbs to **69%**."

---

### Section 4: Traceability Repair & PDF Report Export (3:00 - 3:45)
- **Visual**: Under the "Link Repair Suggestions" section:
  *   Show the orphaned requirement `LKA_SWR_005` (the HVAC preference defect).
  *   Click the **`🔗 Link LKA_SWR_005 to SYS_REQ_002`** button (or discuss the recommendation to delete/move it).
  *   Hover over the sidebar and click **`Download PDF Compliance Report`**. Open the generated PDF briefly showing the tabular results, scorecard, and sign-off blocks.
- **Audio (What to say)**:
  > "Beyond quality, we can repair our traceability links. The agent recommends linking our orphaned requirements or moving them out of scope. Clicking our Link Suggestion resolves the structural gap in our V-model graph.
  > 
  > Now that our documentation is in compliance, we can export our official audit report. Clicking **Download PDF Compliance Report** in the sidebar generates a professional PDF scorecard, ready for assessors and engineering managers.
  > 
  > AutoSPICE-Guard eliminates manual pre-audit reviews, saves weeks of engineering hours, and prevents multi-million dollar contract audit failures. Thanks for watching, and check out my Kaggle writeup for the complete design details!"
