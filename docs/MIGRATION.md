# Moving from 0.1.0

Keep global CLI flags before the command. Metadata now spans multiple lines.
Reject nonpositive or nonfinite thresholds, out-of-range counts and mixed
fixed/target inputs. Strict preserves higher minimums. The web UI clears
stale output, previews edits and issues secrets only on explicit request.

The local cassandra-home worker uses Pyodide 314.0.8 and fetches __init__.py,
entropy.py and generators.py directly from /localkey/py/localkey/. The build
emits a minimal legacy initializer at that URL. Result.value, entropy_bits
and strength (lemah, cukup, kuat) remain available. Legacy random_password
does not enforce a minimum. The three-file smoke test runs in isolation.

For the new API use py/manifest.json and web/bridge.js. The bridge mounts
chipper_init.py as __init__.py, verifies resources and exposes plan and
generate with mode plus Python request fields. Typed kind codes drive
EN/ID translations. Only successful generation returns value. The standalone
page requires a secure context. The downstream worker is unchanged.

Runtime provenance is the npm pyodide 314.0.8 tarball and SHA-512 integrity
in web/package-lock.json. Run npm ci before staging. Source and license
are available at https://github.com/pyodide/pyodide/tree/314.0.8 .
Check the current downstream worker and the published paths in staging
before cutover. CI records asset bytes and browser startup time.
