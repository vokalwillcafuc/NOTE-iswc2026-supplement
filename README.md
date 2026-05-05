# NOTE: Ontology-Grounded Type-Aware Extraction for NOTAMs

This repository provides anonymized supplemental material for the paper:

**NOTE: An Ontology-Grounded Type-Aware Extraction Framework for Notices to Air Missions**

The repository contains source code, schema contracts, prompt templates, ontology resources, anonymized examples, and result tables for reproducing or verifying the main workflow reported in the paper.

## Overview

NOTE is a type-aware and ontology-grounded extraction framework for Notices to Air Missions (NOTAMs). It transforms a raw NOTAM into a schema-valid structured record and then maps the validated record into a dynamic semantic ontology.

The main workflow includes:

1. Deterministic NOTAM field parsing.
2. Construction of a dual-channel input from Q-code and Item E.
3. Type-aware routing with a RoBERTa-BiCAF classifier.
4. Schema-conditioned structured extraction.
5. Deterministic validation and normalization.
6. Ontology-grounded semantic instantiation.
7. RDF materialization.

## Repository Structure

```text
anonymous-note-iswc2026/
├── README.md
├── requirements.txt
├── config.example.yaml
├── .gitignore
├── LICENSE
├── src/
│   ├── run_pipeline.py
│   ├── classify_model.py
│   ├── data_processor.py
│   ├── extract_regular.py
│   ├── rdf_mapper.py
│   ├── type_schema.py
│   └── type_prompt.py
├── ontology/
│   └── notam_dynamic_ontology.rdf
├── examples/
│   ├── README.md
│   ├── sample_notams.jsonl
│   ├── sample_outputs.jsonl
│   └── mapped_example.rdf
├── results/
│   ├── routing_results.csv
│   ├── extraction_results.csv
│   ├── ontology_mapping_results.csv
│   └── type_level_results.csv
└── data/
    ├── README.md
    └── annotation_guidelines.md
```

## Main Components

### Source Code

The `src/` directory contains the core implementation:

- `run_pipeline.py`: end-to-end pipeline for NOTAM parsing, type prediction, schema-conditioned extraction, and RDF mapping.
- `classify_model.py`: RoBERTa-BiCAF routing model.
- `data_processor.py`: Q-code and Item E input construction.
- `extract_regular.py`: deterministic NOTAM field parser.
- `rdf_mapper.py`: ontology-grounded RDF materialization.
- `type_schema.py`: type-specific schema contracts.
- `type_prompt.py`: type-specific prompt templates.

### Ontology

The `ontology/` directory contains the dynamic semantic ontology used for semantic instantiation and RDF materialization.

### Examples

The `examples/` directory provides anonymized NOTAM examples and corresponding schema-aligned outputs. These examples are included only for review and verification of the workflow.

### Results

The `results/` directory may contain aggregate result tables corresponding to the reported routing, extraction, ontology mapping, and type-level analysis results.

### Data Notes

The `data/` directory provides data availability notes and annotation guidelines. The full raw NOTAM corpus is not included due to data-use restrictions.

## Installation

Python 3.12 is recommended.

```bash
pip install -r requirements.txt
```

For GPU inference, install a PyTorch version compatible with the local CUDA environment. Four-bit model loading requires a CUDA-compatible installation of `bitsandbytes`.

## Configuration

The repository provides an example configuration file:

```text
config.example.yaml
```

For local execution, copy it to `config.yaml` and modify the model paths:

```bash
cp config.example.yaml config.yaml
```

On Windows:

```bash
copy config.example.yaml config.yaml
```

The file `config.yaml` is ignored by Git and should not be uploaded, because it may contain local paths or private configuration details.

A typical configuration includes:

```yaml
models:
  roberta_path: "roberta-base"
  classifier_checkpoint: "checkpoints/best_notam_classifier.pth"
  extract_model_path: "Qwen/Qwen3-4B"

generation:
  max_new_tokens: 1024
  temperature: 0.2
  top_p: 0.9
  repetition_penalty: 1.1
  load_in_4bit: true

classifier:
  num_classes: 7
  hidden_size: 768
  num_heads: 8
  dropout: 0.1
  max_length: 256

ontology:
  path: "ontology/notam_dynamic_ontology.rdf"

output:
  rdf_output_dir: "rdf_output"
  rdf_format: "xml"
```

## Quick Demo

After preparing `config.yaml`, run:

```bash
python src/run_pipeline.py
```

Then paste a NOTAM message and press Enter on an empty line to start processing.

A typical input format is:

```text
(A1138/24 NOTAMN
Q)LBSR/QMRLC/IV/NBO/A/000/999/4234N02731E005
A)LBBG B)2410250602 C)2410250830
E)RWY 04/22 CLSD DUE TO WIP.)
```

The pipeline outputs:

- predicted NOTAM type,
- parsed structured fields,
- extracted schema-aligned entities,
- RDF mapping result,
- RDF output file path.

## Reproducibility Notes

This repository supports verification of the main technical components:

- deterministic field parsing,
- Q-code and Item E preprocessing,
- BiCAF-based type-aware routing architecture,
- schema-conditioned extraction prompts,
- type-specific schema contracts,
- ontology-grounded RDF mapping,
- aggregate result tables.

The complete end-to-end reproduction requires access to the restricted NOTAM dataset and the trained model checkpoints under the same access conditions.

## Data Availability

The full raw NOTAM corpus is not included because it is subject to data-use restrictions. To support independent verification, this repository provides anonymized examples, preprocessing scripts, schema contracts, ontology files, prompt templates, annotation guidelines, and reported metric tables.

## Model Weights

Large model checkpoints are not included in this repository. The configuration file specifies where local checkpoints should be placed. If model weights are provided separately during review, they should be placed under the paths defined in `config.yaml`.

## Anonymous Review

This repository has been prepared for anonymous review. It does not include author names, institutional information, email addresses, funding information, raw private data, API keys, or local configuration files.

## License

The source code is released under the MIT License unless otherwise stated. The included anonymized examples and ontology resources are provided for academic review and reproducibility verification.
