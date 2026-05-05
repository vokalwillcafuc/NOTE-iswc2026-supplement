# Data Notes

This directory provides anonymized data-related materials for reproducing or verifying the experiments reported in the paper.

The full raw NOTAM corpus is not included in this repository because it is subject to data-use restrictions. The original data were used only for research purposes under restricted access conditions. Therefore, this repository provides only anonymized representative examples, aggregate split statistics, annotation rules, schema contracts, preprocessing code, ontology files, prompt templates, and evaluation outputs.

## Available Materials

This directory may include:

- `annotation_guidelines.md`: annotation and normalization rules used for schema-aligned NOTAM extraction.
- `split_statistics.csv`: aggregate train, validation, and test split statistics, if included.
- `sample_anonymized.jsonl`: anonymized representative examples, if included.

The complete raw and processed datasets are not publicly released.

## Data Format

Each NOTAM sample is represented as a raw message containing standard NOTAM fields, including Item Q and Item E. The extraction task mainly uses:

- Item Q as the standardized prior signal.
- Item E as the free-text evidence segment.

The model input is constructed as:

```text
Q-code: <four-letter Q-code>. Text: <Item E text>
```

The target output is a schema-aligned JSON record determined by the predicted NOTAM type.

## Data Splits

The experiments use a message-level split into training, validation, and test sets. The split is performed before model training and evaluation to avoid overlap across subsets.

The reported split ratio is:

```text
training : validation : test = 6 : 2 : 2
```

Aggregate split statistics are provided in `split_statistics.csv` when available.

## Data Availability Statement

The full raw NOTAM corpus cannot be publicly released due to data-use restrictions. To support independent verification, this repository provides anonymized examples, preprocessing scripts, schema contracts, ontology files, prompt templates, annotation guidelines, aggregate split statistics, and reported metric tables.

Complete end-to-end reproduction requires access to the restricted NOTAM corpus under the same access conditions.
