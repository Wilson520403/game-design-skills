#!/usr/bin/env python3
"""Shared payload contracts for the Game Design Skills Suite.

The module deliberately has no mandatory third-party dependencies.  It accepts
JSON and the conservative YAML subset emitted by :func:`dump_yaml`, including
nested mappings, scalar sequences, sequences of mappings, and multi-document
streams.  When PyYAML is installed it is used as an additional standards-
compliant parser, but all suite-generated payloads remain readable without it.
"""

from __future__ import annotations

import ast
import json
import math
import os
import re
import sys
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple


class PayloadError(ValueError):
    """Raised when a payload cannot be parsed or violates its contract."""


PAYLOAD_ORDER = [
    "ConceptAndFormalElements",
    "ToyAndKinematics",
    "SpatialTopologyAndEncounters",
    "FullSystemAudit",
]

SUPPORTED_VERSIONS = {
    "ConceptAndFormalElements": {"1.0"},
    "ToyAndKinematics": {"1.0", "1.1"},
    "SpatialTopologyAndEncounters": {"1.1"},
    "FullSystemAudit": {"1.0"},
}

PAYLOAD_DESCRIPTIONS = {
    "ConceptAndFormalElements": "Contract 1: concept, experience goals, and formal elements",
    "ToyAndKinematics": "Contract 2: core toy verb and gameplay kinematics",
    "SpatialTopologyAndEncounters": "Contract 3: spatial metrics, encounters, and pacing",
    "FullSystemAudit": "Contract 4: lens audit, tetrad balance, and surgical fixes",
}


# ---------------------------------------------------------------------------
# Source loading and YAML/JSON parsing
# ---------------------------------------------------------------------------


def _read_source(source: str) -> str:
    if source == "-":
        return sys.stdin.read()
    try:
        if os.path.isfile(source):
            with open(source, "r", encoding="utf-8") as handle:
                return handle.read()
    except (OSError, ValueError):
        # Treat values that are not valid filesystem paths as inline payloads.
        pass
    return source


def _split_yaml_documents(raw_text: str) -> List[str]:
    documents: List[List[str]] = [[]]
    for raw_line in raw_text.splitlines():
        marker = raw_line.strip()
        if marker == "---":
            if any(line.strip() for line in documents[-1]):
                documents.append([])
            continue
        if marker == "...":
            if any(line.strip() for line in documents[-1]):
                documents.append([])
            continue
        documents[-1].append(raw_line)
    return ["\n".join(lines).strip() for lines in documents if any(line.strip() for line in lines)]


def _strip_inline_comment(value: str) -> str:
    quote: Optional[str] = None
    escaped = False
    bracket_depth = 0
    for index, char in enumerate(value):
        if escaped:
            escaped = False
            continue
        if char == "\\" and quote == '"':
            escaped = True
            continue
        if quote:
            if char == quote:
                quote = None
            continue
        if char in ("'", '"'):
            quote = char
        elif char in "[{(":
            bracket_depth += 1
        elif char in "]})":
            bracket_depth = max(0, bracket_depth - 1)
        elif char == "#" and bracket_depth == 0 and (index == 0 or value[index - 1].isspace()):
            return value[:index].rstrip()
    return value.rstrip()


def _find_mapping_colon(text: str) -> int:
    quote: Optional[str] = None
    escaped = False
    bracket_depth = 0
    for index, char in enumerate(text):
        if escaped:
            escaped = False
            continue
        if char == "\\" and quote == '"':
            escaped = True
            continue
        if quote:
            if char == quote:
                quote = None
            continue
        if char in ("'", '"'):
            quote = char
        elif char in "[{(":
            bracket_depth += 1
        elif char in "]})":
            bracket_depth = max(0, bracket_depth - 1)
        elif char == ":" and bracket_depth == 0:
            return index
    return -1


def _parse_scalar(raw_value: str) -> Any:
    value = _strip_inline_comment(raw_value).strip()
    if value == "":
        return ""

    lowered = value.lower()
    if lowered in {"null", "none", "~"}:
        return None
    if lowered == "true":
        return True
    if lowered == "false":
        return False

    if value.startswith('"'):
        try:
            parsed = json.loads(value)
        except json.JSONDecodeError as exc:
            raise PayloadError("Invalid double-quoted YAML string: {0}".format(value)) from exc
        if not isinstance(parsed, str):
            raise PayloadError("Expected a quoted string, got: {0}".format(value))
        return parsed

    if value.startswith("'"):
        if len(value) < 2 or not value.endswith("'"):
            raise PayloadError("Invalid single-quoted YAML string: {0}".format(value))
        return value[1:-1].replace("''", "'")

    if value.startswith("[") or value.startswith("{"):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            try:
                parsed = ast.literal_eval(value)
            except (ValueError, SyntaxError) as exc:
                raise PayloadError("Invalid inline YAML collection: {0}".format(value)) from exc
            if not isinstance(parsed, (list, dict)):
                raise PayloadError("Inline YAML value must be a list or mapping: {0}".format(value))
            return parsed

    if re.match(r"^[+-]?\d+$", value):
        return int(value)
    if re.match(r"^[+-]?(?:\d+\.\d*|\d*\.\d+|\d+)(?:[eE][+-]?\d+)?$", value):
        parsed_float = float(value)
        if not math.isfinite(parsed_float):
            raise PayloadError("Non-finite numbers are not supported")
        return parsed_float

    return value


def _parse_key(raw_key: str) -> str:
    key = raw_key.strip()
    if not key:
        raise PayloadError("YAML mapping keys cannot be empty")
    if key.startswith(('"', "'")):
        parsed = _parse_scalar(key)
        if not isinstance(parsed, str):
            raise PayloadError("YAML mapping keys must be strings")
        return parsed
    return key


def _parse_yaml_subset(document: str) -> Any:
    lines: List[Tuple[int, str, int]] = []
    for line_number, raw_line in enumerate(document.splitlines(), 1):
        if not raw_line.strip() or raw_line.lstrip().startswith("#"):
            continue
        if "\t" in raw_line[: len(raw_line) - len(raw_line.lstrip())]:
            raise PayloadError("Tabs are not allowed for YAML indentation (line {0})".format(line_number))
        indent = len(raw_line) - len(raw_line.lstrip(" "))
        content = raw_line[indent:].rstrip()
        lines.append((indent, content, line_number))

    if not lines:
        return {}

    def parse_block(index: int, indent: int) -> Tuple[Any, int]:
        if index >= len(lines):
            return {}, index

        is_sequence = lines[index][0] == indent and (
            lines[index][1] == "-" or lines[index][1].startswith("- ")
        )
        container: Any = [] if is_sequence else {}

        while index < len(lines):
            current_indent, content, line_number = lines[index]
            if current_indent < indent:
                break
            if current_indent > indent:
                raise PayloadError("Unexpected indentation on line {0}".format(line_number))

            current_is_sequence = content == "-" or content.startswith("- ")
            if current_is_sequence != is_sequence:
                raise PayloadError("Cannot mix mapping and sequence entries at line {0}".format(line_number))

            if is_sequence:
                item_text = content[1:].strip()
                index += 1
                if not item_text:
                    if index < len(lines) and lines[index][0] > indent:
                        item, index = parse_block(index, lines[index][0])
                    else:
                        item = None
                    container.append(item)
                    continue

                colon_index = _find_mapping_colon(item_text)
                if colon_index >= 0:
                    key = _parse_key(item_text[:colon_index])
                    raw_value = item_text[colon_index + 1 :].strip()
                    item_map: Dict[str, Any] = {}
                    if raw_value:
                        item_map[key] = _parse_scalar(raw_value)
                    elif index < len(lines) and lines[index][0] > indent + 2:
                        item_map[key], index = parse_block(index, lines[index][0])
                    else:
                        item_map[key] = {}

                    if index < len(lines) and lines[index][0] > indent:
                        tail, index = parse_block(index, lines[index][0])
                        if not isinstance(tail, dict):
                            raise PayloadError("Sequence mapping tail must be a mapping near line {0}".format(line_number))
                        for tail_key, tail_value in tail.items():
                            if tail_key in item_map:
                                raise PayloadError("Duplicate YAML key '{0}' near line {1}".format(tail_key, line_number))
                            item_map[tail_key] = tail_value
                    container.append(item_map)
                else:
                    container.append(_parse_scalar(item_text))
                continue

            colon_index = _find_mapping_colon(content)
            if colon_index < 0:
                raise PayloadError("Expected 'key: value' on line {0}".format(line_number))
            key = _parse_key(content[:colon_index])
            if key in container:
                raise PayloadError("Duplicate YAML key '{0}' on line {1}".format(key, line_number))
            raw_value = content[colon_index + 1 :].strip()
            index += 1
            if raw_value:
                container[key] = _parse_scalar(raw_value)
            elif index < len(lines) and lines[index][0] > indent:
                container[key], index = parse_block(index, lines[index][0])
            else:
                container[key] = {}

        return container, index

    parsed, final_index = parse_block(0, lines[0][0])
    if final_index != len(lines):
        _, _, line_number = lines[final_index]
        raise PayloadError("Could not parse YAML near line {0}".format(line_number))
    return parsed


def parse_payload_documents(source: str) -> List[Dict[str, Any]]:
    """Parse a path, stdin marker, or inline JSON/YAML payload stream."""
    raw_text = _read_source(source).lstrip("\ufeff").strip()
    if not raw_text:
        return []

    # A single JSON document is the fastest and most exact path.
    try:
        parsed_json = json.loads(raw_text)
    except json.JSONDecodeError:
        parsed_json = None
    else:
        if not isinstance(parsed_json, dict):
            raise PayloadError("Payload root must be a mapping/object")
        return [parsed_json]

    documents = _split_yaml_documents(raw_text)
    if not documents:
        return []

    # Prefer PyYAML when available, while preserving a zero-dependency fallback.
    try:
        import yaml  # type: ignore
    except ImportError:
        yaml = None

    parsed_documents: List[Dict[str, Any]] = []
    for document in documents:
        if yaml is not None:
            try:
                class UniqueKeyLoader(yaml.SafeLoader):
                    pass

                def construct_unique_mapping(loader: Any, node: Any, deep: bool = False) -> Dict[Any, Any]:
                    loader.flatten_mapping(node)
                    mapping: Dict[Any, Any] = {}
                    for key_node, value_node in node.value:
                        key = loader.construct_object(key_node, deep=deep)
                        try:
                            duplicate = key in mapping
                        except TypeError as exc:
                            raise PayloadError("YAML mapping keys must be hashable") from exc
                        if duplicate:
                            raise PayloadError("Duplicate YAML key '{0}'".format(key))
                        mapping[key] = loader.construct_object(value_node, deep=deep)
                    return mapping

                UniqueKeyLoader.add_constructor(
                    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
                    construct_unique_mapping,
                )
                parsed = yaml.load(document, Loader=UniqueKeyLoader)
            except PayloadError:
                raise
            except Exception as exc:
                raise PayloadError("Invalid YAML payload: {0}".format(exc)) from exc
        else:
            parsed = _parse_yaml_subset(document)
        if parsed is None:
            continue
        if not isinstance(parsed, dict):
            raise PayloadError("Each payload document root must be a mapping/object")
        parsed_documents.append(parsed)
    return parsed_documents


def parse_payload_data(source: str) -> Dict[str, Any]:
    """Parse exactly one payload document.

    Multi-document streams are intentionally rejected so callers cannot
    silently merge or ignore contracts.
    """
    documents = parse_payload_documents(source)
    if not documents:
        return {}
    if len(documents) != 1:
        raise PayloadError(
            "Expected exactly one payload document, received {0}; use a bundle-aware command".format(len(documents))
        )
    return documents[0]


# ---------------------------------------------------------------------------
# Safe YAML serialization
# ---------------------------------------------------------------------------


def _dump_key(key: Any) -> str:
    if not isinstance(key, str):
        raise PayloadError("YAML mapping keys must be strings")
    if re.match(r"^[A-Za-z_][A-Za-z0-9_-]*$", key):
        return key
    return json.dumps(key, ensure_ascii=False)


def _dump_scalar(value: Any) -> str:
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, str):
        lowered = value.lower()
        if re.match(r"^[A-Za-z_][A-Za-z0-9_.+/-]*$", value) and lowered not in {"true", "false", "null", "none"}:
            return value
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, int) and not isinstance(value, bool):
        return str(value)
    if isinstance(value, float):
        if not math.isfinite(value):
            raise PayloadError("Cannot serialize non-finite numbers")
        return repr(value)
    raise PayloadError("Unsupported YAML scalar type: {0}".format(type(value).__name__))


def dump_yaml(data: Dict[str, Any]) -> str:
    """Serialize a payload using a deterministic, safely quoted YAML subset."""
    if not isinstance(data, dict):
        raise PayloadError("Payload root must be a mapping/object")

    def emit(value: Any, indent: int) -> List[str]:
        prefix = " " * indent
        if isinstance(value, dict):
            if not value:
                return [prefix + "{}"]
            output: List[str] = []
            for key, child in value.items():
                dumped_key = _dump_key(key)
                if isinstance(child, dict):
                    if child:
                        output.append(prefix + dumped_key + ":")
                        output.extend(emit(child, indent + 2))
                    else:
                        output.append(prefix + dumped_key + ": {}")
                elif isinstance(child, list):
                    if child:
                        output.append(prefix + dumped_key + ":")
                        output.extend(emit(child, indent + 2))
                    else:
                        output.append(prefix + dumped_key + ": []")
                else:
                    output.append(prefix + dumped_key + ": " + _dump_scalar(child))
            return output

        if isinstance(value, list):
            if not value:
                return [prefix + "[]"]
            output = []
            for child in value:
                if isinstance(child, (dict, list)):
                    output.append(prefix + "-")
                    output.extend(emit(child, indent + 2))
                else:
                    output.append(prefix + "- " + _dump_scalar(child))
            return output

        return [prefix + _dump_scalar(value)]

    return "\n".join(emit(data, 0))


def dump_yaml_documents(documents: Sequence[Dict[str, Any]], header: Optional[str] = None) -> str:
    if not documents:
        return ""
    body = "\n---\n".join(dump_yaml(document) for document in documents)
    if header:
        return "# " + header.replace("\n", " ") + "\n" + body
    return body


# ---------------------------------------------------------------------------
# Contract validation and extraction helpers
# ---------------------------------------------------------------------------


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def _require_mapping(value: Any, path: str, errors: List[str]) -> Optional[Dict[str, Any]]:
    if not isinstance(value, dict):
        errors.append("{0} must be a mapping/object".format(path))
        return None
    return value


def _require_list(value: Any, path: str, errors: List[str], non_empty: bool = True) -> Optional[List[Any]]:
    if not isinstance(value, list):
        errors.append("{0} must be a list".format(path))
        return None
    if non_empty and not value:
        errors.append("{0} must not be empty".format(path))
    return value


def _require_string(value: Any, path: str, errors: List[str], non_empty: bool = True) -> None:
    if not isinstance(value, str):
        errors.append("{0} must be a string".format(path))
    elif non_empty and not value.strip():
        errors.append("{0} must not be empty".format(path))


def _require_number(
    value: Any,
    path: str,
    errors: List[str],
    minimum: Optional[float] = None,
    maximum: Optional[float] = None,
    strict_minimum: bool = False,
) -> None:
    if not _is_number(value):
        errors.append("{0} must be a finite number".format(path))
        return
    numeric = float(value)
    if minimum is not None:
        if strict_minimum and numeric <= minimum:
            errors.append("{0} must be greater than {1}".format(path, minimum))
        elif not strict_minimum and numeric < minimum:
            errors.append("{0} must be at least {1}".format(path, minimum))
    if maximum is not None and numeric > maximum:
        errors.append("{0} must be at most {1}".format(path, maximum))


def _validate_string_list(value: Any, path: str, errors: List[str], non_empty: bool = True) -> None:
    items = _require_list(value, path, errors, non_empty=non_empty)
    if items is None:
        return
    for index, item in enumerate(items):
        _require_string(item, "{0}[{1}]".format(path, index), errors)


def _validate_concept(data: Dict[str, Any], errors: List[str]) -> None:
    _require_string(data.get("high_concept"), "high_concept", errors)
    _validate_string_list(data.get("player_experience_goals"), "player_experience_goals", errors)
    formal = _require_mapping(data.get("formal_elements"), "formal_elements", errors)
    if formal is not None:
        _require_string(formal.get("players"), "formal_elements.players", errors)
        _require_string(formal.get("primary_objective"), "formal_elements.primary_objective", errors)
        for key in ("core_rules", "resources", "conflict_sources"):
            _validate_string_list(formal.get(key), "formal_elements." + key, errors)
    _validate_string_list(data.get("hypotheses_to_test"), "hypotheses_to_test", errors)


def _validate_toy(data: Dict[str, Any], version: str, errors: List[str]) -> None:
    _require_string(data.get("toy_verb"), "toy_verb", errors)
    matrix = _require_mapping(data.get("multi_solution_matrix"), "multi_solution_matrix", errors)
    if matrix is not None:
        for key in ("movement", "combat", "puzzle"):
            _require_string(matrix.get(key), "multi_solution_matrix." + key, errors)

    kp = _require_mapping(data.get("kinematics_parameters"), "kinematics_parameters", errors)
    if kp is None:
        return

    if version == "1.0":
        for key in ("jump_height", "time_to_apex", "fall_multiplier"):
            _require_number(kp.get(key), "kinematics_parameters." + key, errors, 0.0, strict_minimum=True)
        for key in ("coyote_time_ms", "input_buffer_ms"):
            if key in kp:
                _require_number(kp.get(key), "kinematics_parameters." + key, errors, 0.0)
        return

    horizontal = _require_mapping(kp.get("horizontal"), "kinematics_parameters.horizontal", errors)
    vertical = _require_mapping(kp.get("vertical"), "kinematics_parameters.vertical", errors)
    grace = _require_mapping(kp.get("grace_and_juice"), "kinematics_parameters.grace_and_juice", errors)
    if horizontal is not None:
        for key in ("max_speed_mps", "acceleration_mps2", "skid_deceleration_mps2"):
            _require_number(horizontal.get(key), "kinematics_parameters.horizontal." + key, errors, 0.0, strict_minimum=True)
        _require_number(horizontal.get("air_control_factor"), "kinematics_parameters.horizontal.air_control_factor", errors, 0.0, 1.0)
    if vertical is not None:
        for key in (
            "jump_height_m",
            "time_to_apex_s",
            "fall_multiplier",
            "jump_velocity_mps",
            "gravity_up_mps2",
            "gravity_down_mps2",
            "total_air_time_s",
        ):
            _require_number(vertical.get(key), "kinematics_parameters.vertical." + key, errors, 0.0, strict_minimum=True)
    if grace is not None:
        for key in ("coyote_time_ms", "input_buffer_ms", "hitstop_light_frames", "hitstop_heavy_frames"):
            _require_number(grace.get(key), "kinematics_parameters.grace_and_juice." + key, errors, 0.0)


def _validate_spatial(data: Dict[str, Any], errors: List[str]) -> None:
    _require_string(data.get("topology_type"), "topology_type", errors)
    metrics = _require_mapping(data.get("metrics_standards"), "metrics_standards", errors)
    if metrics is not None:
        for key in ("player_height", "high_cover", "low_cover", "doorway_width"):
            _require_number(metrics.get(key), "metrics_standards." + key, errors, 0.0, strict_minimum=True)
        if "jump_kinematics" in metrics:
            jump = _require_mapping(metrics.get("jump_kinematics"), "metrics_standards.jump_kinematics", errors)
            if jump is not None:
                for key in ("max_jump_height", "safe_span_m", "max_span_m", "sprint_span_m"):
                    _require_number(jump.get(key), "metrics_standards.jump_kinematics." + key, errors, 0.0, strict_minimum=True)

    arenas = _require_list(data.get("encounter_arenas"), "encounter_arenas", errors)
    if arenas is not None:
        for index, arena_value in enumerate(arenas):
            arena = _require_mapping(arena_value, "encounter_arenas[{0}]".format(index), errors)
            if arena is None:
                continue
            _require_string(arena.get("arena_id"), "encounter_arenas[{0}].arena_id".format(index), errors)
            _require_number(arena.get("tension_score"), "encounter_arenas[{0}].tension_score".format(index), errors, 0.0, 100.0)
            for key in ("flanking_routes", "high_ground_perches"):
                _require_number(arena.get(key), "encounter_arenas[{0}].{1}".format(index, key), errors, 0.0)
            _require_string(arena.get("cooldown_valley_after"), "encounter_arenas[{0}].cooldown_valley_after".format(index), errors)

    pacing = _require_list(data.get("sawtooth_pacing_sequence"), "sawtooth_pacing_sequence", errors)
    if pacing is not None:
        for index, tension in enumerate(pacing):
            _require_number(tension, "sawtooth_pacing_sequence[{0}]".format(index), errors, 0.0, 100.0)


def _validate_audit(data: Dict[str, Any], errors: List[str]) -> None:
    _validate_string_list(data.get("active_lenses"), "active_lenses", errors)
    tetrad = _require_mapping(data.get("elemental_tetrad_balance"), "elemental_tetrad_balance", errors)
    if tetrad is not None:
        for key in ("mechanics", "story", "aesthetics", "technology"):
            _require_string(tetrad.get(key), "elemental_tetrad_balance." + key, errors)
    fixes = _require_mapping(data.get("surgical_fixes"), "surgical_fixes", errors)
    if fixes is not None:
        for key in ("keep", "cut", "tune"):
            _validate_string_list(fixes.get(key), "surgical_fixes." + key, errors)


def validate_payload(data: Dict[str, Any]) -> Dict[str, Any]:
    if not isinstance(data, dict):
        return {"valid": False, "error": "Payload root must be a mapping/object", "errors": ["Payload root must be a mapping/object"]}

    errors: List[str] = []
    payload_type = data.get("payload_type")
    version = data.get("version")
    _require_string(payload_type, "payload_type", errors)
    _require_string(version, "version", errors)

    if isinstance(payload_type, str) and payload_type not in SUPPORTED_VERSIONS:
        errors.append("Unknown payload_type '{0}'".format(payload_type))
    if isinstance(payload_type, str) and payload_type in SUPPORTED_VERSIONS and isinstance(version, str):
        if version not in SUPPORTED_VERSIONS[payload_type]:
            errors.append(
                "Unsupported version '{0}' for {1}; supported versions: {2}".format(
                    version, payload_type, sorted(SUPPORTED_VERSIONS[payload_type])
                )
            )

    if not errors and payload_type == "ConceptAndFormalElements":
        _validate_concept(data, errors)
    elif not errors and payload_type == "ToyAndKinematics":
        _validate_toy(data, str(version), errors)
    elif not errors and payload_type == "SpatialTopologyAndEncounters":
        _validate_spatial(data, errors)
    elif not errors and payload_type == "FullSystemAudit":
        _validate_audit(data, errors)

    if errors:
        return {"valid": False, "error": "; ".join(errors), "errors": errors}
    return {
        "valid": True,
        "payload_type": payload_type,
        "version": version,
        "description": PAYLOAD_DESCRIPTIONS.get(str(payload_type), ""),
        "errors": [],
    }


def validate_payload_documents(documents: Sequence[Dict[str, Any]], require_pipeline_order: bool = False) -> Dict[str, Any]:
    if not documents:
        return {"valid": False, "error": "No payload documents found", "documents": []}

    results = [validate_payload(document) for document in documents]
    errors: List[str] = []
    for index, result in enumerate(results, 1):
        if not result.get("valid"):
            errors.append("Document {0}: {1}".format(index, result.get("error", "invalid payload")))

    if require_pipeline_order:
        actual = [document.get("payload_type") for document in documents]
        if actual != PAYLOAD_ORDER:
            errors.append("Pipeline bundle order must be {0}; received {1}".format(PAYLOAD_ORDER, actual))

    return {
        "valid": not errors,
        "error": "; ".join(errors) if errors else "",
        "documents": results,
    }


def extract_kinematics(payload: Dict[str, Any]) -> Dict[str, Optional[float]]:
    """Extract canonical numeric kinematics from Contract 2 v1.0 or v1.1."""
    kp = payload.get("kinematics_parameters")
    if not isinstance(kp, dict):
        return {}

    vertical = kp.get("vertical") if isinstance(kp.get("vertical"), dict) else kp
    horizontal = kp.get("horizontal") if isinstance(kp.get("horizontal"), dict) else kp

    def first_number(mapping: Dict[str, Any], keys: Iterable[str]) -> Optional[float]:
        for key in keys:
            value = mapping.get(key)
            if _is_number(value):
                return float(value)
        return None

    return {
        "jump_height": first_number(vertical, ("jump_height_m", "jump_height", "height")),
        "time_to_apex": first_number(vertical, ("time_to_apex_s", "time_to_apex", "apex_time")),
        "fall_multiplier": first_number(vertical, ("fall_multiplier",)),
        "jump_velocity": first_number(vertical, ("jump_velocity_mps", "jump_velocity")),
        "gravity_up": first_number(vertical, ("gravity_up_mps2", "gravity_up")),
        "gravity_down": first_number(vertical, ("gravity_down_mps2", "gravity_down")),
        "speed": first_number(horizontal, ("max_speed_mps", "max_speed", "speed")),
        "air_control": first_number(horizontal, ("air_control_factor", "air_control")),
    }


def extract_economy_parameters(payload: Dict[str, Any]) -> Dict[str, float]:
    formal = payload.get("formal_elements")
    if not isinstance(formal, dict):
        return {}
    aliases = {
        "initial": ("initial_wealth", "initial"),
        "source": ("source_rate", "source"),
        "sink": ("sink_rate", "sink"),
        "growth": ("growth_rate", "growth"),
        "dynamic_sink": ("dynamic_sink_rate", "dynamic_sink"),
        "rounds": ("simulation_rounds", "rounds"),
    }
    extracted: Dict[str, float] = {}
    for destination, keys in aliases.items():
        for key in keys:
            value = formal.get(key)
            if _is_number(value):
                extracted[destination] = float(value)
                break
    return extracted
