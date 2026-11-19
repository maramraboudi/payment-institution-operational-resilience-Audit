# Payment Institution Operational Resilience Audit

Working audit repository for the Hyperswitch payment application and its web Control Center. Application source is pinned as Git submodules; audit materials and evidence live in audit/.

## Contents

- app/hyperswitch — backend, APIs, and Docker Compose stack.
- app/hyperswitch-control-center — browser dashboard source and Playwright visual baselines.
- audit/assessment.md — initial evidence-based security and operational-resilience assessment.
- audit/findings.csv — finding register for report preparation.
- audit/tool-results.md — commands, results, and limits.
- audit/evidence/ — upstream architecture images and explicitly labelled upstream UI screenshots.

## Reproducibility

The submodules are pinned to commits 61bc8776f181a9ab0d72b3226f90f7e3423598dd (Hyperswitch) and 2bd5ac466d44b3f13889fab6a1908458a9476d4e (Control Center). Clone with:

    git clone --recurse-submodules https://github.com/maramraboudi/payment-institution-operational-resilience-Audit.git

On Windows, enable long paths for the clone if checkout reports Filename too long:

    git config --global core.longpaths true
    git submodule update --init --recursive

The upstream standard stack uses Docker Compose and serves the Control Center at http://localhost:9000. See audit/tool-results.md for the observed environment limitation during this review. Do not expose the upstream development Compose stack to an untrusted network; it contains development credentials and host-published service ports.

## Scope note

This repository is an independent, point-in-time review of upstream open-source code. It is not a certification, penetration test, PCI DSS assessment, or proof of production resilience. Review the assessment scope and limitations before relying on it.
