# Full JARVIS roadmap — consolidated V11.0 candidate

| Stage | Scope | State in this source tree |
|---|---|---|
| V10.1 | File/command policy, one-shot approval execution | Included from prior baseline; test locally |
| V10.2 | Approval lifecycle, safer file batches, bounded repairs | Included from prior baseline; test locally |
| V10.3 | Team coordination and recovery foundation | Included from prior baseline; restart acceptance pending |
| V10.4 | Release-readiness gate, source ZIP, hash manifest | Included from prior baseline |
| V10.5 | End-to-end workflow reliability | Unit-level states included; full live workflow tests remain |
| V10.6 | Human approval/control plane | Existing approval API plus project control actions; review UI parity remains |
| V10.7 | Local dev environment integration | Existing paired/allowlisted laptop agent; broad IDE integration remains bounded |
| V10.8 | Voice/iPhone parity | Existing components included; real device and offline voice acceptance pending |
| V10.9 | Release engineering and recovery | Release manifest and SBOM helper included; clean-room builds/license audit/restore drills pending |
| V11.0 | Stable personal release | Candidate source only; not production-verified until acceptance checklist passes |

## Definition of done
The complete goal is met only when the real Windows + Ollama + dashboard + laptop agent + iPhone/voice acceptance matrix passes, with sensitive actions requiring approval, local-only inference confirmed, recovery demonstrated, and no critical security findings.
