# API Patterns — Google Slides via MCP

Reference for all Google Slides API operations used by the gslides-generator skill.
Read this during Phase 3 (BUILD) for request syntax and batching strategy.

**MCP Tools Used:**
- `copy_drive_file` — Duplicate template to new presentation
- `get_presentation` — Read presentation metadata + slide IDs
- `get_page` — Read individual slide element IDs and properties
- `get_page_thumbnail` — Generate slide preview image URL
- `batch_update_presentation` — All mutations (duplicate, text, delete, reorder)

---

## Constants

```
TEMPLATE_ID   = "1UkZcMdaxI3RqHyLqT4U3KqFAahl8mMY83IWZ82phKzY"
USER_EMAIL    = "[USER_EMAIL]"
PAGE_WIDTH    = 9144000   # EMU (10 inches)
PAGE_HEIGHT   = 5143500   # EMU (5.625 inches)
```

### EMU Conversion

| Unit | EMU Value |
|------|-----------|
| 1 inch | 914,400 |
| 1 cm | 360,000 |
| 1 pt | 12,700 |
| 1 px (96 dpi) | 9,525 |

---

## Phase 2: SCAFFOLD

### Step 1 — Copy Template

```python
copy_drive_file(
    user_google_email = "[USER_EMAIL]",
    file_id           = "1UkZcMdaxI3RqHyLqT4U3KqFAahl8mMY83IWZ82phKzY",
    new_name          = "Cirrius - {Presentation Title}",
    parent_folder_id  = "{output_folder_id}"   # optional
)
# Returns: { id: "NEW_PRESENTATION_ID", ... }
```

### Step 2 — Read Structure

```python
get_presentation(
    user_google_email = "[USER_EMAIL]",
    presentation_id   = "NEW_PRESENTATION_ID"
)
# Returns: slides[], layouts[], masters[] with all objectIds
```

Use the returned slide list to confirm all template slides are present
with expected IDs. If any ID doesn't match layout-cookbook.md, STOP and
alert [USER_NAME].

---

## Phase 3: BUILD — Four Sequential Batches

All mutations go through `batch_update_presentation`. Requests within a
single batch execute atomically in order. Use exactly four batches:

```
Batch 1: DUPLICATE   — DuplicateObjectRequest for each slide in the plan
Batch 2: POPULATE    — DeleteText + InsertText for each duplicated element
Batch 3: DELETE      — DeleteObjectRequest to remove original template slides
Batch 4: REORDER     — UpdateSlidesPositionRequest to set final order
```

**Why four batches?** Each batch depends on results from the previous one.
Duplicate returns new IDs needed for populate. All populates must finish
before deleting originals (some originals are duplicated multiple times).
Reorder requires only the final set of slides.

---

### Batch 1: DUPLICATE

**Request type:** `duplicateObject`

Duplicates a slide and all its page elements. Use `objectIds` to
assign predictable IDs to the duplicated elements — this is critical for
targeting them in Batch 2.

#### ID Naming Convention

For each slide in the plan, generate deterministic clone IDs:

```
Slide objectId:    "slide_{n}"           (n = 1-based position in plan)
Element objectId:  "slide_{n}_el_{m}"    (m = 0-based element index)
```

#### Single Slide Example

Duplicating Body Slide (slide 5 in template) as slide 3 in the plan:

```json
{
  "duplicateObject": {
    "objectId": "g3c241362fc1_0_52",
    "objectIds": {
      "g3c241362fc1_0_52": "slide_3",
      "g3c241362fc1_0_53": "slide_3_el_0",
      "g3c241362fc1_0_56": "slide_3_el_1"
    }
  }
}
```

After this request executes:
- New slide `slide_3` exists with layout matching original
- Element `slide_3_el_0` = Title text box (copy of `g3c241362fc1_0_53`)
- Element `slide_3_el_1` = Body text box (copy of `g3c241362fc1_0_56`)

#### Full Batch 1 Example (8-slide deck)

```json
[
  {
    "duplicateObject": {
      "objectId": "p",
      "objectIds": {
        "p": "slide_1",
        "i0": "slide_1_el_0",
        "i1": "slide_1_el_1"
      }
    }
  },
  {
    "duplicateObject": {
      "objectId": "g3bcdccd6440_0_27",
      "objectIds": {
        "g3bcdccd6440_0_27": "slide_2",
        "g3bcdccd6440_0_28": "slide_2_el_0",
        "g3bcdccd6440_0_31": "slide_2_el_1"
      }
    }
  },
  {
    "duplicateObject": {
      "objectId": "g3c241362fc1_0_52",
      "objectIds": {
        "g3c241362fc1_0_52": "slide_3",
        "g3c241362fc1_0_53": "slide_3_el_0",
        "g3c241362fc1_0_56": "slide_3_el_1"
      }
    }
  }
]
```

#### Element ID Mapping per Layout

Use this table to build `objectIds` for each layout type:

| Layout | Source Slide ID | Elements to Clone |
|--------|----------------|-------------------|
| Title Slide | `p` | `i0`, `i1` |
| Section (Orange) | `g3c241362fc1_0_43` | `g3c241362fc1_0_44` |
| Agenda | `g3bcdccd6440_0_27` | `g3bcdccd6440_0_28`, `g3bcdccd6440_0_31` |
| Section (Dark) | `g3c241362fc1_0_48` | `g3c241362fc1_0_49` |
| Body Slide | `g3c241362fc1_0_52` | `g3c241362fc1_0_53`, `g3c241362fc1_0_56` |
| Full-Bleed Image | `g3bc611e631f_0_13` | `g3bc611e631f_0_14`, `g3bc611e631f_0_15` |
| Split Content | `g3c241362fc1_0_57` | `g3c241362fc1_0_58`, `g3c241362fc1_0_59`, `g3c241362fc1_0_82` |
| Alternate Section | `g3c241362fc1_0_62` | `g3c241362fc1_0_63` |
| Impact Statistic | `g3c241362fc1_0_67` | `g3c241362fc1_0_68`, `g3c241362fc1_0_69` |
| Text + Image | `g3c241362fc1_0_72` | `g3c241362fc1_0_73`, `g3c241362fc1_0_74` |
| Closing / Contact | `g3c241362fc1_0_77` | `g3c241362fc1_0_85` |
| Quote Slide | `quote_slide_template` | `quote_slide_template_el_0`, `quote_slide_template_el_1` |
| Multi-Card | `multi_card_template` | `multi_card_template_el_0`, `multi_card_template_el_1`, `multi_card_template_el_2`, `multi_card_template_el_3`, `multi_card_template_el_4`, `multi_card_template_el_5`, `multi_card_template_el_6` |
| Code Slide | `code_slide_template` | `code_slide_template_el_0`, `code_slide_template_el_1`, `code_slide_template_el_2`, `code_slide_template_el_3` |

**Important:** Template slides may contain additional background elements
(shapes, images, decorations) that are NOT in this table. Those get
auto-cloned with new random IDs — they don't need to be in
`objectIds` because we never target them for text operations.
Only text elements we need to populate require predictable IDs.

---

### Batch 2: POPULATE

**Request types:** `deleteText` + `insertText`

For each duplicated element, first delete all existing text (template
placeholder text), then insert the planned content.

#### Single Element Population

```json
[
  {
    "deleteText": {
      "objectId": "slide_3_el_0",
      "textRange": {
        "type": "ALL"
      }
    }
  },
  {
    "insertText": {
      "objectId": "slide_3_el_0",
      "insertionIndex": 0,
      "text": "Our implementation approach"
    }
  }
]
```

#### Multi-line Content (Bullets / Agenda)

Use `\n` for line breaks. The template's existing text style (font, size,
color, bullet formatting) is preserved from the original slide.

```json
[
  {
    "deleteText": {
      "objectId": "slide_2_el_1",
      "textRange": { "type": "ALL" }
    }
  },
  {
    "insertText": {
      "objectId": "slide_2_el_1",
      "insertionIndex": 0,
      "text": "Current challenges\nProposed solution\nImplementation timeline\nExpected outcomes\nNext steps"
    }
  }
]
```

#### Full Batch 2 Pattern

Build one `deleteText` + `insertText` pair per element. Order within the
batch doesn't matter as long as each delete precedes its corresponding
insert for the same element.

```json
[
  {"deleteText": {"objectId": "slide_1_el_0", "textRange": {"type": "ALL"}}},
  {"insertText": {"objectId": "slide_1_el_0", "insertionIndex": 0, "text": "AI Agent Lab"}},
  {"deleteText": {"objectId": "slide_1_el_1", "textRange": {"type": "ALL"}}},
  {"insertText": {"objectId": "slide_1_el_1", "insertionIndex": 0, "text": "Accelerating enterprise AI adoption\nFebruary 2026"}},
  {"deleteText": {"objectId": "slide_2_el_0", "textRange": {"type": "ALL"}}},
  {"insertText": {"objectId": "slide_2_el_0", "insertionIndex": 0, "text": "Agenda"}},
  {"deleteText": {"objectId": "slide_2_el_1", "textRange": {"type": "ALL"}}},
  {"insertText": {"objectId": "slide_2_el_1", "insertionIndex": 0, "text": "The opportunity\nOur approach\nDelivery model\nExpected outcomes"}}
]
```

#### Handling Empty Elements

**Critical:** `deleteText` with `type: "ALL"` FAILS on empty text boxes
(error: "startIndex 0 must be less than endIndex 0"). Some template
elements are intentionally empty (e.g., Impact Statistic's number field,
Full-Bleed Image captions).

**Rule:** For elements that are empty in the template, skip `deleteText`
and use `insertText` directly:

```json
[
  {"insertText": {"objectId": "slide_5_el_0", "insertionIndex": 0, "text": "73%"}}
]
```

**Known empty elements in the template:**
- Impact Statistic: `g3c241362fc1_0_68` (stat number) — empty by design
- Full-Bleed Image: `g3bc611e631f_0_14`, `g3bc611e631f_0_15` — both empty

For elements with placeholder text, always `deleteText` first, then `insertText`.

#### Handling Optional Elements

If the slide plan shows no content for an element that has template
placeholder text, delete the placeholder but do NOT insert anything:

```json
[
  {"deleteText": {"objectId": "slide_6_el_0", "textRange": {"type": "ALL"}}}
]
```

For elements that are already empty and have no planned content, do nothing
(skip both delete and insert).

---

### Batch 3: DELETE ORIGINALS

**Request type:** `deleteObject`

Remove all original template slides. Only the duplicated slides remain.

```json
[
  {"deleteObject": {"objectId": "p"}},
  {"deleteObject": {"objectId": "g3c241362fc1_0_43"}},
  {"deleteObject": {"objectId": "g3bcdccd6440_0_27"}},
  {"deleteObject": {"objectId": "g3c241362fc1_0_48"}},
  {"deleteObject": {"objectId": "g3c241362fc1_0_52"}},
  {"deleteObject": {"objectId": "g3bc611e631f_0_13"}},
  {"deleteObject": {"objectId": "g3c241362fc1_0_57"}},
  {"deleteObject": {"objectId": "g3c241362fc1_0_62"}},
  {"deleteObject": {"objectId": "g3c241362fc1_0_67"}},
  {"deleteObject": {"objectId": "g3c241362fc1_0_72"}},
  {"deleteObject": {"objectId": "g3c241362fc1_0_77"}},
  {"deleteObject": {"objectId": "quote_slide_template"}},
  {"deleteObject": {"objectId": "multi_card_template"}},
  {"deleteObject": {"objectId": "code_slide_template"}}
]
```

**Critical:** All template slides MUST be deleted. If any remain, the
presentation will have unused template slides mixed with content.

---

### Batch 4: REORDER

**Request type:** `updateSlidesPosition`

**Important constraint:** `updateSlidesPosition` requires `slideObjectIds`
to be listed in their CURRENT presentation order. You cannot list them in
the desired order — the API validates against the actual slide positions.

After Batch 3 (delete originals), duplicated slides remain but may be in
wrong order. `duplicateObject` inserts each clone immediately after its
source slide, so the final order depends on which template slides were
duplicated and their original positions.

#### Strategy: Read → Compare → Fix

1. After Batch 3, call `get_presentation` to see current slide order
2. Compare current order to desired order from the slide plan
3. Build targeted `updateSlidesPosition` requests to move out-of-place slides

#### Moving a Single Slide

To move `slide_5` from its current position to position 4 (0-indexed):

```json
{"updateSlidesPosition": {"slideObjectIds": ["slide_5"], "insertionIndex": 4}}
```

#### Multiple Moves in One Batch

Process moves sequentially (each move shifts indices). Example fixing
two out-of-order slides:

```json
[
  {"updateSlidesPosition": {"slideObjectIds": ["slide_2"], "insertionIndex": 1}},
  {"updateSlidesPosition": {"slideObjectIds": ["slide_5"], "insertionIndex": 4}}
]
```

**Note:** After each move, indices shift. Plan moves from the beginning
of the deck toward the end to minimize cascading index changes.

#### When Slides Are Already in Order

If `get_presentation` shows slides already in the correct order after
Batch 3, skip Batch 4 entirely — no reorder needed.

---

## Additional Request Types

### Image Insertion

Insert an image from Google Drive onto a slide. Use for Full-Bleed Image
and Text + Image layouts when a visual is available.

```json
{
  "createImage": {
    "url": "https://drive.google.com/uc?id={DRIVE_FILE_ID}",
    "elementProperties": {
      "pageObjectId": "slide_6",
      "size": {
        "width":  {"magnitude": 9144000, "unit": "EMU"},
        "height": {"magnitude": 5143500, "unit": "EMU"}
      },
      "transform": {
        "scaleX": 1,
        "scaleY": 1,
        "translateX": 0,
        "translateY": 0,
        "unit": "EMU"
      }
    }
  }
}
```

**Full-bleed positioning:** Width = PAGE_WIDTH, Height = PAGE_HEIGHT,
translate = (0, 0) for edge-to-edge coverage.

**Right-half positioning** (for Text + Image layout):

```json
"elementProperties": {
  "pageObjectId": "slide_10",
  "size": {
    "width":  {"magnitude": 4572000, "unit": "EMU"},
    "height": {"magnitude": 5143500, "unit": "EMU"}
  },
  "transform": {
    "scaleX": 1,
    "scaleY": 1,
    "translateX": 4572000,
    "translateY": 0,
    "unit": "EMU"
  }
}
```

**Image URL format for Drive files:**
```
https://drive.google.com/uc?id={FILE_ID}
```

**Note:** The image URL must be publicly accessible or accessible to
the presentation owner. For Drive files, the file must be shared or
the service account must have access.

### Image Positioning Reference

Use this decision tree to select the right positioning pattern:

| Scenario | Pattern | Width (EMU) | Height (EMU) | TranslateX | TranslateY |
|----------|---------|-------------|--------------|------------|------------|
| Full slide background | Full-Bleed | 9,144,000 | 5,143,500 | 0 | 0 |
| Right side (Text + Image) | Right-Half | 4,572,000 | 5,143,500 | 4,572,000 | 0 |
| Left side (Image + Text) | Left-Half | 4,572,000 | 5,143,500 | 0 | 0 |
| Centered with margins | Centered | 8,229,600 | 4,229,100 | 457,200 | 457,200 |
| Top half (text below) | Top-Half | 9,144,000 | 2,571,750 | 0 | 0 |
| Bottom half (text above) | Bottom-Half | 9,144,000 | 2,571,750 | 0 | 2,571,750 |
| Small logo / icon | Logo | 1,371,600 | 457,200 | 7,543,800 | 4,572,000 |

#### Left-Half Positioning

Mirror of right-half — image on the left, text area on the right:

```json
{
  "createImage": {
    "url": "https://drive.google.com/uc?id={DRIVE_FILE_ID}",
    "elementProperties": {
      "pageObjectId": "slide_4",
      "size": {
        "width":  {"magnitude": 4572000, "unit": "EMU"},
        "height": {"magnitude": 5143500, "unit": "EMU"}
      },
      "transform": {
        "scaleX": 1,
        "scaleY": 1,
        "translateX": 0,
        "translateY": 0,
        "unit": "EMU"
      }
    }
  }
}
```

#### Centered with Padding

Image centered with 0.5" margins on all sides (9" x 4.625"):

```json
{
  "createImage": {
    "url": "https://drive.google.com/uc?id={DRIVE_FILE_ID}",
    "elementProperties": {
      "pageObjectId": "slide_4",
      "size": {
        "width":  {"magnitude": 8229600, "unit": "EMU"},
        "height": {"magnitude": 4229100, "unit": "EMU"}
      },
      "transform": {
        "scaleX": 1,
        "scaleY": 1,
        "translateX": 457200,
        "translateY": 457200,
        "unit": "EMU"
      }
    }
  }
}
```

#### Top-Half Positioning

Image covers top half of slide — good for image above text content:

```json
{
  "createImage": {
    "url": "https://drive.google.com/uc?id={DRIVE_FILE_ID}",
    "elementProperties": {
      "pageObjectId": "slide_4",
      "size": {
        "width":  {"magnitude": 9144000, "unit": "EMU"},
        "height": {"magnitude": 2571750, "unit": "EMU"}
      },
      "transform": {
        "scaleX": 1,
        "scaleY": 1,
        "translateX": 0,
        "translateY": 0,
        "unit": "EMU"
      }
    }
  }
}
```

#### Bottom-Half Positioning

Image covers bottom half — good for text above image:

```json
{
  "createImage": {
    "url": "https://drive.google.com/uc?id={DRIVE_FILE_ID}",
    "elementProperties": {
      "pageObjectId": "slide_4",
      "size": {
        "width":  {"magnitude": 9144000, "unit": "EMU"},
        "height": {"magnitude": 2571750, "unit": "EMU"}
      },
      "transform": {
        "scaleX": 1,
        "scaleY": 1,
        "translateX": 0,
        "translateY": 2571750,
        "unit": "EMU"
      }
    }
  }
}
```

### Z-Ordering (Send Image to Back)

After inserting an image, send it behind text elements so overlaid text
remains readable. Use `updatePageElementTransform` is not needed — instead,
insert the image BEFORE text operations in Batch 2, or use the page element
ordering approach:

The Google Slides API does not have a direct "send to back" request. Instead,
control z-order by **insertion order within the batch**: elements created
earlier appear behind elements created later. To place an image behind text:

1. Insert the image in Batch 2 BEFORE any text operations on that slide
2. Text elements from the template duplicate are already on the slide and
   will render above the image

If you need to reorder existing elements, delete and re-create them in the
desired order.

### Replace Existing Image

To replace an image on a slide (e.g., updating a screenshot):

```json
[
  {"deleteObject": {"objectId": "existing_image_id"}},
  {
    "createImage": {
      "url": "https://drive.google.com/uc?id={NEW_DRIVE_FILE_ID}",
      "elementProperties": {
        "pageObjectId": "slide_4",
        "size": {
          "width":  {"magnitude": 4572000, "unit": "EMU"},
          "height": {"magnitude": 5143500, "unit": "EMU"}
        },
        "transform": {
          "scaleX": 1,
          "scaleY": 1,
          "translateX": 4572000,
          "translateY": 0,
          "unit": "EMU"
        }
      }
    }
  }
]
```

**Finding the image element ID:** Use `get_page` to inspect the slide's
elements. Image elements have `type: "IMAGE"` in the response.

### Image Crop

Crop an image to show only a portion (e.g., crop a wide screenshot to
focus on a specific area):

```json
{
  "updateImageProperties": {
    "objectId": "slide_4_img",
    "imageProperties": {
      "cropProperties": {
        "leftOffset": 0.1,
        "rightOffset": 0.1,
        "topOffset": 0.0,
        "bottomOffset": 0.2
      }
    },
    "fields": "cropProperties"
  }
}
```

**Offset values** are 0.0-1.0 ratios of the original image dimension:
- `leftOffset: 0.1` = crop 10% from the left edge
- `rightOffset: 0.1` = crop 10% from the right edge
- `topOffset: 0.0` = no crop from top
- `bottomOffset: 0.2` = crop 20% from the bottom

### Aspect Ratio Guidance

When inserting images, match positioning to the image's aspect ratio to
avoid distortion:

| Image Aspect | Best Pattern | Notes |
|-------------|-------------|-------|
| 16:9 (wide) | Full-Bleed | Perfect match for slide dimensions |
| 4:3 (standard) | Centered | Slight letterboxing, centered looks clean |
| 1:1 (square) | Right-Half or Left-Half | Fits well in half-slide layouts |
| 9:16 (portrait) | Right-Half or Left-Half | Tall images work best as half-page |
| 2:1+ (ultrawide) | Top-Half or Bottom-Half | Strip layout with text on other half |
| Custom/unknown | Centered | Safe default — padding prevents edge clipping |

**Preventing distortion:** The `createImage` API stretches images to fill
the specified `size`. To preserve aspect ratio, calculate the correct
width/height based on the source image dimensions. When in doubt, use
Centered positioning with padding — it's the most forgiving.

### Logo Insertion

Insert Cirrius logo on any slide. Use the appropriate variant from
brand-config.md based on background color.

```json
{
  "createImage": {
    "url": "https://drive.google.com/uc?id=1rolNvFp72q14do1Uq2MzAa6GSQhcEqmG",
    "elementProperties": {
      "pageObjectId": "slide_3",
      "size": {
        "width":  {"magnitude": 1371600, "unit": "EMU"},
        "height": {"magnitude": 457200, "unit": "EMU"}
      },
      "transform": {
        "scaleX": 1,
        "scaleY": 1,
        "translateX": 7543800,
        "translateY": 4572000,
        "unit": "EMU"
      }
    }
  }
}
```

This places a 1.5" x 0.5" logo in the bottom-right corner. Adjust
position based on layout and background.

### Text Styling Override

When template defaults need adjustment (rare — prefer template styles):

```json
{
  "updateTextStyle": {
    "objectId": "slide_3_el_0",
    "style": {
      "fontFamily": "Montserrat",
      "fontSize": {"magnitude": 28, "unit": "PT"},
      "bold": true,
      "foregroundColor": {
        "opaqueColor": {
          "rgbColor": {"red": 0.294, "green": 0.286, "blue": 0.290}
        }
      }
    },
    "textRange": {"type": "ALL"},
    "fields": "fontFamily,fontSize,bold,foregroundColor"
  }
}
```

**Color values:** Use 0.0-1.0 float RGB. Convert from hex:
- Dark Grey (#4b494a): `{"red": 0.294, "green": 0.286, "blue": 0.290}`
- Orange (#f68c1f): `{"red": 0.965, "green": 0.549, "blue": 0.122}`
- White (#FFFFFF): `{"red": 1.0, "green": 1.0, "blue": 1.0}`

**The `fields` parameter** is a field mask — only listed properties are
updated. Always include it to avoid clearing unlisted styles.

### Shape Creation (Future Use)

For programmatic elements not in the template:

```json
{
  "createShape": {
    "objectId": "custom_shape_1",
    "shapeType": "ROUND_RECTANGLE",
    "elementProperties": {
      "pageObjectId": "slide_5",
      "size": {
        "width":  {"magnitude": 3657600, "unit": "EMU"},
        "height": {"magnitude": 1828800, "unit": "EMU"}
      },
      "transform": {
        "scaleX": 1,
        "scaleY": 1,
        "translateX": 457200,
        "translateY": 1600200,
        "unit": "EMU"
      }
    }
  }
}
```

Common shape types: `RECTANGLE`, `ROUND_RECTANGLE`, `ELLIPSE`,
`TEXT_BOX`, `CLOUD`, `ARROW_EAST`.

**Note:** Shapes created via API cannot have gradients. Use solid fills
only. For gradient backgrounds, rely on template slides.

---

## Shape / Element Background Fill

```json
{
  "updateShapeProperties": {
    "objectId": "custom_shape_1",
    "shapeProperties": {
      "shapeBackgroundFill": {
        "solidFill": {
          "color": {
            "rgbColor": {"red": 0.965, "green": 0.549, "blue": 0.122}
          },
          "alpha": 1.0
        }
      }
    },
    "fields": "shapeBackgroundFill.solidFill.color,shapeBackgroundFill.solidFill.alpha"
  }
}
```

---

## MCP Tool Call Syntax

### batch_update_presentation

```python
batch_update_presentation(
    user_google_email = "[USER_EMAIL]",
    presentation_id   = "PRESENTATION_ID",
    requests          = [
        # Array of request objects — see patterns above
    ]
)
```

**Max requests per batch:** No hard API limit, but keep under 500 for
reliability. A typical 12-slide deck uses ~50 requests across all batches.

### get_presentation

```python
get_presentation(
    user_google_email = "[USER_EMAIL]",
    presentation_id   = "PRESENTATION_ID"
)
```

Returns full presentation metadata including all slide IDs.

### get_page

```python
get_page(
    user_google_email = "[USER_EMAIL]",
    presentation_id   = "PRESENTATION_ID",
    page_object_id    = "slide_1"
)
```

Returns detailed element info for one slide — useful for debugging.

### get_page_thumbnail

```python
get_page_thumbnail(
    user_google_email  = "[USER_EMAIL]",
    presentation_id    = "PRESENTATION_ID",
    page_object_id     = "slide_1",
    thumbnail_size     = "MEDIUM"    # SMALL | MEDIUM | LARGE
)
```

Returns a URL to a rendered thumbnail image. Use for spot-checking
during Phase 4 (VALIDATE). Check title slide, one middle slide, and
closing slide at minimum.

---

## Error Handling

### Common Errors

| Error | Cause | Fix |
|-------|-------|-----|
| `INVALID_ARGUMENT: objectId already exists` | Duplicate ID in objectIds | Ensure slide_{n} IDs are unique across the entire batch |
| `NOT_FOUND: objectId not found` | Wrong element ID or slide already deleted | Verify IDs against layout-cookbook.md; check batch ordering |
| `INVALID_ARGUMENT: startIndex 0 must be less than endIndex 0` | DeleteText on empty element | Skip deleteText for empty elements; use insertText only |
| `FORBIDDEN: insufficient permissions` | File not owned or shared | Verify copy_drive_file succeeded; check Drive permissions |
| `RATE_LIMIT_EXCEEDED` | Too many API calls | Add 1-second delay between batches |

### Recovery Strategy

If any batch fails:
1. Read current presentation state with `get_presentation`
2. Identify which requests succeeded (check for created/modified objects)
3. Build a corrective batch with only the remaining operations
4. Never retry a full batch if partial execution occurred

---

## Worked Example: 8-Slide Internal Brief

### Slide Plan

| # | Layout | Content Summary |
|---|--------|----------------|
| 1 | Title Slide | "AI Agent Lab" / "Accelerating enterprise AI adoption" |
| 2 | Agenda | 5 topics |
| 3 | Body Slide | Background context |
| 4 | Impact Statistic | "73%" / "of enterprises plan AI agent deployment by 2027" |
| 5 | Split Content | Solution overview + 4 bullet details |
| 6 | Body Slide | Recommendations |
| 7 | Alternate Section | "The question isn't if — it's how fast" |
| 8 | Closing / Contact | [USER_NAME]'s contact info |

### Batch 1 — Duplicate (8 requests)

```json
[
  {"duplicateObject": {"objectId": "p", "objectIds": {"p": "slide_1", "i0": "slide_1_el_0", "i1": "slide_1_el_1"}}},
  {"duplicateObject": {"objectId": "g3bcdccd6440_0_27", "objectIds": {"g3bcdccd6440_0_27": "slide_2", "g3bcdccd6440_0_28": "slide_2_el_0", "g3bcdccd6440_0_31": "slide_2_el_1"}}},
  {"duplicateObject": {"objectId": "g3c241362fc1_0_52", "objectIds": {"g3c241362fc1_0_52": "slide_3", "g3c241362fc1_0_53": "slide_3_el_0", "g3c241362fc1_0_56": "slide_3_el_1"}}},
  {"duplicateObject": {"objectId": "g3c241362fc1_0_67", "objectIds": {"g3c241362fc1_0_67": "slide_4", "g3c241362fc1_0_68": "slide_4_el_0", "g3c241362fc1_0_69": "slide_4_el_1"}}},
  {"duplicateObject": {"objectId": "g3c241362fc1_0_57", "objectIds": {"g3c241362fc1_0_57": "slide_5", "g3c241362fc1_0_58": "slide_5_el_0", "g3c241362fc1_0_59": "slide_5_el_1", "g3c241362fc1_0_82": "slide_5_el_2"}}},
  {"duplicateObject": {"objectId": "g3c241362fc1_0_52", "objectIds": {"g3c241362fc1_0_52": "slide_6", "g3c241362fc1_0_53": "slide_6_el_0", "g3c241362fc1_0_56": "slide_6_el_1"}}},
  {"duplicateObject": {"objectId": "g3c241362fc1_0_62", "objectIds": {"g3c241362fc1_0_62": "slide_7", "g3c241362fc1_0_63": "slide_7_el_0"}}},
  {"duplicateObject": {"objectId": "g3c241362fc1_0_77", "objectIds": {"g3c241362fc1_0_77": "slide_8", "g3c241362fc1_0_85": "slide_8_el_0"}}}
]
```

### Batch 2 — Populate (28 requests: 14 deletes + 14 inserts)

```json
[
  {"deleteText": {"objectId": "slide_1_el_0", "textRange": {"type": "ALL"}}},
  {"insertText": {"objectId": "slide_1_el_0", "insertionIndex": 0, "text": "AI Agent Lab"}},
  {"deleteText": {"objectId": "slide_1_el_1", "textRange": {"type": "ALL"}}},
  {"insertText": {"objectId": "slide_1_el_1", "insertionIndex": 0, "text": "Accelerating enterprise AI adoption\nFebruary 2026"}},

  {"deleteText": {"objectId": "slide_2_el_0", "textRange": {"type": "ALL"}}},
  {"insertText": {"objectId": "slide_2_el_0", "insertionIndex": 0, "text": "Agenda"}},
  {"deleteText": {"objectId": "slide_2_el_1", "textRange": {"type": "ALL"}}},
  {"insertText": {"objectId": "slide_2_el_1", "insertionIndex": 0, "text": "The AI agent opportunity\nCurrent enterprise challenges\nOur delivery model\nImplementation roadmap\nExpected outcomes"}},

  {"deleteText": {"objectId": "slide_3_el_0", "textRange": {"type": "ALL"}}},
  {"insertText": {"objectId": "slide_3_el_0", "insertionIndex": 0, "text": "The enterprise AI landscape"}},
  {"deleteText": {"objectId": "slide_3_el_1", "textRange": {"type": "ALL"}}},
  {"insertText": {"objectId": "slide_3_el_1", "insertionIndex": 0, "text": "Organizations are moving beyond chatbots to autonomous AI agents that execute complex workflows\nThe gap between AI potential and enterprise deployment continues to widen\nMost teams lack the infrastructure to deploy, monitor, and govern agents at scale"}},

  {"insertText": {"objectId": "slide_4_el_0", "insertionIndex": 0, "text": "73%"}},
  {"deleteText": {"objectId": "slide_4_el_1", "textRange": {"type": "ALL"}}},
  {"insertText": {"objectId": "slide_4_el_1", "insertionIndex": 0, "text": "of enterprises plan AI agent deployment by 2027 — but fewer than 15% have the infrastructure ready today"}},

  {"deleteText": {"objectId": "slide_5_el_0", "textRange": {"type": "ALL"}}},
  {"insertText": {"objectId": "slide_5_el_0", "insertionIndex": 0, "text": "Our approach"}},
  {"deleteText": {"objectId": "slide_5_el_1", "textRange": {"type": "ALL"}}},
  {"insertText": {"objectId": "slide_5_el_1", "insertionIndex": 0, "text": "End-to-end agent delivery"}},
  {"deleteText": {"objectId": "slide_5_el_2", "textRange": {"type": "ALL"}}},
  {"insertText": {"objectId": "slide_5_el_2", "insertionIndex": 0, "text": "Agent design and architecture workshops\nCustom agent development on enterprise platforms\nDeployment, monitoring, and governance framework\nTeam enablement and knowledge transfer"}},

  {"deleteText": {"objectId": "slide_6_el_0", "textRange": {"type": "ALL"}}},
  {"insertText": {"objectId": "slide_6_el_0", "insertionIndex": 0, "text": "Recommendations"}},
  {"deleteText": {"objectId": "slide_6_el_1", "textRange": {"type": "ALL"}}},
  {"insertText": {"objectId": "slide_6_el_1", "insertionIndex": 0, "text": "Start with a focused pilot — one high-value workflow automated end-to-end\nBuild internal capability alongside external delivery\nEstablish governance guardrails before scaling\nMeasure ROI at each stage to build organizational confidence"}},

  {"deleteText": {"objectId": "slide_7_el_0", "textRange": {"type": "ALL"}}},
  {"insertText": {"objectId": "slide_7_el_0", "insertionIndex": 0, "text": "The question isn't if — it's how fast"}},

  {"deleteText": {"objectId": "slide_8_el_0", "textRange": {"type": "ALL"}}},
  {"insertText": {"objectId": "slide_8_el_0", "insertionIndex": 0, "text": "[USER_NAME]\n[CIRRIUS_ROLE], Cirrius Solutions\nE: [USER_EMAIL]\nP: (XXX) XXX-XXXX\nwww.cirriussolutions.com"}}
]
```

### Batch 3 — Delete Originals

```json
[
  {"deleteObject": {"objectId": "p"}},
  {"deleteObject": {"objectId": "g3c241362fc1_0_43"}},
  {"deleteObject": {"objectId": "g3bcdccd6440_0_27"}},
  {"deleteObject": {"objectId": "g3c241362fc1_0_48"}},
  {"deleteObject": {"objectId": "g3c241362fc1_0_52"}},
  {"deleteObject": {"objectId": "g3bc611e631f_0_13"}},
  {"deleteObject": {"objectId": "g3c241362fc1_0_57"}},
  {"deleteObject": {"objectId": "g3c241362fc1_0_62"}},
  {"deleteObject": {"objectId": "g3c241362fc1_0_67"}},
  {"deleteObject": {"objectId": "g3c241362fc1_0_72"}},
  {"deleteObject": {"objectId": "g3c241362fc1_0_77"}},
  {"deleteObject": {"objectId": "quote_slide_template"}},
  {"deleteObject": {"objectId": "multi_card_template"}},
  {"deleteObject": {"objectId": "code_slide_template"}}
]
```

### Batch 4 — Reorder (read → compare → fix)

After Batch 3, call `get_presentation` to check current order. Slides may
be out of order because `duplicateObject` inserts clones after their source
slide. Build targeted `updateSlidesPosition` requests to fix any misplaced
slides. If already in correct order, skip this batch.

---

## Presentation URL

After all batches complete, the presentation is accessible at:

```
https://docs.google.com/presentation/d/{PRESENTATION_ID}/edit
```

Return this URL to [USER_NAME] as the final deliverable.

---

## Chart / Data Visualization Patterns

### v1: Text-Based Data (No Template Changes)

For data-heavy slides, use existing layouts with structured text formatting.

**Single key metric → Impact Statistic layout:**
Use when there's one headline number with context (e.g., "45% reduction in cycle time").

**Multiple data points → Split Content layout:**
Format data as a structured bullet list with the impact area as the header.

```json
[
  {"deleteText": {"objectId": "slide_5_el_0", "textRange": {"type": "ALL"}}},
  {"insertText": {"objectId": "slide_5_el_0", "insertionIndex": 0, "text": "Performance"}},
  {"deleteText": {"objectId": "slide_5_el_1", "textRange": {"type": "ALL"}}},
  {"insertText": {"objectId": "slide_5_el_1", "insertionIndex": 0, "text": "Key Results"}},
  {"deleteText": {"objectId": "slide_5_el_2", "textRange": {"type": "ALL"}}},
  {"insertText": {"objectId": "slide_5_el_2", "insertionIndex": 0, "text": "Response time: 120ms → 45ms\nThroughput: 2x improvement\nError rate: 3.2% → 0.4%\nUptime: 99.95% SLA achieved"}}
]
```

**Tabular data → Body Slide layout:**
Use aligned text with consistent separators for simple tables.

```json
[
  {"deleteText": {"objectId": "slide_5_el_0", "textRange": {"type": "ALL"}}},
  {"insertText": {"objectId": "slide_5_el_0", "insertionIndex": 0, "text": "Quarterly revenue by region"}},
  {"deleteText": {"objectId": "slide_5_el_1", "textRange": {"type": "ALL"}}},
  {"insertText": {"objectId": "slide_5_el_1", "insertionIndex": 0, "text": "North America — $2.4M (+12%)\nEurope — $1.8M (+8%)\nAPAC — $950K (+22%)\nLATAM — $420K (+15%)"}}
]
```

**Decision tree for data slides:**
```
Single headline number?         → Impact Statistic
Metric + supporting details?    → Split Content
Comparison list or rankings?    → Body Slide (formatted list)
Before/after comparison?        → Split Content (impact area = before, bullets = after)
Need a visual chart?            → v2: Sheets chart embedding (see below)
```

### v2: Google Sheets Chart Embedding (Future)

Embed live charts from Google Sheets into slides using `createSheetsChart`.

**Workflow:**
1. Create a temporary Google Sheet with data
2. Create a chart in the Sheet (via Sheets API)
3. Get the chart's `chartId` from the Sheet
4. Embed the chart in a slide using `createSheetsChart`

**createSheetsChart request:**
```json
{
  "createSheetsChart": {
    "objectId": "slide_5_chart_0",
    "elementProperties": {
      "pageObjectId": "slide_5",
      "size": {
        "width": {"magnitude": 6858000, "unit": "EMU"},
        "height": {"magnitude": 3657600, "unit": "EMU"}
      },
      "transform": {
        "scaleX": 1,
        "scaleY": 1,
        "translateX": 1143000,
        "translateY": 914400,
        "unit": "EMU"
      }
    },
    "spreadsheetId": "{SPREADSHEET_ID}",
    "chartId": 12345,
    "linkingMode": "NOT_LINKED_IMAGE"
  }
}
```

**linkingMode options:**
- `LINKED` — Chart updates when Sheet data changes (requires Sheet access)
- `NOT_LINKED_IMAGE` — Static image snapshot (no Sheet dependency after creation)

**Chart positioning presets:**
| Position | translateX | translateY | width | height |
|----------|-----------|-----------|-------|--------|
| Centered | 1,143,000 | 914,400 | 6,858,000 | 3,657,600 |
| Left half | 457,200 | 914,400 | 3,886,200 | 3,657,600 |
| Right half | 4,800,600 | 914,400 | 3,886,200 | 3,657,600 |

**Note:** v2 requires creating charts in Google Sheets first, which adds complexity.
Prefer v1 text-based patterns unless a visual chart is specifically requested.

---

## Carousel Mode (1:1 Slides)

Carousel decks use a separate 1:1 template. The same 4-batch workflow applies
(Duplicate → Populate → Delete Originals → Reorder) but with different constants
and element IDs.

### Carousel Constants

```
CAROUSEL_TEMPLATE_ID = "1z7DJAHjD19r6Jgl54kCd3xvLShS6pHsaNSLYrecX7VY"
CAROUSEL_PAGE_WIDTH  = 6858000   # EMU (7.5 inches)
CAROUSEL_PAGE_HEIGHT = 6858000   # EMU (7.5 inches)
```

### Carousel Element ID Mapping

| Layout | Source Slide ID | Elements to Clone |
|--------|----------------|-------------------|
| Hook (C1) | `carousel_hook` | `carousel_hook_el_0`, `carousel_hook_el_1` |
| Single-Point (C2) | `carousel_single_point` | `carousel_single_point_el_0`, `carousel_single_point_el_1` |
| Numbered-Point (C3) | `carousel_numbered_point` | `carousel_numbered_point_el_0`, `carousel_numbered_point_el_1`, `carousel_numbered_point_el_2` |
| Quote (C4) | `carousel_quote` | `carousel_quote_el_0`, `carousel_quote_el_1` |
| CTA (C5) | `carousel_cta` | `carousel_cta_el_0`, `carousel_cta_el_1`, `carousel_cta_el_2` |

### Carousel Element Details

| Layout | Element | Content | Empty? |
|--------|---------|---------|--------|
| Hook | el_0 | Hook headline (50 chars) | No |
| Hook | el_1 | Subtext (80 chars) | No |
| Single-Point | el_0 | Main point (60 chars) | No |
| Single-Point | el_1 | Supporting detail (120 chars) | No |
| Numbered-Point | el_0 | Number label ("01", 2 chars) | No |
| Numbered-Point | el_1 | Point title (40 chars) | No |
| Numbered-Point | el_2 | Point detail (100 chars) | No |
| Quote | el_0 | Quote text (150 chars) | No |
| Quote | el_1 | Attribution (60 chars) | No |
| CTA | el_0 | Headline (30 chars) | No |
| CTA | el_1 | CTA action text (25 chars) | No |
| CTA | el_2 | Handle/username (20 chars) | No |

**All carousel elements have placeholder text** — always `deleteText` before `insertText`.

### Carousel Batch 1 Example (7-slide Thought Leadership)

```json
[
  {"duplicateObject": {"objectId": "carousel_hook", "objectIds": {"carousel_hook": "slide_1", "carousel_hook_el_0": "slide_1_el_0", "carousel_hook_el_1": "slide_1_el_1"}}},
  {"duplicateObject": {"objectId": "carousel_single_point", "objectIds": {"carousel_single_point": "slide_2", "carousel_single_point_el_0": "slide_2_el_0", "carousel_single_point_el_1": "slide_2_el_1"}}},
  {"duplicateObject": {"objectId": "carousel_numbered_point", "objectIds": {"carousel_numbered_point": "slide_3", "carousel_numbered_point_el_0": "slide_3_el_0", "carousel_numbered_point_el_1": "slide_3_el_1", "carousel_numbered_point_el_2": "slide_3_el_2"}}},
  {"duplicateObject": {"objectId": "carousel_numbered_point", "objectIds": {"carousel_numbered_point": "slide_4", "carousel_numbered_point_el_0": "slide_4_el_0", "carousel_numbered_point_el_1": "slide_4_el_1", "carousel_numbered_point_el_2": "slide_4_el_2"}}},
  {"duplicateObject": {"objectId": "carousel_numbered_point", "objectIds": {"carousel_numbered_point": "slide_5", "carousel_numbered_point_el_0": "slide_5_el_0", "carousel_numbered_point_el_1": "slide_5_el_1", "carousel_numbered_point_el_2": "slide_5_el_2"}}},
  {"duplicateObject": {"objectId": "carousel_quote", "objectIds": {"carousel_quote": "slide_6", "carousel_quote_el_0": "slide_6_el_0", "carousel_quote_el_1": "slide_6_el_1"}}},
  {"duplicateObject": {"objectId": "carousel_cta", "objectIds": {"carousel_cta": "slide_7", "carousel_cta_el_0": "slide_7_el_0", "carousel_cta_el_1": "slide_7_el_1", "carousel_cta_el_2": "slide_7_el_2"}}}
]
```

### Carousel Batch 3 — Delete Originals

```json
[
  {"deleteObject": {"objectId": "carousel_hook"}},
  {"deleteObject": {"objectId": "carousel_single_point"}},
  {"deleteObject": {"objectId": "carousel_numbered_point"}},
  {"deleteObject": {"objectId": "carousel_quote"}},
  {"deleteObject": {"objectId": "carousel_cta"}}
]
```

### Carousel Image Positioning

For 1:1 slides, use these EMU values:

| Scenario | Width (EMU) | Height (EMU) | TranslateX | TranslateY |
|----------|-------------|--------------|------------|------------|
| Full-bleed | 6,858,000 | 6,858,000 | 0 | 0 |
| Centered | 5,943,600 | 5,943,600 | 457,200 | 457,200 |
| Top half | 6,858,000 | 3,429,000 | 0 | 0 |
| Bottom half | 6,858,000 | 3,429,000 | 0 | 3,429,000 |
