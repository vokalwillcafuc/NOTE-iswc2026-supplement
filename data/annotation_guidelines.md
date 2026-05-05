# Annotation Guidelines

This document describes the annotation and normalization rules used for schema-aligned NOTAM extraction.

## 1. Annotation Scope

Annotation focuses on the free-text evidence field of each NOTAM, namely Item E. Item Q is used as a standardized prior signal for type-aware routing, while Item E provides the main textual evidence for structured extraction.

Other NOTAM fields, including Item A, Item B, Item C, Item D, Item F, and Item G, are used as structured contextual fields when needed. They are not used to infer unsupported semantic content in Item E.

## 2. Type System

Each NOTAM is assigned to one of seven operational types:

| Type | Scope |
|---|---|
| Type-A | Aerodrome and runway availability; declared distances |
| Type-B | Maneuvering area and apron operational constraints |
| Type-C | CNS/ATM and NAVAID availability; performance degradation |
| Type-D | ATS routes, flight levels, and airspace activities |
| Type-E | Instrument procedures and operating minima amendments |
| Type-F | Meteorological conditions, runway surface condition, and braking performance |
| Type-G | Operational advisories and non-critical information |

The assigned type determines the active schema contract and the admissible output fields.

## 3. Evidence-Based Annotation

Annotations must be grounded in the explicit text of Item E.

Annotators should not infer information that is not directly stated or strongly implied by standard NOTAM expressions. If a value cannot be determined from the evidence, it should be marked as `null`.

Example:

```text
E) RWY 04/22 CLSD DUE TO WIP.
```

The annotated runway identifier is `04/22`, the runway status is `CLSD`, and the reason is `WIP`.

## 4. Schema-Aligned Output

Each sample is normalized into a JSON object that follows the schema contract of its type. The output keys must match the type-specific schema.

General rules:

- Use `null` for missing or unspecified values.
- Use arrays for multiple values.
- Preserve operational abbreviations when they represent standard NOTAM status or reason expressions.
- Do not create fields that are not allowed by the active schema.
- Do not add explanatory text outside the JSON object.

## 5. Field Normalization Rules

### 5.1 Identifiers

Object prefixes such as `RWY`, `TWY`, and `APRON` should be removed when the schema expects only the identifier.

Examples:

```text
RWY 04/22 -> 04/22
TWY A -> A
APRON NORTH -> NORTH
```

### 5.2 Status Values

Standard operational status abbreviations should be preserved.

Examples:

```text
CLSD
U/S
NOT AVBL
LIMITED
OPEN
```

When the status is expressed in a longer phrase, it should be normalized only if the meaning is unambiguous.

### 5.3 Reasons

Reason expressions should be copied from the evidence when available.

Examples:

```text
DUE TO WIP -> WIP
DUE TO MAINT -> MAINT
DUE TO OBST -> OBST
```

If no reason is given, the field should be `null`.

### 5.4 Time and Altitude Constraints

Time constraints from Item D and altitude limits from Item F and Item G may be retained as structured contextual fields. They should not be used to infer entity attributes that are not present in Item E.

### 5.5 Multiple Objects

When a NOTAM mentions multiple objects of the same type, each object should be represented as a separate item in the corresponding array.

Example:

```json
{
  "taxiway": [
    {
      "taxiway_identifier": "A",
      "taxiway_status": "CLSD",
      "taxiway_reason": "WIP",
      "affected_segment": null
    },
    {
      "taxiway_identifier": "B",
      "taxiway_status": "CLSD",
      "taxiway_reason": "WIP",
      "affected_segment": null
    }
  ]
}
```

## 6. Type-Specific Annotation Notes

### 6.1 Type-A

Annotate aerodrome and runway availability, runway closures, runway restrictions, declared distances, affected segments, reasons, and exceptions.

Typical fields include:

- `runway_identifier`
- `runway_status`
- `runway_reason`
- `declared_distance`
- `affected_segment`
- `exception`

### 6.2 Type-B

Annotate taxiway, apron, stand, ground work, and parking-related operational constraints.

Typical fields include:

- `taxiway_identifier`
- `taxiway_status`
- `apron_identifier`
- `apron_status`
- `ground_work_type`
- `parking_stand_number`
- `parking_restriction`

### 6.3 Type-C

Annotate navigation aids, frequencies, channels, related runways, service status, and affected areas.

Typical fields include:

- `navaid_type`
- `navaid_identifier`
- `related_runway`
- `navaid_frequency`
- `navaid_channel`
- `navaid_status`
- `affected_area`

### 6.4 Type-D

Annotate airspace activities, geographical areas, altitude constraints, time activities, route impacts, and references.

Typical fields include:

- `airspace_activity_type`
- `airspace_activity_identifier`
- `airspace_activity_status`
- `geographical_area`
- `altitude_limit`
- `time_activity`
- `route_impact`

### 6.5 Type-E

Annotate procedure changes, operating minima, obstacles, NAVAID impacts, equipment requirements, climb performance, and references.

Typical fields include:

- `procedure_type`
- `procedure_name`
- `related_runway`
- `procedure_transition`
- `procedure_amendment`
- `procedure_status`
- `minimums`
- `obstacle`

### 6.6 Type-F

Annotate runway surface condition, braking action, contamination, visibility, precipitation, temperature, and related weather or surface observations.

Typical fields include:

- `runway_identifier`
- `runway_friction_code`
- `coverage_percentage`
- `surface_depth`
- `surface_type`
- `surface_condition`
- `braking_action`
- `visibility`

### 6.7 Type-G

Annotate advisory or support information that does not fit the stricter operational constraint types.

Typical fields include:

- `facility_name`
- `facility_status`
- `advisory_text`
- `reference`
- `remark`

## 7. Ambiguity Handling

When a phrase can be mapped to multiple fields, annotators should choose the field that best matches the operational meaning under the active type schema.

If the evidence is insufficient, the field should be set to `null`.

If the whole sample cannot be reliably mapped to the active schema, it should be marked for review rather than completed by inference.

## 8. Quality Control

The annotation process follows these checks:

1. The NOTAM type must be consistent with the core operational object.
2. The output JSON must conform to the active schema.
3. Required fields must be present.
4. Unsupported fields must not be added.
5. Values must be grounded in Item E or structured NOTAM fields.
6. Ambiguous cases should be reviewed manually.
