---
name: lucidchart
description: |
  Create, export, and manage Lucidchart diagrams from discovery notes, transcripts, or natural-language descriptions.
  Use when: (1) [USER_NAME] says "create a Lucidchart", "generate a diagram", "build a diagram in Lucidchart",
  (2) [USER_NAME] wants to visualize a process, system, or relationship from meeting notes or transcripts,
  (3) [USER_NAME] wants to export, share, or edit an existing Lucidchart diagram.
triggers: ["lucidchart", "generate diagram", "visualize this process", "diagram from notes", "lucidchart diagram"]
---

# Lucidchart Skill

Create, export, and manage Lucidchart diagrams via the official Lucid MCP connector.

> **MCP connector:** Lucid Software (official) — `https://mcp.lucid.app/mcp`
> All diagram operations use MCP tools. No API key, no curl, no ZIP packaging required.

## Required MCP Tools

This skill uses the following 13 Lucid MCP tools:

1. `lucid_create_diagram_from_specification` — Create flowcharts, process maps, data flows, swimlanes, BPMN
2. `lucid_create_org_chart` — Create org charts / reporting hierarchies
3. `lucid_create_mind_map` — Create mind maps / topic hierarchies
4. `lucid_create_sequence_diagram` — Create UML sequence / interaction diagrams
5. `lucid_add_block` — Add shapes to an existing document
6. `lucid_add_line` — Add lines/connections to an existing document
7. `lucid_edit_item` — Modify existing shapes or lines (text, color, position, size)
8. `lucid_delete_items` — Remove items from a document
9. `lucid_export_document_as_PNG` — Export a document page as PNG image
10. `lucid_create_document_share_link` — Create shareable links with role-based access
11. `lucid_share_document_with_collaborators` — Share with specific users
12. `lucid_search` — Search for documents by keyword
13. `lucid_fetch` — Retrieve item IDs and details from a document

---

## Tool Selection Guide

Choose the right tool based on diagram type:

| Diagram type | Tool |
|-------------|------|
| Flowchart, process map, data flow, swimlane, BPMN | `lucid_create_diagram_from_specification` |
| Org chart / reporting hierarchy | `lucid_create_org_chart` |
| Mind map / topic hierarchy | `lucid_create_mind_map` |
| UML sequence / interaction diagram | `lucid_create_sequence_diagram` |
| Add shapes to an existing document | `lucid_add_block` + `lucid_add_line` |
| Edit an existing shape or line | `lucid_edit_item` |

---

## Input → Diagram Type

| Source material | Recommended diagram |
|----------------|-------------------|
| Discovery call / sales process | Process flowchart (top-down) |
| System integration / data flow | Data flow diagram (left-right) |
| Decision tree / qualification | Decision flowchart |
| Org structure / team roles | Org chart |
| Timeline / implementation phases | Swimlane / phase diagram |
| Before/after state comparison | Two-column flowchart |
| Brainstorm topics / themes | Mind map |
| System interaction / API calls | Sequence diagram |

---

## Workflow

### 1. Understand the Request

Determine:
- **What to show:** process, hierarchy, data flow, interaction, etc.
- **Source material:** transcript, meeting notes, COP, verbal description
- **Output context:** embedded in HTML pre-read (→ PNG) or standalone deliverable (→ share link)

### 2. Analyze Input and Plan

Read referenced files. Identify nodes, connections, labels, and diagram type. Produce a mental outline before calling any tool.

### 3. Create the Diagram

---

#### 3A. Flowcharts and General Diagrams — `lucid_create_diagram_from_specification`

> **REQUIRED:** Read `lucid://diagram-specification` via `get_mcp_resource` before calling this tool. It contains the authoritative shape types, JSON format, and examples.

Key parameters:
- `title` — descriptive document title
- `standard_import_json` — Standard Import JSON string (see format below)
- `product` — `"lucidchart"` (default for all deliverable diagrams)
- `use_assisted_layout` — **`true`** for flowcharts and process maps where logical flow matters; **`false`** (default) for swimlanes, BPMN pools, containers, geographic layouts, wireframes

**Standard Import JSON format:**

```json
{
  "version": 1,
  "pages": [
    {
      "id": "page-1",
      "title": "Diagram Title",
      "shapes": [
        {
          "id": "s1",
          "type": "terminator",
          "boundingBox": {"x": 130, "y": 50, "w": 140, "h": 60},
          "text": "Start"
        },
        {
          "id": "s2",
          "type": "process",
          "boundingBox": {"x": 120, "y": 150, "w": 160, "h": 70},
          "text": "Step description"
        },
        {
          "id": "s3",
          "type": "decision",
          "boundingBox": {"x": 120, "y": 260, "w": 160, "h": 100},
          "text": "Decision?"
        }
      ],
      "lines": [
        {
          "id": "l1",
          "lineType": "elbow",
          "endpoint1": {"type": "shapeEndpoint", "shapeId": "s1", "style": "none"},
          "endpoint2": {"type": "shapeEndpoint", "shapeId": "s2", "style": "arrow"}
        }
      ]
    }
  ]
}
```

**Shape type reference** — plain strings, no prefix:

| Shape | `type` value | Use for |
|-------|-------------|---------|
| Rectangle | `process` | Step, action, system |
| Diamond | `decision` | Branch, yes/no, condition |
| Oval | `terminator` | Start / End |
| Parallelogram | `data` | Input / Output |
| Document | `document` | Report, output document |
| Database | `database` | Data store, system |
| Predefined process | `predefinedProcess` | Sub-process |

**Layout defaults (top-down flow):**
- Center around x=200 on a 400px-wide canvas
- terminator: 140×60 | process: 160×70 | decision: 160×100
- Vertical gap between shapes: 40px
- y positions: shape_1_y + shape_1_h + 40 = shape_2_y
- Parallel branches: left ≈ x=80, right ≈ x=300; rejoin at center

**Rules:**
- `text` is always a plain string: `"text": "Label"` — never an object
- All shape and line IDs must be unique strings
- Line `shapeId` references must match shape IDs exactly
- `boundingBox` values must be integers

---

#### 3B. Org Charts — `lucid_create_org_chart`

Provide a flat list of nodes with `id`, `name`, `managerId` (null for root), and optional `role` and `imageUrl`.

```python
nodes = [
    {"id": "1", "name": "Team Lead", "managerId": None, "role": "Partner"},
    {"id": "2", "name": "Team Member", "managerId": "1", "role": "Consultant"}
]
```

Exactly one root node (null managerId). Max 1000 nodes.

---

#### 3C. Mind Maps — `lucid_create_mind_map`

Provide a flat list of nodes with `id`, `text`, and `parentId` (null for root).

```python
nodes = [
    {"id": "1", "text": "Central Topic", "parentId": None},
    {"id": "2", "text": "Branch A", "parentId": "1"},
    {"id": "3", "text": "Branch B", "parentId": "1"}
]
```

---

#### 3D. Sequence Diagrams — `lucid_create_sequence_diagram`

> **REQUIRED:** Read `lucid://sequence-diagram-specification` via `get_mcp_resource` before calling this tool.

Provide PlantUML sequence diagram markup. Diagrams are auto-styled with Lucid blue theme — no color directives needed.

```
@startuml
participant "Salesforce" as SF
participant "MuleSoft" as MS
participant "ERP" as ERP

SF -> MS: Send opportunity record
MS -> ERP: Transform and post
ERP --> MS: Confirmation
MS --> SF: Update status
@enduml
```

---

### 4. Export PNG (for HTML deliverables)

Use `lucid_export_document_as_PNG`:
- `document_id` — from the creation response
- `page` — page number (default: 1; use 2, 3 for multi-page documents)

Save the returned image to the output directory:
`{{paths.output_dir}}/{ClientName}-{DiagramType}-{YYYY-MM-DD}.png`

---

### 5. Share the Diagram

| Context | Action |
|---------|--------|
| Embedded in HTML/pre-read | Export PNG (Step 4) |
| Internal Cirrius link (view only) | `lucid_create_document_share_link` with `role: "view"`, `restrict_to_account: true` |
| Internal Cirrius link (editable) | `lucid_create_document_share_link` with `role: "edit"` |
| External client link | `lucid_create_document_share_link` with `role: "view"`, `restrict_to_account: false`, `allow_anonymous: true` |
| Share with specific collaborator | `lucid_share_document_with_collaborators` |

`lucid_create_document_share_link` returns an `acceptUrl` — this is the link to share.

**Roles:** `"view"` | `"comment"` | `"edit"` | `"editandshare"`

---

### 6. Report to User

```
**Lucidchart Diagram Created**

- Title: {title}
- Document ID: {documentId}
- Edit: {editUrl}
- Share link: {acceptUrl} (if generated)
- PNG: {path} (if exported)
```

---

## Editing Existing Diagrams

To add to or modify an existing document:
1. Use `lucid_search` to find the document by keyword
2. Use `lucid_fetch` to retrieve item IDs from the document
3. Use `lucid_add_block` / `lucid_add_line` to add new elements
4. Use `lucid_edit_item` to modify existing shapes or lines (text, color, position, size)
5. Use `lucid_delete_items` to remove items

**`lucid_add_line` endpoint positioning** — avoid center (0.5, 0.5) defaults to prevent lines overlapping text:
- Line arrives from left → `endpoint_position_x=0, endpoint_position_y=0.5`
- Line arrives from right → `endpoint_position_x=1, endpoint_position_y=0.5`
- Line arrives from above → `endpoint_position_x=0.5, endpoint_position_y=0`
- Line arrives from below → `endpoint_position_x=0.5, endpoint_position_y=1`

---

## Multi-Page Documents

For current-state + future-state or other multi-view diagrams, add multiple pages to the Standard Import JSON:

```json
{
  "version": 1,
  "pages": [
    {"id": "page-1", "title": "Current State", "shapes": [...], "lines": [...]},
    {"id": "page-2", "title": "Future State", "shapes": [...], "lines": [...]}
  ]
}
```

Export each page with `lucid_export_document_as_PNG` using `page: 1`, `page: 2`, etc.

---

## Common Diagram Patterns

### Discovery Call → Current State Process Flow
Analyze transcript for current steps → top-down flowchart with decisions at branch points. Label branches (Yes/No, Approve/Reject). Use `use_assisted_layout: true`.

### Integration / Data Flow
Left-to-right layout. Source systems left, destination right, middleware center. Use `data` shapes for data objects, `database` for systems.

### Phase / Timeline Diagram
Swimlane containers, one per phase or team. Steps within lanes are `process` shapes connected horizontally. Use `use_assisted_layout: false` (contains containers).

---

## Gotchas

- **Read the spec resource first** — `lucid_create_diagram_from_specification` and `lucid_create_sequence_diagram` both require reading the corresponding `lucid://` resource before use. The tool descriptions state this explicitly.
- **`text` must be a plain string** — `"text": "Label"` NOT `"text": {"content": "Label"}`. Object format causes `error.expected.jsstring`.
- **Shape types have no prefix** — `"process"`, `"decision"`, `"terminator"` — NOT `"library:flowchart/process"`.
- **`use_assisted_layout`** — set `true` for flowcharts; `false` (default) for swimlanes, BPMN pools, containers, spatial layouts.
- **Integer bounding boxes** — `x`, `y`, `w`, `h` must be integers, not floats.
- **All IDs unique** — shape and line IDs must be unique within the document.
- **Share link role** — default `restrict_to_account: true` limits access to Lucid account members. Set `restrict_to_account: false` + `allow_anonymous: true` for external client links.
