# Docs and Chat Reference

Document and chat operations in ClickUp.

## Table of Contents

- [Documents](#documents)
- [Chat](#chat)

## Documents

### Create Document

```
create_document
  space_id: "12345"
  name: "Meeting Notes - Feb 4"
```

Creates doc in specified Space. Can also create in private area.

### List Document Pages

```
list_document_pages
  doc_id: "doc_abc123"
```

Returns document structure/table of contents.

### Get Page Content

```
get_document_pages
  doc_id: "doc_abc123"
  page_id: "page_xyz"
```

Returns page content as markdown.

### Create New Page

```
create_document_page
  doc_id: "doc_abc123"
  name: "Action Items"
  content: "## Next Steps\n\n- [ ] Follow up with client\n- [ ] Send proposal"
```

**Note:** Content supports markdown formatting.

### Create Sub-Page

```
create_document_page
  doc_id: "doc_abc123"
  parent_page_id: "page_xyz"
  name: "Sub-section Details"
  content: "Additional details here..."
```

### Update Page Content

```
update_document_page
  doc_id: "doc_abc123"
  page_id: "page_xyz"
  content: "## Updated Content\n\nNew information added."
```

## Chat

### List Chat Channels

```
get_chat_channels
```

Returns available channels [USER_NAME] can message.

### Send Message

```
send_chat_message
  channel_id: "channel_abc"
  message: "Quick update: deployment completed successfully."
```

**Note:** Supports markdown in messages.

## Common Patterns

### Create Meeting Notes Doc

```
1. create_document(space_id, name="Meeting - [Date] - [Topic]")
2. create_document_page(doc_id, name="Attendees", content="- Person 1\n- Person 2")
3. create_document_page(doc_id, name="Discussion", content="## Topics\n\n")
4. create_document_page(doc_id, name="Action Items", content="- [ ] Item 1")
```

### Post Status Update

```
1. get_chat_channels()  # find appropriate channel
2. send_chat_message(channel_id, "Status: [update text]")
```

### Document Project Decision

```
1. search_workspace(query="[project] doc")
2. get_document_pages(doc_id)  # find decisions page
3. update_document_page(page_id, content="[add decision]")
```
