# Quantum Decision Audit

An inspectable business decision benchmark. Choose investment projects under a budget with mutually incompatible pairs. Every output reports selected items, objective value, cost and constraint violations. The exact enumerator provides a ground truth for small instances.

```bash
python3 audit.py example.json
python3 sensitivity.py example.json --min-budget 0 --max-budget 15
python3 -m unittest discover -s tests
```

The QUBO uses one binary variable per item plus binary slack bits for unused budget. Its energy is `-value + penalty * (cost + slack - budget)^2 + penalty * conflicting_pairs`. The chosen penalty is one greater than the sum of all item values, sufficient for the supplied nonnegative integer data. `solve_qubo` enumerates bitstrings on a conventional CPU; it is a verification baseline, not a run on quantum hardware.

The budget sweep shows how spending more changes the selected projects and objective; it is useful for discussing the marginal value of additional funding. Next milestone: compare exact, greedy and genuinely equivalent QUBO models on seeded synthetic instances; report feasible objective, failure rate, encoding size and runtime. No quantum advantage is asserted.

Collaboration: Athulya can design procurement scenarios and a plain-language decision report; Athul can implement and verify the QUBO encoding. Credit actual contributions.

License: MIT (see LICENSE).
