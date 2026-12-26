**English** | [Português](../pt-BR/adr/0008-small-toolbox.md)

# 0008: NumPy and SciPy, a static page, no server

**Status:** accepted on 26 December 2026 | **Architect:** Sophie Pyxis

## Context

The project must run on any computer with one command, and its method must be readable.

## Decision

- **NumPy** for arrays and reproducible chance. **SciPy** for the normal distribution, the chi-square test and one root finder.
- The report is text in the terminal. The figures and the simulator are one HTML file that opens without a server.
- The simulator computes closed formulas in JavaScript. A test sends 64 sets of premises to both languages and compares the answers.

## Options refused

- **pandas:** version 1 used it for one table with three columns. Arrays do the same with one dependency less.
- **The bootstrap:** version 1 used it for a difference of means. The formula gives the same interval at once, which matters when an experiment is repeated 1,000 times.
- **A library for group sequential tests:** would hide the one idea that this repository teaches. The limits are compared with published values instead.
- **A web server or notebook:** neither answers a question that the page leaves open.

## Consequences

- The sequential module is ours, so its proof is ours too: published tables and simulation.
- Without `node` the test of the simulator is skipped, with a message.

## When to change

When several teams run tests at the same time. They need a shared service for plans, assignment and results, not a repository.
