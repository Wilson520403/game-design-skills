#!/usr/bin/env python3
"""Thin installed-skill launcher for the suite-level game_design_suite.py."""

from __future__ import annotations

import importlib.util
import os
import sys
from types import ModuleType


def _load_suite_module() -> ModuleType:
    this_file = os.path.abspath(__file__)
    script_dir = os.path.dirname(this_file)
    candidates = [
        os.path.abspath(os.path.join(script_dir, "..", "..")),
        os.path.abspath(os.path.join(script_dir, "..", "..", "..")),
        os.getcwd(),
    ]
    for base in candidates:
        suite_path = os.path.join(base, "game_design_suite.py")
        if os.path.isfile(suite_path) and os.path.abspath(suite_path) != this_file:
            if base not in sys.path:
                sys.path.insert(0, base)
            spec = importlib.util.spec_from_file_location("game_design_suite_root", suite_path)
            if spec is None or spec.loader is None:
                continue
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module
    raise RuntimeError(
        "Unable to locate the suite-level game_design_suite.py. "
        "Install game_design_suite.py and game_design_contracts.py beside the five skill directories."
    )


_SUITE = _load_suite_module()
validate_payload = _SUITE.validate_payload
run_full_pipeline = _SUITE.run_full_pipeline
render_pipeline_markdown_report = _SUITE.render_pipeline_markdown_report
build_parser = _SUITE.build_parser
main = _SUITE.main


if __name__ == "__main__":
    main()
