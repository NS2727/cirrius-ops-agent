# Phase 2b: POC Design & Signoff

**Trigger:** Discovery complete; business requirements and field/object index documented by Epic.

**Key Change (v2.0):** This phase replaces the traditional user-story-level design review. Interactive POCs are created in Claude at the Epic level and presented to the customer for design signoff. This ensures customers truly understand what they are approving before any configuration begins.

---

## POC Creation

1. For each Epic, the Consultant/Technical Lead uses Claude to create an interactive proof of concept (POC) that demonstrates the proposed Salesforce solution
2. Each POC must visually and functionally represent the end-to-end process for its Epic — including screen layouts, field placements (using the field/object index from Discovery), automation behavior, and user workflows
3. POCs are reviewed internally by the BA and EM for accuracy against discovery findings before client presentation
4. Each POC is tagged to its parent Epic, which traces back to the corresponding SOW estimate line and BVA (if applicable)

## POC Presentation & Signoff

1. EM schedules Epic-level POC review sessions with client stakeholders
2. Consultant presents each POC interactively, walking the client through the proposed solution
3. Client feedback is captured and incorporated into the POC where agreed upon
4. **Client provides formal design signoff on each Epic POC**
5. Signed-off POCs are stored in the project documentation folder as the approved design baseline

> ⚠️ **CHANGE ORDER GATE:** Once a customer has signed off on a POC, any subsequent changes or additions to the approved design constitute grounds for a change order. The EM is responsible for initiating the change order process before any modified work begins.

---

## Planning & Preparation

1. Technical lead prepares project roadmap based on approved POCs
2. Daily standup / weekly sync schedule discussed with client and expectations for cadence set
3. Discuss and confirm training plan with client; create training plan document and get client approval
4. UAT planning document written based on approved POC scope
5. UAT plan reviewed with / approved by appropriate stakeholders
6. **Decision: Existing org?**
   - **Yes:** Change management / deployment plan discussed with client → document created → submitted for client approval
   - **No:** Skip change management planning
7. **Decision: Is custom development scoped?**
   - **Yes:** Put in Team Member Request for developer support → Setup meeting to onboard developer to project
   - **No:** Skip developer onboarding
8. **Decision: Is support needed for specialty skill set outside of team?**
   - **Yes:** Put in Team Member Request(s) for required resource(s) → Setup meeting to onboard resource(s) to project
   - **No:** Skip specialty resource onboarding
9. **Decision: Is data migration scoped?**
   - **Yes:** Create data mapping document for use in migration
   - **No:** Skip data migration prep
10. Review org licensing to ensure proper amount

---

## Automated Task Generation (v2.0)

1. **Each signed-off POC is processed through Claude to generate detailed consultant build tasks with time estimates**
2. Claude generates tasks at a granularity appropriate for consultant execution — configuration steps, automation setup, data model changes, and testing requirements
3. **Tasks are automatically created in the appropriate ClickUp project folder via the ClickUp MCP integration**
4. Each task is linked to its parent Epic, maintaining full traceability: SOW Estimate Line → Epic → POC → Build Task
5. Time estimates are assigned to each task and validated against the SOW budget for the corresponding Epic/estimate line
6. EM reviews generated tasks and estimates for completeness; adjusts as needed
7. Update Burndown Tracker
8. Update capacity tracker
9. Update project status to Development in Salesforce
