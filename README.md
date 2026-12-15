# How log Z errors move a mixture of samplers

A small exact calculation on a synthetic 16-mode grid that shows how errors in each member's log Z change the mixture, and how that depends on how much the members' regions overlap.

Inspired by Younis et al., Mixture of GFlowNets (arXiv:2610.17007). This is a small toy illustration on synthetic data. It is not a reproduction of the paper,
it does not use the paper's data, and it says nothing about the paper's own results.

Project page: https://aarushkandukoori.github.io/noisy-mixture-weights-toy-7007/

## Run it

    pip install numpy matplotlib
    python3 src/run_demo.py

It generates its own synthetic data with fixed seeds, runs in under a minute, prints a summary and writes
`results/results.json` and `results/figure.png`. Two runs give identical numbers.

## What it showed (synthetic data, one toy setup)

| result | value |
|---|---|
| Number of members in the mixture | 16 |
| Random error draws averaged | 200 |
| Size of log Z error (standard deviation) | 0.5 |
| Largest distance to target, exact log Z | 3.39e-17 |
| Average distance to target, narrow overlap | 0.1892 |
| Average distance to target, medium overlap | 0.1239 |
| Average distance to target, wide overlap | 0.0564 |
| Modes covered per member, narrow overlap | 1.01 |
| Modes covered per member, medium overlap | 3.36 |
| Modes covered per member, wide overlap | 9.09 |
| Mass kept by worst-hit mode, narrow overlap (ratio) | 0.382 |
| Mass kept by worst-hit mode, wide overlap (ratio) | 0.778 |

- With exact log Z values, the mixture matched the target up to rounding in this toy setup (largest distance 3.4e-17).
- With random log Z errors of standard deviation 0.5, the average distance to the target was 0.1892 at the narrowest overlap (width 1) and 0.0564 at width 8.
- The simple formula stayed close to the simulation, with 0.1926 against 0.1892 at width 1 and 0.0549 against 0.0564 at width 8.
- More overlap had a cost, because the average number of modes each member had to cover rose from 1.01 at width 1 to 9.09 at width 8.
- The mode that lost the most in each draw kept an average of 0.382 of its target mass at width 1 and 0.778 at width 8.

## Limits

- This is a toy with 16 modes and 16 members on a synthetic grid. It does not use the paper's data or code.
- Nothing is trained. Every member is assumed to sample its own share perfectly, so this is not a test of the paper's method.
- The log Z errors are random noise with a chosen standard deviation of 0.5, averaged over 200 draws. The run says nothing about how large these errors are in real training.

## Proposal

A one-page proposal for a small follow-up project is in `docs/proposal.pdf`.

## License

MIT. Made by Aarush Kandukoori, Carnegie Mellon University. Contact: akanduko@andrew.cmu.edu
