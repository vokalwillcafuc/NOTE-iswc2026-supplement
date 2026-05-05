import argparse
import json
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

import torch
import yaml
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

import type_prompt
import type_schema
from classify_model import NOTAMClassifier
from data_processor import extract_q_and_text
from extract_regular import extract_notam_fields
from rdf_mapper import map_single_notam_to_rdf


LABEL_MAP = {
    0: "Type-A",
    1: "Type-B",
    2: "Type-C",
    3: "Type-D",
    4: "Type-E",
    5: "Type-F",
    6: "Type-G",
}


def load_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    project_root = Path(__file__).resolve().parents[1]
    candidate = Path(config_path) if config_path else project_root / "config.yaml"

    if not candidate.exists():
        candidate = project_root / "config.example.yaml"

    if not candidate.exists():
        raise FileNotFoundError(
            "No configuration file was found. Provide --config or create config.yaml."
        )

    with candidate.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ValueError(f"Invalid configuration file: {candidate}")

    config["_project_root"] = str(project_root)
    return config


def resolve_path(path_value: str, project_root: Path) -> Path:
    path = Path(path_value)
    return path if path.is_absolute() else project_root / path


def flatten_json_readable(data: Any, prefix: str = "") -> List[Tuple[str, Any]]:
    lines: List[Tuple[str, Any]] = []

    if isinstance(data, dict):
        for key, value in data.items():
            full_key = f"{prefix}.{key}" if prefix else key
            lines.extend(flatten_json_readable(value, full_key))
    elif isinstance(data, list):
        if all(not isinstance(item, (dict, list)) for item in data):
            joined = ", ".join(str(item) for item in data if item is not None)
            if joined:
                lines.append((prefix, joined))
        else:
            for item in data:
                lines.extend(flatten_json_readable(item, prefix))
    elif data is not None:
        lines.append((prefix, data))

    return lines


def format_json_text(json_data: Any, keep_path: bool = False) -> str:
    output_lines = []
    for key, value in flatten_json_readable(json_data):
        display_key = key if keep_path else key.split(".")[-1]
        output_lines.append(f"{display_key}: {value}")
    return "\n".join(output_lines)


def read_notam_from_stdin() -> str:
    print("Enter a NOTAM message. Finish input with an empty line:")
    lines = []
    while True:
        line = input()
        if not line:
            break
        lines.append(line)
    return "\n".join(lines)


class NOTAMPipeline:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.project_root = Path(config["_project_root"])
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        self.classifier_tokenizer = None
        self.classifier_model = None
        self.extract_tokenizer = None
        self.extract_model = None

        self._load_classifier()
        self._load_extractor()

    def _load_classifier(self) -> None:
        model_config = self.config["models"]
        classifier_config = self.config["classifier"]

        roberta_path = model_config["roberta_path"]
        checkpoint_path = resolve_path(model_config["classifier_checkpoint"], self.project_root)

        if not checkpoint_path.exists():
            raise FileNotFoundError(
                f"Classifier checkpoint was not found: {checkpoint_path}. "
                "Update classifier_checkpoint in config.yaml."
            )

        self.classifier_tokenizer = AutoTokenizer.from_pretrained(roberta_path)
        self.classifier_model = NOTAMClassifier(
            num_classes=classifier_config.get("num_classes", 7),
            pretrained_model=roberta_path,
            hidden_size=classifier_config.get("hidden_size", 768),
            num_heads=classifier_config.get("num_heads", 8),
            dropout=classifier_config.get("dropout", 0.1),
            tokenizer=self.classifier_tokenizer,
        )

        state_dict = torch.load(checkpoint_path, map_location=self.device)
        self.classifier_model.load_state_dict(state_dict)
        self.classifier_model.to(self.device)
        self.classifier_model.eval()

    def _load_extractor(self) -> None:
        model_config = self.config["models"]
        generation_config = self.config["generation"]

        model_path = model_config["extract_model_path"]

        self.extract_tokenizer = AutoTokenizer.from_pretrained(
            model_path,
            trust_remote_code=True,
            padding_side="left",
        )
        if self.extract_tokenizer.pad_token is None:
            self.extract_tokenizer.pad_token = self.extract_tokenizer.eos_token

        quantization_config = None
        if generation_config.get("load_in_4bit", False):
            quantization_config = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_compute_dtype=torch.float16,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_use_double_quant=True,
            )

        self.extract_model = AutoModelForCausalLM.from_pretrained(
            model_path,
            device_map="auto",
            quantization_config=quantization_config,
            low_cpu_mem_usage=True,
            trust_remote_code=True,
        )
        self.extract_model.eval()

    @staticmethod
    def build_structured_info(notam_text: str) -> Dict[str, Any]:
        fields = extract_notam_fields(notam_text)
        q_field = fields.get("Q", "") or ""

        return {
            "id": fields.get("id"),
            "operation": fields.get("operation"),
            "target": fields.get("target"),
            "FIR": q_field[:4] if len(q_field) >= 4 else "",
            "aerodrome": fields.get("A"),
            "start_time": fields.get("B"),
            "end_time": fields.get("C"),
            "daily_schedule": fields.get("D"),
            "lower_limit": fields.get("F"),
            "upper_limit": fields.get("G"),
            "E": fields.get("E"),
        }

    def classify_notam(self, raw_notam_text: str) -> Tuple[str, str]:
        parsed = extract_notam_fields(raw_notam_text)
        model_text = extract_q_and_text(parsed)
        if not model_text:
            raise ValueError("Q-code or E-field could not be extracted from the input NOTAM.")

        max_length = self.config["classifier"].get("max_length", 256)
        inputs = self.classifier_tokenizer(
            [model_text],
            padding=True,
            truncation=True,
            max_length=max_length,
            return_tensors="pt",
        ).to(self.device)

        with torch.no_grad():
            logits = self.classifier_model(
                inputs["input_ids"],
                inputs["attention_mask"],
                [model_text],
            )
            pred_index = torch.argmax(logits, dim=1).item()

        return model_text, LABEL_MAP[pred_index]

    def extract_entities_by_type(self, e_text: str, pred_label: str) -> Tuple[Dict[str, Any], str]:
        schema_registry = getattr(type_schema, "Type_Schema", None)
        prompt_registry = (
            getattr(type_prompt, "Type_Prompt", None)
            or getattr(type_prompt, "Type_Preprompt", None)
            or getattr(type_prompt, "Type_Preprompt", None)
        )

        if schema_registry is None:
            raise AttributeError("type_schema.py must define Type_Schema.")
        if prompt_registry is None:
            raise AttributeError("type_prompt.py must define Type_Prompt or Type_Preprompt.")

        schema = schema_registry.get(pred_label)
        prompt = prompt_registry.get(pred_label)

        if schema is None or prompt is None:
            raise ValueError(f"Schema or prompt was not found for {pred_label}.")

        messages = [
            {"role": "system", "content": prompt},
            {
                "role": "user",
                "content": (
                    f"E-field text:\n{e_text}\n\n"
                    f"Return one JSON object that conforms to this schema:\n"
                    f"{json.dumps(schema, indent=2, ensure_ascii=False)}"
                ),
            },
        ]

        text = self.extract_tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
        )
        inputs = self.extract_tokenizer(text, return_tensors="pt").to(self.extract_model.device)

        generation_config = self.config["generation"]
        with torch.no_grad():
            output_ids = self.extract_model.generate(
                **inputs,
                max_new_tokens=generation_config.get("max_new_tokens", 1024),
                temperature=generation_config.get("temperature", 0.2),
                top_p=generation_config.get("top_p", 0.9),
                do_sample=generation_config.get("do_sample", True),
                repetition_penalty=generation_config.get("repetition_penalty", 1.1),
                eos_token_id=self.extract_tokenizer.eos_token_id,
            )

        output_text = self.extract_tokenizer.decode(
            output_ids[0][inputs["input_ids"].shape[1]:],
            skip_special_tokens=True,
        )
        return json.loads(output_text), output_text

    def map_notam_pipeline(self, notam_text: str) -> Dict[str, Any]:
        if not notam_text.strip():
            raise ValueError("The input NOTAM message is empty.")

        structured_info = self.build_structured_info(notam_text)
        _, pred_label = self.classify_notam(notam_text)

        entities, raw_output_text = self.extract_entities_by_type(
            structured_info.get("E", "") or "",
            pred_label,
        )

        ontology_path = resolve_path(self.config["ontology"]["path"], self.project_root)
        output_config = self.config["output"]
        output_dir = resolve_path(output_config.get("rdf_output_dir", "rdf_output"), self.project_root)
        output_dir.mkdir(parents=True, exist_ok=True)

        rdf_format = output_config.get("rdf_format", "xml")
        rdf_suffix = "ttl" if rdf_format.lower() in {"ttl", "turtle"} else "rdf"
        safe_id = (structured_info.get("id") or "UNKNOWN").replace("/", "_")
        rdf_output_path = output_dir / f"mapped_{safe_id}.{rdf_suffix}"

        mapper, notam_node, validation_errors = map_single_notam_to_rdf(
            ontology_path=str(ontology_path),
            raw_text=notam_text,
            pred_label=pred_label,
            structured_info=structured_info,
            entities=entities,
            output_path=str(rdf_output_path),
            output_format=rdf_format,
        )

        return {
            "pred_label": pred_label,
            "structured_info": structured_info,
            "entities": entities,
            "raw_output_text": raw_output_text,
            "notam_node": str(notam_node),
            "validation_errors": validation_errors,
            "rdf_output_path": str(rdf_output_path),
            "mapper": mapper,
        }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the NOTE NOTAM extraction and RDF mapping pipeline.")
    parser.add_argument("--config", default=None, help="Path to config.yaml.")
    parser.add_argument("--input", default=None, help="Path to a text file containing one NOTAM message.")
    args = parser.parse_args()

    config = load_config(args.config)

    if args.input:
        notam_text = Path(args.input).read_text(encoding="utf-8")
    else:
        notam_text = read_notam_from_stdin()

    pipeline = NOTAMPipeline(config)
    result = pipeline.map_notam_pipeline(notam_text)

    print("Type prediction")
    print(f"Type: {result['pred_label']}")

    print("\nStructured fields")
    for key, value in result["structured_info"].items():
        if key != "E" and value not in ("", None):
            print(f"{key}: {value}")

    print("\nExtracted entities")
    print(format_json_text(result["entities"]))

    print("\nRDF mapping")
    print(f"NOTAM node: {result['notam_node']}")
    print(f"RDF output path: {result['rdf_output_path']}")

    if result["validation_errors"]:
        print("\nValidation warnings")
        for error in result["validation_errors"]:
            print(f"- {error}")
    else:
        print("Validation passed.")


if __name__ == "__main__":
    main()
