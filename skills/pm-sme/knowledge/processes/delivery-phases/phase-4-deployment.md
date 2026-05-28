# Phase 4: Deployment

**Trigger:** End-to-end testing passed; licensing confirmed; no late invoices.

## Steps

1. Notify client that deployment will be occurring

**For each changeset:**

1. Prepare Gearset changesets using deployment plan
2. Validate changeset prior to deployment
3. **Decision: Did changeset validate?**
   - **Yes:** Deploy changeset to production → Save Gearset deployment document to SF project
   - **No:** Review Gearset failure document → Create work item for owner of failed story's components to review → Owner completes review, makes comments/updates and marks work item as complete → Prepare changeset for validation → Return to step 3

**Changeset loop repeats for each changeset in the deployment plan.**

1. Update client that deployment was completed (post-deploy)
2. Update project status to Post Release in Salesforce
