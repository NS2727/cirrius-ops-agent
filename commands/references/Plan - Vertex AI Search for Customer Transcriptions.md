---
type: plan
description: "Setup Vertex AI Search with semantic search over Cirrius Customer Transcriptions Shared Drive, including multi-user ACL support and MCP wrapper"
created: "2026-02-04"
status: backlogged
estimated_effort: "5-8 hours"
context: "[[P - [CIRRIUS_ROLE] - Deploy Cirrius Ops Agent - 12-19-2025]]"
_ai:
  created_by: [agent_name]
---

# Plan: Vertex AI Search for Customer Transcriptions

> **Goal:** Replace custom RAG pipeline with Google-managed semantic search over the existing Cirrius Customer Transcriptions Shared Drive, with multi-user ACL enforcement.
>
> **Estimated effort:** 5-8 hours (spread over 1-2 sessions)
> **Prerequisites:** GCP access, Google Workspace Admin access (for domain-wide delegation)

---

## Architecture Overview

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────────────┐
│  Claude Code    │────▶│  MCP Server      │────▶│  Vertex AI Search       │
│  (User: [USER_NAME])    │     │  (Impersonates   │     │  (Discovery Engine API) │
│                 │     │   requesting     │     │                         │
│                 │     │   user)          │     │  ┌───────────────────┐  │
└─────────────────┘     └──────────────────┘     │  │ Customer          │  │
                                                 │  │ Transcriptions    │  │
                                                 │  │ Shared Drive      │  │
                                                 │  └───────────────────┘  │
                                                 │                         │
                                                 │  ACLs from Drive        │
                                                 │  automatically enforced │
                                                 └─────────────────────────┘
```

**Key Benefits:**
- Google handles chunking, embeddings, and retrieval (no custom pipeline)
- Drive ACLs automatically enforced — users only see what they have access to
- Native Google Drive sync — no manual re-indexing
- ~$2.50/1000 queries after 10K free tier

---

## Phase 1: GCP Project Setup (30 min)

### Step 1.1: Create or Select GCP Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create new project OR use existing Cirrius project
   - Suggested name: `cirrius-vertex-search`
3. Note the **Project ID** for later

### Step 1.2: Enable Required APIs

Enable each API (click links or search in API Library):

| API | Enable Link |
|-----|-------------|
| Discovery Engine API | [Enable](https://console.cloud.google.com/apis/library/discoveryengine.googleapis.com) |
| Cloud Resource Manager API | [Enable](https://console.cloud.google.com/apis/library/cloudresourcemanager.googleapis.com) |
| IAM Service Account Credentials API | [Enable](https://console.cloud.google.com/apis/library/iamcredentials.googleapis.com) |

### Step 1.3: Note Project Details

Record these for later steps:
```
Project ID: ____________________
Project Number: ________________
```

---

## Phase 2: Vertex AI Search Data Store (45 min)

### Step 2.1: Navigate to Vertex AI Search

1. Go to [Vertex AI Search Console](https://console.cloud.google.com/gen-app-builder/engines)
2. If prompted, enable the Agent Builder API

### Step 2.2: Create Data Store from Google Drive

1. Click **Data Stores** in left nav
2. Click **Create Data Store**
3. Select **Google Drive** as source
4. Configuration:
   - **Data store name:** `customer-transcriptions`
   - **Location:** `global` (or `us` if you prefer)
   - **Data type:** Unstructured documents
5. Click **Create**

### Step 2.3: Connect to Customer Transcriptions Shared Drive

1. In the data store settings, click **Data** → **Import**
2. Select **Google Drive** as import source
3. Choose **Shared Drives** → **Customer Transcriptions**
4. Select sync options:
   - ✅ Include all subfolders
   - ✅ Enable periodic sync (recommended: daily)
5. Click **Import**

### Step 2.4: Configure Access Control

1. In data store settings, go to **Access Control**
2. Verify **"This data store contains access control information"** is enabled
3. For Google Drive sources, ACLs are automatically imported — no manual config needed

### Step 2.5: Wait for Initial Indexing

- Small drives (< 1000 docs): ~15-30 minutes
- Monitor progress in **Data** → **Import History**
- Status should show "Completed"

### Step 2.6: Record Data Store Details

```
Data Store ID: ____________________
Data Store Location: ____________________
```

---

## Phase 3: Create Search App (15 min)

### Step 3.1: Create Search App

1. Go to **Apps** in left nav
2. Click **Create App**
3. Select **Search** as app type
4. Configuration:
   - **App name:** `transcription-search`
   - **Company name:** Cirrius Solutions
   - **Location:** Same as data store
5. Click **Create**

### Step 3.2: Connect Data Store

1. In app settings, go to **Data Stores**
2. Click **Add Data Store**
3. Select `customer-transcriptions`
4. Click **Add**

### Step 3.3: Configure Search Settings

1. Go to **Configurations** → **Search**
2. Enable:
   - ✅ Semantic search
   - ✅ Extractive answers (returns relevant snippets)
   - ✅ Summarization (optional — uses Gemini to summarize results)
3. Save changes

### Step 3.4: Configure Identity Provider

1. Go to **Settings** → **Authentication**
2. Click **Add identity provider**
3. Select **Google Identity** (for Google Workspace)
4. Click **Save**

### Step 3.5: Test in Console

1. Go to **Preview** in the app
2. Enter a test query: "pricing discussion"
3. Verify results return from transcriptions you have access to

### Step 3.6: Record App Details

```
Search App ID: ____________________
Search Engine ID: ____________________
```

---

## Phase 4: Service Account + Domain-Wide Delegation (45 min)

This enables the MCP server to impersonate users for ACL-enforced searches.

### Step 4.1: Create Service Account

1. Go to **IAM & Admin** → **Service Accounts**
2. Click **Create Service Account**
3. Configuration:
   - **Name:** `vertex-search-mcp`
   - **ID:** `vertex-search-mcp`
   - **Description:** Service account for Vertex AI Search MCP server
4. Click **Create and Continue**

### Step 4.2: Grant Roles

Add these roles to the service account:
- `Discovery Engine Viewer` (for search queries)
- `Service Account Token Creator` (for impersonation)

Click **Continue** → **Done**

### Step 4.3: Create Service Account Key

1. Click on the newly created service account
2. Go to **Keys** tab
3. Click **Add Key** → **Create new key**
4. Select **JSON**
5. Download and save securely:
   ```
   ~/.config/vertex-search-mcp/service-account.json
   ```

### Step 4.4: Enable Domain-Wide Delegation

1. Still in service account details, click **Show Advanced Settings**
2. Enable **Domain-wide delegation**
3. Note the **Client ID** (numeric):
   ```
   Client ID: ____________________
   ```

### Step 4.5: Configure in Google Workspace Admin

1. Go to [Google Workspace Admin Console](https://admin.google.com/)
2. Navigate to **Security** → **API Controls** → **Domain-wide Delegation**
3. Click **Add new**
4. Enter:
   - **Client ID:** (from Step 4.4)
   - **OAuth Scopes:**
     ```
     https://www.googleapis.com/auth/cloud-platform,
     https://www.googleapis.com/auth/userinfo.email
     ```
5. Click **Authorize**

> ⚠️ **Note:** This grants the service account permission to impersonate any user in your Workspace domain for these specific scopes. This is required for ACL enforcement.

---

## Phase 5: Build MCP Server (2-3 hours)

### Step 5.1: Create Project Directory

```bash
mkdir -p ~/Projects/vertex-search-mcp
cd ~/Projects/vertex-search-mcp
```

### Step 5.2: Initialize Python Project

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install google-cloud-discoveryengine google-auth mcp
```

### Step 5.3: Create MCP Server

Create `server.py`:

```python
#!/usr/bin/env python3
"""
Vertex AI Search MCP Server
Provides semantic search over Customer Transcriptions with ACL enforcement
"""

import os
import json
from typing import Optional
from google.oauth2 import service_account
from google.cloud import discoveryengine_v1 as discoveryengine
from mcp.server import Server
from mcp.types import Tool, TextContent

# Configuration
PROJECT_ID = os.environ.get("VERTEX_PROJECT_ID", "your-project-id")
LOCATION = os.environ.get("VERTEX_LOCATION", "global")
DATA_STORE_ID = os.environ.get("VERTEX_DATA_STORE_ID", "customer-transcriptions")
SEARCH_ENGINE_ID = os.environ.get("VERTEX_SEARCH_ENGINE_ID", "transcription-search")
SERVICE_ACCOUNT_FILE = os.environ.get(
    "GOOGLE_APPLICATION_CREDENTIALS",
    os.path.expanduser("~/.config/vertex-search-mcp/service-account.json")
)

# Initialize MCP server
server = Server("vertex-search")


def get_impersonated_client(user_email: str):
    """Create a Discovery Engine client impersonating the specified user."""

    # Load service account credentials
    credentials = service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE,
        scopes=["https://www.googleapis.com/auth/cloud-platform"]
    )

    # Create delegated credentials for the user
    delegated_credentials = credentials.with_subject(user_email)

    # Create client with delegated credentials
    client = discoveryengine.SearchServiceClient(credentials=delegated_credentials)

    return client


def search_transcriptions(query: str, user_email: str, max_results: int = 10) -> list:
    """
    Search customer transcriptions with ACL enforcement.

    Args:
        query: Natural language search query
        user_email: Email of user making the request (for ACL)
        max_results: Maximum number of results to return

    Returns:
        List of search results with document snippets
    """

    client = get_impersonated_client(user_email)

    # Build the serving config path
    serving_config = (
        f"projects/{PROJECT_ID}/locations/{LOCATION}"
        f"/collections/default_collection/engines/{SEARCH_ENGINE_ID}"
        f"/servingConfigs/default_serving_config"
    )

    # Create search request
    request = discoveryengine.SearchRequest(
        serving_config=serving_config,
        query=query,
        page_size=max_results,
        content_search_spec=discoveryengine.SearchRequest.ContentSearchSpec(
            snippet_spec=discoveryengine.SearchRequest.ContentSearchSpec.SnippetSpec(
                return_snippet=True,
                max_snippet_count=3
            ),
            extractive_content_spec=discoveryengine.SearchRequest.ContentSearchSpec.ExtractiveContentSpec(
                max_extractive_answer_count=3,
                max_extractive_segment_count=5
            )
        ),
        # User info for ACL enforcement
        user_info=discoveryengine.UserInfo(
            user_id=user_email
        )
    )

    # Execute search
    response = client.search(request)

    # Format results
    results = []
    for result in response.results:
        doc = result.document

        # Extract snippets
        snippets = []
        if hasattr(doc, 'derived_struct_data'):
            data = dict(doc.derived_struct_data)
            if 'snippets' in data:
                snippets = [s.get('snippet', '') for s in data['snippets']]
            if 'extractive_answers' in data:
                snippets.extend([a.get('content', '') for a in data['extractive_answers']])

        results.append({
            "document_id": doc.id,
            "title": doc.struct_data.get("title", "Untitled") if doc.struct_data else "Untitled",
            "uri": doc.struct_data.get("uri", "") if doc.struct_data else "",
            "snippets": snippets,
            "relevance_score": result.relevance_score if hasattr(result, 'relevance_score') else None
        })

    return results


@server.tool()
async def semantic_search(
    query: str,
    user_email: str,
    max_results: Optional[int] = 10
) -> list[TextContent]:
    """
    Search customer transcriptions using semantic search.

    Args:
        query: Natural language search query (e.g., "discussions about pricing with Acme Corp")
        user_email: Email of the user making the request (for ACL enforcement)
        max_results: Maximum number of results (default: 10)

    Returns:
        Relevant document snippets with source information
    """

    try:
        results = search_transcriptions(query, user_email, max_results)

        if not results:
            return [TextContent(
                type="text",
                text="No matching transcriptions found for your query."
            )]

        # Format output
        output_lines = [f"Found {len(results)} relevant transcriptions:\n"]

        for i, result in enumerate(results, 1):
            output_lines.append(f"## Result {i}: {result['title']}")
            output_lines.append(f"**Source:** {result['uri']}")
            if result['relevance_score']:
                output_lines.append(f"**Relevance:** {result['relevance_score']:.2f}")
            output_lines.append("\n**Relevant excerpts:**")
            for snippet in result['snippets'][:3]:
                output_lines.append(f"> {snippet}")
            output_lines.append("")

        return [TextContent(
            type="text",
            text="\n".join(output_lines)
        )]

    except Exception as e:
        return [TextContent(
            type="text",
            text=f"Search error: {str(e)}"
        )]


if __name__ == "__main__":
    import asyncio
    from mcp.server.stdio import stdio_server

    async def main():
        async with stdio_server() as (read_stream, write_stream):
            await server.run(read_stream, write_stream)

    asyncio.run(main())
```

### Step 5.4: Create Configuration

Create `config.json`:

```json
{
  "project_id": "YOUR_PROJECT_ID",
  "location": "global",
  "data_store_id": "customer-transcriptions",
  "search_engine_id": "transcription-search",
  "default_user_email": "user@cirriussolutions.com"
}
```

### Step 5.5: Test Locally

```bash
# Set environment variables
export VERTEX_PROJECT_ID="your-project-id"
export VERTEX_DATA_STORE_ID="customer-transcriptions"
export VERTEX_SEARCH_ENGINE_ID="transcription-search"
export GOOGLE_APPLICATION_CREDENTIALS="$HOME/.config/vertex-search-mcp/service-account.json"

# Run server
python server.py
```

---

## Phase 6: Configure Claude Code (30 min)

### Step 6.1: Add MCP Server to Claude Config

Edit `~/.claude.json`:

```json
{
  "mcpServers": {
    "vertex-search": {
      "command": "python",
      "args": ["~/Projects/vertex-search-mcp/server.py"],
      "env": {
        "VERTEX_PROJECT_ID": "your-project-id",
        "VERTEX_LOCATION": "global",
        "VERTEX_DATA_STORE_ID": "customer-transcriptions",
        "VERTEX_SEARCH_ENGINE_ID": "transcription-search",
        "GOOGLE_APPLICATION_CREDENTIALS": "~/.config/vertex-search-mcp/service-account.json"
      }
    }
  }
}
```

### Step 6.2: Restart Claude Code

```bash
exit
claude
```

### Step 6.3: Test Search

Ask [AGENT_NAME]:
> "Search customer transcriptions for discussions about pricing"

Expected: Results from transcriptions you have access to, with relevant snippets.

---

## Phase 7: Create Claude Code Skill (30 min)

### Step 7.1: Create Skill Directory

```bash
mkdir -p ".claude/skills/vertex-transcription-search"
```

### Step 7.2: Create SKILL.md

Create `.claude/skills/vertex-transcription-search/SKILL.md`:

```markdown
# Vertex AI Transcription Search

Search customer transcriptions using semantic search with automatic ACL enforcement.

## Triggers

Use this skill when:
- User asks to "search transcriptions for..."
- User asks "find discussions about..."
- User asks "what did [customer] say about..."
- User needs to find information across customer calls/meetings

## Usage

Call the `semantic_search` MCP tool with:
- `query`: Natural language search query
- `user_email`: user@cirriussolutions.com (default for [USER_NAME])
- `max_results`: Number of results (default: 10)

## Examples

**Find pricing discussions:**
```
semantic_search(
  query="pricing negotiations with enterprise customers",
  user_email="user@cirriussolutions.com"
)
```

**Find customer feedback:**
```
semantic_search(
  query="customer complaints about onboarding process",
  user_email="user@cirriussolutions.com"
)
```

## Output Format

Results include:
- Document title and source link
- Relevance score
- Extracted snippets with matching content

## Notes

- ACLs are automatically enforced — only returns documents the user has access to
- Semantic search understands meaning, not just keywords
- Results are ranked by relevance
```

---

## Phase 8: Verification & Documentation (30 min)

### Step 8.1: Verification Tests

```
✓ "Search transcriptions for pricing discussions"
✓ "Find mentions of [specific customer name]"
✓ "What feedback have customers given about our onboarding?"
✓ Verify results only include documents user has access to
```

### Step 8.2: Create Reference Guide

Create `40_Resources/[AGENT_NAME]_docs/Vertex AI Transcription Search Reference.md`:

```markdown
# Vertex AI Transcription Search Reference

## Overview
Semantic search over Customer Transcriptions Shared Drive with automatic ACL enforcement.

## Quick Usage
"Search transcriptions for [topic]"
"Find customer discussions about [subject]"

## MCP Tool
`semantic_search(query, user_email, max_results)`

## Architecture
- Data Source: Customer Transcriptions Shared Drive
- Search Engine: Vertex AI Search (Discovery Engine)
- ACL: Google Drive permissions automatically enforced

## Troubleshooting
- No results? Check Drive permissions for the target files
- Stale results? Indexing syncs daily; manual re-index available in GCP Console
- Auth errors? Verify service account domain-wide delegation is configured
```

---

## Troubleshooting

### "Permission Denied" on Search

1. Verify service account has `Discovery Engine Viewer` role
2. Verify domain-wide delegation is configured in Google Workspace Admin
3. Verify the OAuth scopes are correct

### No Results Returned

1. Check that indexing completed in GCP Console
2. Verify user has access to files in the Shared Drive
3. Try a broader query to test

### Stale Results (Missing Recent Files)

1. Go to Vertex AI Search Console → Data Store → Import
2. Click **Import** to trigger manual sync
3. Or wait for scheduled daily sync

### MCP Server Won't Start

```bash
# Check Python environment
which python
python --version  # Need 3.10+

# Verify dependencies
pip list | grep -E "google-cloud|mcp"

# Test credentials
python -c "from google.oauth2 import service_account; print('OK')"
```

---

## Rollback Plan

If issues arise:

1. **Remove MCP server from Claude:**
   ```bash
   # Edit ~/.claude.json and remove "vertex-search" entry
   ```

2. **Disable in GCP (optional):**
   - Delete Search App in Vertex AI Search Console
   - Delete Data Store
   - Revoke domain-wide delegation in Google Workspace Admin

3. **Clean up local files:**
   ```bash
   rm -rf ~/Projects/vertex-search-mcp
   rm ~/.config/vertex-search-mcp/service-account.json
   ```

---

## Cost Estimate

| Component | Cost |
|-----------|------|
| Vertex AI Search queries | $2.50/1000 queries (after 10K free/month) |
| Document indexing | ~$0.15/1M tokens indexed |
| Storage | Included |

**For typical usage (< 10K queries/month):** Free tier covers it.

---

## Success Criteria

- [ ] GCP project created with APIs enabled
- [ ] Vertex AI Search data store connected to Customer Transcriptions Drive
- [ ] Service account with domain-wide delegation configured
- [ ] MCP server installed and running
- [ ] Claude Code can search transcriptions
- [ ] ACLs verified (user only sees permitted documents)
- [ ] Skill and reference guide created

---

## Related Resources

- [Vertex AI Search Documentation](https://docs.cloud.google.com/generative-ai-app-builder/docs)
- [Data Source Access Control](https://docs.cloud.google.com/generative-ai-app-builder/docs/data-source-access-control)
- [Discovery Engine API Reference](https://cloud.google.com/python/docs/reference/discoveryengine/latest)
- [[Plan - Google Workspace MCP Setup]] — Prerequisite for basic Drive access
