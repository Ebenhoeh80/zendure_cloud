"""Load the client library without importing Home Assistant.

custom_components/zendure_cloud/__init__.py imports Home Assistant, so the library is loaded
directly from its directory under the package name `zendure_client`.
"""

import importlib.util
import pathlib
import sys

_PKG = (
    pathlib.Path(__file__).resolve().parents[1] / "custom_components" / "zendure_cloud" / "client"
)

if "zendure_client" not in sys.modules:
    _spec = importlib.util.spec_from_file_location(
        "zendure_client", _PKG / "__init__.py", submodule_search_locations=[str(_PKG)]
    )
    _module = importlib.util.module_from_spec(_spec)
    sys.modules["zendure_client"] = _module
    _spec.loader.exec_module(_module)
