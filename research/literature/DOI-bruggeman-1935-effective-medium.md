# Effective-medium constants of heterogeneous substances (Bruggeman 1935)

- **Citation:** Bruggeman DAG. "Berechnung verschiedener physikalischer Konstanten von heterogenen Substanzen. I." *Annalen der Physik*, 1935. DOI: 10.1002/andp.19354160705.
- **Verification:** `python scripts/research.py doi 10.1002/andp.19354160705` (verified 2026-12-09).
- **Evidence:** Derives effective permittivity and conductivity of mixtures of isotropic substances (effective-medium theory).
- **Relevance and limit:** For non-conducting spheres in a conducting host, effective-medium theory gives a conductivity factor of (1 - air fraction)^1.5; VasceraTwin uses 1.5 as the default lung mixing exponent and sweeps 1.0-2.0 because lung air spaces are not isolated spheres.
