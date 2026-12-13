# RHEL sniper patching (rhel9)

Source version **1.2.0** (authoritative [`VERSION`](VERSION)) adds deployment-only
removal receipts and exact shared VM consumer evidence. This is the coordinated
source delivery from 1.1.2. Implementation `eab39f52b40e87cfdd3de4c2d04a19146ceaea5c` was independently
verified on remote main; live deployment and cleanup remain unverified.

The coordinated **Remove UseCase from AAP** workflow plans first, cleans up
tracked infrastructure, removes AAP content, reverses AAP configuration, then
verifies the result. This repository supplies its infrastructure evidence and
owning reversal behavior; the private CaC and CoP path manage AAP objects/settings.
Only the last shared VM consumer may retire a proven deployment-created guest.
That guest is a volatile complete unit, including its later workload data and
snapshots. Pre-existing/reused VMs, separate workload-created resources and shared
backend/base images remain preserved. Unknown provenance or later conflicting
changes block cleanup rather than being guessed away.

## Shared VM consumers across AAP instances

Source verification: **six affected native provider/reference cases passed in
67.396s** on ansible-core **2.20.10** / Python **3.12.15**: new/reused/owned
repeats, provider mismatch, nil identity and a reused runtime-overlay reference
without creation adoption. Two affected post-format creation/collision checks
also passed in **29.586s** on the same runtime.
Selected reused Satellite/client references remain separate from creation proof.
Their observed current file-backed storage can be referenced without claiming
that this installation created it; `created_vms` remains restricted to verified
deployment creation facts.
These are isolated source fixtures, not a live provider/guest read or a deployed
removal test. Commits and fresh remote publication remain part of the
coordinated delivery. General shared-object versioning stays deferred.

The user approved one shared, whole-file Vault-encrypted VM consumer registry in
private AutoDeploy CaC, alongside its per-AAP records. Consumers are exact
AAP-instance/project pairs. A deployment-created VM is retired only after its
last consumer releases it; its original creation evidence remains provenance,
not per-project ownership. Reused/pre-existing VMs do not become deployment-created
when another use case references them.

This owning deployment emits the actual libvirt provider UUID from the
capabilities host UUID and the exact domain UUID for every selected created or
reused guest. Provider aliases, IP addresses, names and credential fields are not
provider identity. References do not authorize unknown guest bootstrap or replace
creation/file/NIC/NVRAM evidence. Existing mutation guards, protected inputs and
shared backend/base-image preservation remain in force.

The existing native libvirt collection does not expose host capabilities UUID;
a bounded read-only `virsh capabilities` supplies that missing observation. No
new helper, dependency, service, CMDB or credential source is selected. The
approved decision was recorded before producer changes. Publication and live
acceptance remain separate outcomes.

## Deployment-only removal receipts — source implementation

The approved removal boundary covers only VMs actually created by the
AutoDeploy **Deploy UseCase** infrastructure step. A reused Satellite and other
pre-existing VMs remain untouched. The receipt records VM creation rather than
later Satellite installation or patching operations. A proven deployment-created
VM can nevertheless retire as a whole volatile unit, including its later data
and snapshots, after the last consumer releases it.
Shared base images and the existing libvirt network remain shared prerequisites.

The existing infrastructure runner supplies `usecase_infra_receipt_file` and
`usecase_infra_previous_receipt_file` as distinct protected temporary JSON paths.
Without those paths, the existing manual deployment route remains available.
Tracked deployment writes an incomplete receipt before infrastructure changes,
rejects candidate disk/DHCP collisions in live and persistent network state,
and records only the shared role's actual creation facts after native UUID,
disk and NIC readback. Guest setup and the manifest copy must finish before the
receipt becomes complete. A failed later step retains verified partial records.

Repeated deployment preserves cumulative created-VM identities and the earliest
baseline. It verifies retained UUID/disk/NIC identities before creating anything
else. Missing previously recorded guests, changed selections, incomplete prior
receipts or unknown provenance require explicit reconciliation. No existing guest
is adopted merely because its name matches configuration. Shared base-image
files are read-only inputs; the existing network is retained, with only proven
new guest DHCP reservations belonging to the creation receipt.

The supported creation shape is one file-backed disk and one libvirt network
NIC. Unverified NVRAM, TPM, filesystem/passthrough devices or additional disk/NIC
effects keep the receipt incomplete and block automated removal. If such a shape
is discovered after creation, the attempt remains recorded for reconciliation;
the code does not invent ownership of unverified resources. The old project
destroy job is not the deployment-only removal implementation.

The user approved treating a deployment-created VM as one retirement unit:
its later workload data and snapshots are volatile and can be retired with it.
Preexisting VMs and separate VMs created by later workload jobs remain outside
the creation receipt. Generic retirement must still verify the exact VM and its
supported snapshot/storage artifacts. This producer does not establish downstream
storage cleanup or live acceptance by itself.

Run the local receipt fixtures with an existing Ansible 2.20 runtime and PyYAML:

```sh
python3 -m unittest discover -s tests -p test_sniper_lifecycle.py -v
```

These native tests use owned temporary files and fixture boundaries for libvirt
reads/creation. They check reuse, cumulative provenance, disk/DHCP collisions,
UUID/disk/NIC drift, unsupported effects, partial failure and protected output.
Primary file-backed disk checks prevent a different disk type from borrowing
an expected identity from nested backing-file metadata.
They install nothing and contact no live target. Full source syntax additionally
needs the existing shared `rhel_vm` role and declared collections. `virsh`
reads persistent network XML because `community.libvirt.virt_net` has no
inactive-XML parameter; this uses the hypervisor's existing libvirt tooling.
See the [module parameters](https://docs.ansible.com/projects/ansible/latest/collections/community/libvirt/virt_net_module.html)
and [native command reference](https://libvirt.org/manpages/virsh.html#net-dumpxml).
Earlier receipt validation passed the twelve-method suite in 199.206s and two
final disk-type/positive checks in 42.677s on core 2.20.10, covering the then-current
thirteen methods. The current provider/reference additions have the scoped
six-case and post-format results above; a new full-suite result is not claimed.
Earlier full-entrypoint syntax plus current YAML/Python/whitespace checks are
source evidence. No live deployment, retirement or functional acceptance is
established by them.

Receipts establish creation provenance, not absence of other consumers. Sniper
permits the same VM set to be reused from different AAPs on one hypervisor.
The coordinated AutoDeploy removal workflow uses the approved encrypted shared
VM registry to release an exact AAP-instance/project consumer and permit bounded
retirement only for the last consumer of a proven deployment-created guest. This
owning producer supplies the evidence; it does not independently implement the
registry claim/consumer transaction. Unknown legacy usage still blocks unsafe
retirement. A per-instance creation receipt alone never establishes exclusive use.

## AAP labels (1.1.2)

Use `sniper_patching` as the common project label and retain `sniper_rhel9`
for this variant. The owning private companion 0.23.1 declares both labels on
all fifteen job templates and the deployment/test workflow. Inventory label
metadata is maintained in that companion for the AutoDeploy label-association
step; the certified Controller inventory module does not expose labels.
The earlier 1.1.2 label update changed label configuration and documentation only. It does
not launch patching, provisioning or the workflow, and it does not establish
live label acceptance. The RHEL7 workshop keeps its own `sniper_rhel7` label
next to the same common project label.

## AutoDeploy standard inventory reader — 2026-12-12 17:49 CET source preparation

The inventory reader introduced in **1.1.2** reads shared AutoDeploy configuration from the
standard private inventory's `all.vars`, replacing the former CoP inventory
object selector. Use matching private companion **0.23.1** and AutoDeploy's
Git-inventory migration together; the private infra input supplies the relative
path. No copy of shared network/account/key settings is introduced. Existing
secret handling, VM decisions and the separate pending generic lifecycle
integration are preserved.

The actual production include/read tasks passed in the cached AAP EE
(ansible-core 2.20.10, Python 3.12.15) against the full migrated AutoDeploy
inventory and a fixture with an unrelated undefined runtime-only template:
selected values are read without prematurely rendering unrelated templates.
An older local core 2.16 eagerly templates that scenario and is not the selected
runtime. No remote connection, live deployment, new dependency or application
change was part of these source checks. Publication and deployed functional
acceptance remain separate. Existing functional procedures below still apply
after an authorized deployment; historic results do not prove this revision.

Source version **1.2.0** (file [`VERSION`](VERSION)). Quick guide: [TLDR.md](TLDR.md).
Demo visualization: <https://kvegh.github.io/RHEL-sniperpatching-rhel9/> (source in [`demo/`](demo/README.md)).

Full `aap-infra.yml` syntax also passed in the cached target EE with copies of
the already installed local collections and shared AutoDeploy roles. This checks
syntax, not execution against a hypervisor.

## Continuation and evidence

Read this README, [TLDR.md](TLDR.md), [process](docs/process.md),
[known findings](TODO.md) and [decision history](design_decisions_history.md) together.
The private companion supplies deployment configuration and protected operational
context; the RHEL7 project supplies its own public workshop setup. Historical
OLD/NEW directories and earlier handovers describe previous implementations.

This documentation review starts from published source `d8381de` (1.1.0) and private
configuration `587fce7` (0.21.0). It changes no executable content or release version.
The shared `rhel_vm` integration is published (`35325a3`); older history saying
"not pushed, not run" describes the moment of that entry, not its later outcome.

Later recorded functional evidence: on 2026-12-09, the use-case import passed,
then **Workflow 131 — RHEL sniper patching rhel9 - Deploy and test** passed all
18 nodes, 02:27–03:24 CET, including the final snapshot revert. This extends the
December 7 evidence below to a later full-platform rebuild using the shared VM
role. Source: [AutoDeploy history, full rebuild](https://github.com/kvegh/aap-autodeploy-configascode/blob/66c660ca4edb01c0d63b31989771ebae604e14c2/design_decisions_history.md#L428).
The demo VMs were subsequently powered off to free resources. This is historical
evidence; current availability and identities need fresh verification within an
authorized operational scope. It establishes neither formal review acceptance
nor acceptance of subsequent changes.

On 2026-12-10, the homepage owner repaired links after the repository/Pages rename;
five deployed HTTP check groups and 17 walkthrough interaction checks passed.
See [homepage repair evidence](https://github.com/kvegh/kvegh.github.io/blob/a58a0e1caba58b5a94d99ebf56a5f1080e75b5d2/design_decisions_history.md#L286).
That repair did not change this walkthrough. Strict deployed/source comparison
still differed on three repository links in HTML; the separate local model
source-path failure reflects intentionally pinned old implementation excerpts.
Neither observation establishes a new automation defect. Actual browser rendering
remains unverified; the user declined browser installation.

This 1.2.0 receipt/shared-consumer delivery starts from source 1.1.2. An older
unpublished migration draft also used the number 1.2.0 for different changes;
its exact commit below remains the identifier. Reusing the version number does
not publish that draft or establish its generic-job migration acceptance.

A separate local integration commit `8bddfef955efc46f1fb77506a73eee083f7a76aa`
(working version 1.2.0; private companion `7dbeeb95f31922bc31c0493d621338441fc691c7`,
0.22.0) replaces the project destroy job with AutoDeploy's generic retirement.
As checked on 2026-12-11, both are absent from published `main`, and their actual
playbook/configuration changes are absent too. The instructions below describe
published 1.1.0. Before continuing that integration, reconcile both source and
private changes with the shared owner and obtain its actual verification outcome;
do not assume the generic retirement path is accepted from the earlier demo tests.
These unpublished changes are a repository-only recovery gap if the local commits
are lost. This documentation publication does not publish or activate them.

Intended migration to reconcile: use **AutoDeploy - Shutdown VMs** and
**AutoDeploy - Retire VMs**, selecting the RHEL sniper patching use case and its
VMs, instead of the project-owned destroy job. The generic retirement unregisters
a reachable Satellite from Red Hat, then removes VM disks/snapshots, DHCP entries,
AAP inventory hosts and any owned DNS records; it leaves declarative Git CaC
intact for redeployment. The clients remain `register: false` in generic setup.
Affected source entry points are `playbooks/aap-infra.yml`,
`playbooks/satellite-prepare.yml` and removal of `playbooks/vms-destroy.yml`;
private template/catalog alignment must land with them. Preserve the existing
built-Satellite guard and cold snapshots. Shared generic-job availability and
actual lifecycle acceptance are dependencies, not proved by the December 9 demo.
Commit references provide provenance; their unpublished bytes cannot be recovered
from remote main. That historical published checkpoint remains separate from
the current 1.2.0 receipt/shared-consumer delivery.

AutoDeploy owns shared VM creation/setup. Its roles follow `main` without an
independent pin; changes must be coordinated with consumers. Setup applies only
to VMs created in that run. Preserve the RHEL 9.4 demo-client exception even when
the general image advances. See [shared-role decisions](https://github.com/kvegh/aap-autodeploy-configascode/blob/66c660ca4edb01c0d63b31989771ebae604e14c2/design_decisions_history.md#L622)
and the later implementation/test entries in that history.

The recovery baseline is owning Git repositories plus established protected
inputs, not restored conversations, a task-database export or a new shared Dolt
service. Beads remains the live tracker. Documentation does not transfer past
execution approvals or prove a fresh-agent recreation; that remains unverified.

## Purpose

Ansible Automation Platform (AAP) and Red Hat Satellite patch one security fix
("sniper" patch) instead of a full update: a CVE or advisory ID goes in, a minor
content view version with exactly the fixing advisories goes to Test, the Test
client is patched and checked, the tested version is promoted to Prod, Prod is
patched and checked. A later routine update moves the content view's erratum date
cutoff and updates everything up to that date.

## Topology

Three VMs on the test hypervisor, built by the AutoDeploy use case deployer's infra
node ([`playbooks/aap-infra.yml`](playbooks/aap-infra.yml)) on the internal network
with the shared AutoDeploy role `rhel_vm` (the deployer puts its `playbooks/roles`
into `ANSIBLE_ROLES_PATH`; a manual run needs the same), each with a DHCP reservation:
- Satellite (RHEL 9.9 image, registered to Red Hat and fully updated by the role when
  the VM is created; afterwards updated only through `satellite-maintain`);
- Test client and Prod client (RHEL 9.4 GA image, never registered to Red Hat nor
  updated by the role, `register: false`), registered to the Satellite with
  the certified `redhat.rhel_system_roles.rhc` role and the activation key of their
  lifecycle environment.

Content: lifecycle Library -> Test -> Prod, own content view on BaseOS/AppStream 9.4
with the filters "original packages without errata" (include) and an erratum date
cutoff at RHEL 9.4 GA, so both clients start at the GA level. Download policy
`on_demand`: the sync stores metadata, the Satellite fetches each package from the
Red Hat CDN at its first install (the patch job's timing includes it).

## Satellite lifecycle rule

A deployment never changes an existing Satellite (user decision 2026-12-06):
- no Satellite VM: the infra node creates the VMs and the workflow builds it;
- Satellite VM with the final snapshot: reused untouched, only the AAP objects are
  (re)created; "Prepare Satellite host" stops the build;
- Satellite VM without the final snapshot: a build is running or failed, the
  deployment stops with a message;
- the historical project-owned "Destroy VMs" job is a separate manual path.
  Coordinated Remove UseCase uses exact creation evidence and the last-consumer
  registry guard before retiring a deployment-created VM. A reused/pre-existing
  Satellite is preserved; failed or uncertain operations require reconciliation.

One instance per hypervisor: two AAPs deploying this use case share the same VMs.

## Deploy

1. Run the AutoDeploy use case deployer with the catalog entry "RHEL sniper
   patching". It runs the infra playbook from this repository, then creates the AAP
   objects from the private configuration repository.
2. Launch the workflow **"RHEL sniper patching rhel9 - Deploy and test"**. It builds
   the Satellite (hours), runs the automated functional test and leaves the demo-ready
   state.

## Job templates

All named "RHEL sniper patching rhel9 - ...", one playbook each:

| Job template | Playbook | Purpose |
|---|---|---|
| Prepare Satellite host | `satellite-prepare.yml` | Swap; stops on a built Satellite |
| Install Satellite | `satellite-install.yml` | Certified installer role, firewall, subscription manifest |
| Snapshot post-install | `vm-snapshot.yml` | Cold snapshot of all three VMs before the content sync |
| Configure content foundation | `satellite-content.yml` | Enable the RHEL 9.4 repositories, download policy, sync |
| Prepare demo | `demo-prepare.yml` | Lifecycle, content view with the GA cutoff, version 1.0 in Test and Prod, activation keys |
| Register clients | `clients-register.yml` | rhc registration of the Test and Prod client |
| Snapshot final | `vm-snapshot.yml` | Cold snapshot of all three VMs: the demo-ready state |
| Create minor update | `demo-minor-update.yml` | Incremental update with the advisories of the requested IDs, promoted to Test |
| Patch host | `demo-patch.yml` | Patch the Test or Prod client (requested IDs, or full update), timed |
| Check patch | `demo-check.yml` | `dnf updateinfo`: fixes installed, none outstanding, no reboot pending |
| Promote to Prod | `demo-promote.yml` | Promote the version serving Test to Prod |
| Publish cutoff update | `demo-cutoff-update.yml` | Sync, move the erratum cutoff, publish, promote to Test |
| Revert to post-install snapshot | `vm-snapshot.yml` | Revert all three VMs; rerun the build from "Configure content foundation" |
| Revert to final snapshot | `vm-snapshot.yml` | Revert all three VMs to the demo-ready state |
| Destroy VMs | `vms-destroy.yml` | Unregister the Satellite, destroy the three VMs with snapshots and disks |

Survey inputs: CVE and/or advisory IDs (`sniper_patch_id`, any separators; empty in
"Patch host" and "Check patch" means full update / all catalog CVEs), the lifecycle
environment (`test` or `prod`), the cutoff date of the routine update.

## Demo flow

Start from the demo-ready state (both clients at RHEL 9.4 GA):
1. "Create minor update" with a CVE of the catalog (for example CVE-2024-2961, glibc).
2. "Patch host" Test with the same ID, then "Check patch" Test.
3. "Promote to Prod", "Patch host" Prod, "Check patch" Prod.
4. Routine update: "Publish cutoff update" with a later date, "Patch host" Test
   without IDs, "Check patch" Test without IDs; then promote and patch Prod.
5. "Revert to final snapshot" for the next audience.

The [process diagram](docs/process.md) shows the same sequence.

## Snapshots, revert and destroy

Both snapshots are cold (VM shut down) internal libvirt snapshots of all three VMs,
so a revert always gives a consistent set:
- post-install: Satellite installed, before the content sync (clients unregistered);
  reverting to it and rerunning the build from "Configure content foundation" is much
  faster than a new VM;
- final: build complete, the demo-ready state; its presence marks a built Satellite.

"Destroy VMs" removes the VMs with their snapshots and disks, keeps the base images
and the reservations; the next deployment recreates the VMs.

## Automated functional test

The workflow's test part runs the demo once through after the final snapshot, every
job showing its duration and the patch jobs dnf's download summary:
minor update for the first catalog CVE to Test -> patch and check Test -> promote ->
patch and check Prod -> cutoff update (survey default date) to Test -> full patch of
Test -> check of Test against the whole catalog -> revert to the final snapshot.

Expected: every node succeeds; the checks report the fixing advisories installed,
none outstanding, no reboot pending; the run ends in the demo-ready state. A failed
node stops the workflow and leaves the state for diagnosis.

## Configuration

All values (names, sizes, dates, repositories, the 10-CVE catalog, the manifest,
credentials) live in the private configuration repository read by the deployer:
`aap-infra/` for the infra playbook, `aap-content/` for the AAP objects (CoP
filetree), `env_variables.yml` for vaulted values. Values shared with other use
cases (activation key, automation account and its SSH key, internal network) come
from the AutoDeploy private repository. The playbooks carry no defaults for
configuration values. This repository holds no hostnames, addresses or secrets.

## Runtime and collections

AAP 2.7 standard execution environment; no own execution environments. The project's
[`collections/requirements.yml`](collections/requirements.yml) is installed by the
project sync from the target AAP's automation hub: `redhat.satellite`,
`redhat.satellite_operations`, `redhat.rhel_system_roles` (certified),
`community.libvirt`, `community.general` (no certified content for these modules).

## Raw steps and gaps

Steps without a module, each commented in the playbook:
- `virsh snapshot-create-as` / `snapshot-revert`: `community.libvirt` has no snapshot module;
- `virsh destroy` / `undefine --remove-all-storage` (destroy); the VM creation steps
  without a module (`qemu-img resize`, `virt-customize`, `growpart`) are in the shared
  role `rhel_vm` and documented there;
- `dnf upgrade-minimal --cve/--advisory`, `dnf updateinfo`, `dnf needs-restarting --reboothint`:
  `ansible.builtin.dnf` filters by type, not by ID, and reports neither downloads nor
  pending reboots;
- swap file (`fallocate`, `mkswap`, `swapon`);
- incremental content view update through the Katello API (`uri`): no module in
  `redhat.satellite` 6.0.0;
- the Satellite CA is read at run time from the Satellite's `/pub` over HTTP
  (first-use trust on the internal network).

## Limitations and untested

- Tested: first live build and the automated test passed on 2026-12-07 (workflow
  "RHEL sniper patching rhel9 - Deploy and test", all 17 steps; build about 37 min,
  test cycle about 21 min). Measured with `on_demand`: targeted CVE patch about 20 s
  (2 s of it download), full cutoff update about 4 min (20 s download).
- Tested: all 10 catalog CVEs in 9 chronological cycles with interim cutoffs on 2026-12-07
  (109 jobs, all successful, 19-29 min per cycle); details in the decision history.
- Tested on one test hypervisor only; a rebuild after "Revert to post-install
  snapshot" is affected by open review finding 1.
- Open review findings: [TODO.md](TODO.md).
- The demo visualization in `demo/` is unchanged and still maps its code excerpts to
  the previous implementation at a pinned commit.

## Related

- [TODO.md](TODO.md) - open review findings and deferred advisory-refresh scope.
- [design_decisions_history.md](design_decisions_history.md) - decisions and commits.
- [kvegh/RHEL-sniperpatching-rhel7](https://github.com/kvegh/RHEL-sniperpatching-rhel7) -
  the implemented workshop version (RHEL 7.9 clients on a provided Satellite);
  its own README records setup, four tested cycles and remaining limits.
  `playbooks/old/` here is historical reference code.
