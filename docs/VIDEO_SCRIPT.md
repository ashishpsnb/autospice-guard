# AutoSPICE-Guard: Demonstration Video Script & Storyboard

This script outlines a 3-4 minute demonstration of the **AutoSPICE-Guard** agent for your YouTube submission.

---

## Storyboard Flow

### Section 1: Intro & Problem Statement (0:00 - 0:45)
- **Visual**: Show yourself on camera, or show a title slide: *AutoSPICE-Guard: Automating ASPICE Compliance for Automotive Systems Engineering.*
- **Audio**:
  > "Hi everyone! Welcome to my demonstration of AutoSPICE-Guard, built for the Kaggle AI Agents Capstone Project. In the automotive industry, Tier-1 suppliers must comply with the ASPICE standard to win contracts from major OEMs. 
  > 
  > But documentation rots. Requirements become stale, traceability links between system specifications, software specs, and test cases break, and requirements are written with ambiguous language. Preparing for an ASPICE audit takes weeks of manual review and cost companies thousands.
  > 
  > Today, I'm going to show you how AutoSPICE-Guard solves this by auditing Confluence workspaces, visualizing traceability graphs, and self-healing non-compliant documentation."

---

### Section 2: Launching the App & Inventory (0:45 - 1:30)
- **Visual**: Screen recording of the Streamlit dashboard prior to running the audit. Point out the dashboard layout and the mock inventory.
- **Audio**:
  > "Here is our dashboard running in Demo Mode, pre-loaded with a mock ADAS Lane Keep Assist workspace. We have 4 system requirements, 5 software requirements, 3 architectural components, and 3 test cases. Let's trigger the ASPICE audit in the sidebar using the Gemini 2.5 Flash agent."

---

### Section 3: The Traceability Graph & Gap Detection (1:30 - 2:30)
- **Visual**: Show the screen after the audit completes. Show the overall compliance score (e.g. 70%), the red nodes on the V-model graph, and expand the warnings.
- **Audio**:
  > "The audit is complete! Our overall compliance score is 72%. 
  > 
  > If we look at our V-Model Traceability Network, AutoSPICE-Guard has mapped the relations. System requirements are in blue, software requirements in teal, architecture in purple, and testing in green.
  > 
  > Notice the nodes highlighted in red. The agent immediately flags that Software Requirement LKA_SWR_005 is orphaned—it doesn't trace to any system requirements. We also have a validation warning: LKA_SWR_004 has no test cases. This violates ASPICE SWE.1 and SWE.6, which would cause an automatic audit failure."

---

### Section 4: AI Quality Evaluation & Self-Healing (2:30 - 3:30)
- **Visual**: Switch to the "SWE.1 Quality Analysis" tab. Expand `LKA_SWR_004` showing the ambiguous description and the AI review. Then go to the "Auto-Healing" tab. Click the "Apply Fix" button, and show the compliance score rise to 100%.
- **Audio**:
  > "Now, let's look at the Quality Analysis tab. Our agent audited the description for LKA_SWR_004, which originally said: 'The LKA steer control algorithm should execute lane keeping very smoothly and fast.' 
  > 
  > The Gemini agent correctly flags this as Non-Compliant due to 'Ambiguity & Untestability', noting that 'smoothly' and 'fast' cannot be measured.
  > 
  > In the Auto-Healing tab, the agent proposes a concrete rewrite: specifying maximum steering torque rates and lane alignment settling times. 
  > 
  > When I click 'Apply Fix', the agent automatically saves this corrected requirement. We can also repair our orphaned requirement link with the AI recommendation. 
  > 
  > Now, our compliance score is updated, and we are ready for a clean audit."

---

### Section 5: Export & Outro (3:30 - 4:00)
- **Visual**: Hover over the sidebar and click "Download PDF Compliance Report". Open the generated PDF briefly to show the professional formatting.
- **Audio**:
  > "Finally, we can download our official PDF Compliance Report with a single click, ready to present to stakeholders and auditors.
  > 
  > AutoSPICE-Guard saves automotive companies weeks of manual compliance review, protecting revenue and ensuring supplier success. Thanks for watching, and check out my Kaggle writeup for more details!"
