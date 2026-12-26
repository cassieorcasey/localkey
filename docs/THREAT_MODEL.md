# Threat model

Assume the algorithm, wordlist, rules, capitalization policy, separator
and length are public. Only independent random choices contribute entropy.
A statistical smoke test can detect some anomalies. It cannot certify a
random source. Production uses secrets.SystemRandom for phrase/legacy generation and
secrets.randbelow for uniform modern random ranks. Deterministic state and
transition caps bound constraint counting before randomness; a budget failure
never relaxes rules or returns partial output. In Chromium the release
test instruments Web Crypto and checks for calls during generation.

The CLI writes secrets to stdout. OS clipboard history, terminal scrollback,
browser extensions, compromised endpoints, phishing, reuse and service
breaches are outside the model. Clearing the visible value cannot guarantee
erasure from memory or a clipboard. No history, sync, logging or analytics
is required by the application.

The browser initially loads same-origin assets. Verify npm lock integrity
during staging, then size and SHA-256 in the manifest. These checks detect
drift. A compromised origin may replace both code and manifest. Runtime
modules and WASM are fetched by the loader after preflight, so the origin
must also serve stable bytes throughout startup. CSP and secure-context
behavior require browser release testing. Offline reload is unsupported.
No new requests should occur during generation. Missing randomness or
invalid resources must stop generation.
