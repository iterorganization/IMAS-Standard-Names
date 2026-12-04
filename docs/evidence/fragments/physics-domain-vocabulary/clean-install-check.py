import importlib.metadata as md
import sys

print("python:", sys.executable)

try:
    ver = md.version("imas-standard-names")
except Exception as exc:
    print("resolved version: UNRESOLVED", type(exc).__name__, exc)
    raise SystemExit(2) from exc
print("resolved version:", ver)

import imas_standard_names as pkg  # noqa: E402

print("imported from:", pkg.__file__)
print(
    "path outside any checkout:", not pkg.__file__.startswith("/home/ITER/mcintos/Code")
)

from imas_standard_names import parse  # noqa: E402

try:
    from imas_standard_names.grammar.tag_types import PhysicsDomain
except Exception:
    from imas_standard_names import PhysicsDomain

values = [d.value for d in PhysicsDomain]
print("physics_domain count:", len(values))
for value in values:
    print("  domain:", value)

NAMES = [
    "pressure_at_effective_plasma_boundary",
    "safety_factor_at_safety_factor_minimum_position",
    "flux_expansion_factor_at_limiter",
    "toroidal_flux_expansion_factor_of_divertor_target",
    "poloidal_flux_expansion_factor_of_divertor_target",
    "beryllium_ion_density",
    "deuterium_neutral_density",
]
for name in NAMES:
    try:
        parse(name, strict=True)
        print("PARSE OK  ", name)
    except Exception as exc:
        first = str(exc).splitlines()[0][:160] if str(exc) else ""
        print("PARSE FAIL", name, "|", type(exc).__name__, "|", first)
