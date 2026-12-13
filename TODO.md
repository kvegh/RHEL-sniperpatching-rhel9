# TODO

## Findings of the quick review after the rhel9 rewrite (2026-12-07; 2 done, the others open)

Quick agent review of `playbooks/rhel9/` and its private CaC (code at `2b53e15`): no bug that
breaks the first live run as written. To fix in the after-rewrite review (planned later);
finding 2 is done at integration because the move to `playbooks/` needs it.

1. Bug: `vm-snapshot.yml:34-66` keeps an existing snapshot of the same name, so after a rebuild
   from the post-install snapshot, "Snapshot final" keeps the old final snapshot and a later
   revert returns to the pre-rebuild state. Fix: delete the existing snapshot before creating it.
2. Done at integration (`0f3043b`, private `79fc227`): project URL was `kvegh/RHEL-sniperpatching.git` (worked via redirect), job
   template paths `playbooks/rhel9/...` must follow the move to `playbooks/`.
3. Rule: `demo-minor-update.yml:80-100` carries the Satellite password in `uri` without `no_log`.
4. Rule: `aap-infra.yml:137` uses `virsh list` where `community.libvirt.virt` `list_vms` exists;
   `vms-destroy.yml:35` raw `virsh destroy` without a gap comment.
5. Rule: `demo-minor-update.yml:105` fixed `timeout: 3600` in public code (config value).
6. Simplification: `demo-prepare.yml:79`, `demo-cutoff-update.yml:43` repeat the module default `types`.
7. Simplification: `aap-infra.yml:49-52` checks the deployer version (not needed).
8. Simplification (pre-first-build review suggestion; necessity still to be assessed):
   `demo-prepare.yml:111-116` content overrides
   probably unnecessary; then `community.general` leaves the job templates.
9. Simplification: CVE catalog fields no playbook reads (severity, cvss3, fix_date,
   ga_package_evr, condition, source) in the private inventory; keep if `demo/` needs them.
10. Nit: `aap-infra.yml:9` documents `usecase_target_aap`, which is unused.

11. Rule (2026-12-07 check): gap comment missing at `vms-destroy.yml` (`virsh destroy`), `demo-check.yml`
    (`dnf updateinfo list`) and the snapshot commands in `vm-snapshot.yml`.
12. Content priority (2026-12-07 check): `satellite-prepare.yml:61-76` says no module formats swap;
    `community.general.filesystem` (`fstype: swap`) can, so `mkswap` can become a community module.
13. rhel7 (kvegh/RHEL-sniperpatching-rhel7) copies the rhel9 demo playbooks; findings 3, 5, 6 and 11
    apply there too where the same code was copied. Include rhel7 in the after-rewrite review.

## Demo visualization (kept as is, user decision 2026-12-07)

`demo/` shows code excerpts of the previous implementation at the pinned commit `2fe10cd`; its
source-existence test fails locally (1 of 36). Revisit only if the page should show the new code.

## rhel7

Done 2026-12-07: `kvegh/RHEL-sniperpatching-rhel7` 0.0.1, derived from this repository's demo
playbooks at `394de33`, setup playbook for the workshop AAP; setup, preparation and four demo
cycles passed in a workshop (see its `design_decisions_history.md`). Open: check on a fresh
workshop that host and object names are identical; then `playbooks/old/` can go.

## Historical future direction requiring reconciliation

On 2026-11-09, the user requested a future refresh with current 2026 security
advisories (PHP, kernel and SSH as examples). The December rewrite later selected
the historical RHEL 9.4 baseline and catalog deliberately. No explicit withdrawal
or reaffirmation of the earlier idea after that choice was found. Keep it as
future discussion context, not an active requirement or a claim that the current
catalog is defective. Before adopting it, resolve the intended release/baseline,
repository entitlement and host applicability with the user. Source: the direct
November 9 request in the Security RHEL Patching conversation and its existing
backlog record `bead-wd-v2w7`; live status remains in Beads.

**Deferred advisory refresh — agent-estimated necessity 7/10, reviewed
2026-12-13 CET.** The goal is a current security-demo advisory set, subject to
reconciling that earlier request with the deliberately historical scenario.
The repository retains this future work independently of the original tracker;
this transfer does not start research, patching or provisioning.

- Before implementation, agree the intended release/baseline, repositories,
  entitlement and affected host scope. Keep the existing accepted catalog until
  a replacement is selected; do not extend the RHEL7 workshop runtime or targets
  from this RHEL9 backlog item.
- Research acceptance: record authoritative Red Hat advisory mappings for the
  selected PHP, kernel and OpenSSH examples, applicable package baselines,
  chronological cutoffs and any same-day cutoff limitations. Reject examples
  that the selected release/repositories cannot demonstrate.
- Preserve runtime Satellite CVE resolution and the human Test-to-Prod flow:
  one-advisory targeted patch, then a date-bounded full update. Any selected new
  catalog must have repeatable expectations for affected-before/fixed-after
  checks on both clients. End-to-end execution requires separately confirmed
  targets and operational authority; the backlog transfer grants none.

The general after-rewrite review was explicitly deferred by the user on
2026-12-07. It includes the copied RHEL7 playbooks. The findings above remain
findings against their stated revision until individually checked; later functional
success does not close them or authorize starting a formal review.
