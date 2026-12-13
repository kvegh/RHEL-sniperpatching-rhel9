# RHEL sniper patching (rhel9): quick guide

Working inventory-reader correction: **1.1.2**, paired with private
**0.23.1** and AutoDeploy's standard Git inventory. Native core 2.20.10
reader checks passed; this does not establish a new deployed application test.
See [reader compatibility](README.md#autodeploy-standard-inventory-reader--2026-12-12-1749-cet-source-preparation).

Version 1.1.2. Full guide: [README.md](README.md). Visualization:
<https://kvegh.github.io/RHEL-sniperpatching-rhel9/>.

**What:** AAP + Satellite patch one CVE or advisory: minor content view version with
the fix to Test, patch and check Test, promote to Prod, patch and check Prod. Later a
routine update moves the erratum date cutoff.

**Where:** a Satellite and two RHEL 9.4 GA clients (Test, Prod) on the test
hypervisor, created by the AutoDeploy use case deployer with the shared role `rhel_vm`
(Satellite updated at creation, clients stay at 9.4 GA). A built Satellite (final
snapshot) is never changed by a deployment; only "Destroy VMs" removes it.

**Deploy:**
1. Deployer catalog entry "RHEL sniper patching" (VMs + AAP objects).
2. Workflow "RHEL sniper patching rhel9 - Deploy and test": builds the Satellite,
   runs the demo once timed, reverts to the demo-ready snapshot.

**Demo:** "Create minor update" (CVE) -> "Patch host" Test -> "Check patch" Test ->
"Promote to Prod" -> "Patch host" Prod -> "Check patch" Prod -> "Publish cutoff
update" -> full "Patch host"/"Check patch" -> "Revert to final snapshot".

**Configuration:** private repository only; this repository has code, no values.

**Recorded verification:** the first live build and 17-step test passed on
2026-12-07, followed by nine chronological cycles covering all ten catalog CVEs
(109 successful jobs). On 2026-12-09, **Workflow 131 — RHEL sniper patching rhel9 -
Deploy and test** passed all 18 nodes after the shared-role integration and reverted
to the final snapshot. The demo VMs were then deliberately powered off.
See [evidence and owning-source references](README.md#continuation-and-evidence).

**Continuation limits:** current availability and identities were not checked by
the documentation review. Fresh-agent recreation is unverified; the general
after-rewrite review remains deferred, with findings in [TODO.md](TODO.md).
The later generic Shutdown/Retire VMs migration is local, unpublished and lacks
established acceptance here. The steps above describe published 1.1.0; reconcile
both public and private migration changes before adopting the later path.
Documentation does not grant deployment, cleanup or test authority.

**Workshop version:** [RHEL 7.9 implementation](https://github.com/kvegh/RHEL-sniperpatching-rhel7)
has its own setup and four recorded successful cycles; its README distinguishes
that historical evidence from current workshop availability and remaining limits.
