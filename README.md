# qsec-tco

Total cost of ownership for protecting network links against quantum attacks: quantum key distribution (QKD), post-quantum cryptography (PQC), or both.

The decision is often argued on physics. Budgets are decided by structure: how many trusted nodes a long link needs, whether you own the fibre, how often devices are replaced, and the fact that QKD still needs classical authentication. qsec-tco puts every link through the same model and reports net present value for each option.

```
qsec-tco examples/scenario.json
qsec-tco scenario.json --years 15 --discount 0.06 --json
```

The scenario lists links (distance, required key rate, owned or leased fibre) and the cost inputs for each option: device pairs, trusted nodes and their running costs, fibre lease, maintenance, power, replacement cycle, authentication, PQC endpoints, licences, engineering hours and re-migration for crypto agility. QKD links are split into spans at the maximum span length, and a simple loss model checks whether each span meets the required key rate.

**The example costs are placeholders.** Replace every figure with your own quotes.

## Install

```bash
pip install "git+https://github.com/devsoniclk/qsec-tco.git"
```

## Context

The UK NCSC and the US NSA recommend PQC over QKD for most uses, citing cost, infrastructure and authentication. Some sectors still deploy QKD for specific links. This tool does not take a side: it makes the cost structure explicit so the comparison is fair.

## Related work

Papers compare QKD and PQC qualitatively (for example Aquina et al., EPJ Quantum Technology, 2025). We found no open source TCO calculator.

MIT licensed. No dependencies.
