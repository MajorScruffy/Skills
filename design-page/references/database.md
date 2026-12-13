# Database diagram

Read this when the feature stores records and the reader needs to see how those records point at each other. The flow and the architecture sections still come first. This file adds the schema diagram and the field cards after them.

## List

List every record type, every field in its stored order, and every link as `source field → target field`. Mark each link required, optional, or a match that is not enforced.

Done when every link names two fields that exist in the source.

## Schema diagram

Place this diagram after the architecture section.

One box per record type. The box header is the type name. Under it, list the real fields in stored order. A line starts on the referencing field and ends on the field it points at. The arrow sits on that target field.

Three strokes, with a legend under the diagram:

- A required link
- An optional link
- A match that is not enforced

A record type with no links stays on the diagram. Keep every line outside the boxes. A line that runs around the outside of the diagram reads as a border.

## Fields

Under the schema diagram, one card per record type. Write one clear, natural sentence per field explaining what it holds (including units and sign conventions where relevant). Every field drawn above appears here.

## Check

A reader can name the field each line leaves and the field it enters.
