# Architecture Overview

Source: `../02_SYSTEM_ARCHITECTURE.md`; figure `PLDP/figures/fig01_overview_core.pdf`.

```
                         ┌──────────────────────────┐
                         │          CLOUD           │  FedAvg over edges, weights N_e / n
                         │   θ(r) = Σ_e (N_e/n) θ_e │  once per cloud round (R = 10)
                         └────────────┬─────────────┘
                     backhaul         │          broadcast θ(r)
              ┌───────────────────────┴───────────────────────┐
     ┌────────┴────────┐                               ┌──────┴──────────┐
     │     EDGE 1      │  FedAvg over its clients,     │     EDGE 2      │
     │ θ_e = Σ n_k/N_e │  τ_e = 5 edge rounds          │                 │
     └──┬─────┬─────┬──┘  per cloud round              └──┬─────┬─────┬──┘
        │     │     │     WLAN uplink: top-20 % + 8-bit    │     │     │
     ┌──┴─┐ ┌─┴──┐ ┌┴───┐                               ┌──┴─┐ ┌─┴──┐ ┌┴───┐
     │ C1 │ │ C2 │ │ C3 │  clients = specialties /      │ C4 │ │ C5 │ │ …  │
     └────┘ └────┘ └────┘  hospitals / participants      └────┘ └────┘ └────┘
```

Inside a client:

```
records of patient p ─► frozen encoders φ_A, φ_B ─► fusion head (trainable)
                                                      │
              Σ over all records of p ─► clip to C ─► Σ over sampled patients
                                                      │
                                + N(0, σ_k² C² I) once, ÷ expected batch q_k |P_k|
                                                      │
                                        Adam step ─► Δ ─► top-k ─► 8-bit ─► uplink
```

Client counts: VitalDB 9, WEAR 22, eICU 187. Edges: 2 in all headline runs
(eICU delivery requires ≥ 8).
