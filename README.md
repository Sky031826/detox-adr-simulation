# detox-adr-simulation

Monte Carlo simulation comparing specialist and multi-method architectures for active debris removal.

## Overview

This simulation compares four active debris removal architectures: laser ablation, net capture, ion-beam shepherding and a multi-method architecture (DETOX). The architectures are evaluated under two comparison bases: equal Δv and equal launch mass. Three catalog fractions are considered, with 30 catalogs and 500 simulated missions per catalog for each condition.

## Repository contents

- `monte carlo v1 heterogenous debris.py` — Generates the results presented in Tables 2 and 3.
- `make_figure.py` — Generates Figure 2.
- `detox_dry_mass_sensitivity.csv` — Contains the dry-mass sensitivity results presented in Table 4.

The CSV was generated using a dry-mass sweep variant of the simulation, which is not included in this repository.

## How to run

Run the simulation using:

```bash
python "monte carlo v1 heterogenous debris.py"
```

The simulation requires Python 3 and uses only the standard library, with no external dependencies.

To generate Figure 2:

```bash
python make_figure.py
```

The figure-generation script requires Matplotlib.

## Reproducibility

The simulation does not set a fixed random seed, so numerical results may vary between runs and should be interpreted in the context of the reported variability.
