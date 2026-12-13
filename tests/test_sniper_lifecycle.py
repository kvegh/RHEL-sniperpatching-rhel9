"""Native receipt fixtures; only libvirt reads and VM creation are boundaries.

Production YAML performs real stat, JSON I/O, guard and receipt operations in
owned temporary directories. No live guest, subscription or hypervisor is used.
"""

import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
TASKS = ROOT / "playbooks/tasks"
PROVIDER_UUID = "99999999-1111-4222-8333-444444444444"
CANARY = "sniper-protected-receipt-canary-872fa1"


class SniperLifecycleTests(unittest.TestCase):
    def run_fixture(self, *, retained=(), prior_owned=(), bad_prior=None,
                    orphan_disk=False, collision=None, domain_change=None,
                    missing_dhcp=False, fail_setup=False, actual_created=None,
                    changed_vm="satellite", provider_uuid=PROVIDER_UUID):
        runner = shutil.which("ansible-playbook")
        if not runner:
            self.skipTest("Existing ansible-playbook is required")
        with tempfile.TemporaryDirectory(prefix="sniper-receipt-") as temporary:
            directory = Path(temporary)
            disks = directory / "disks"
            disks.mkdir()
            vms = [{"name": name, "ip": f"192.0.2.{10 + index}",
                    "mac": f"52:54:00:00:00:{index + 1:02x}"}
                   for index, name in enumerate(("satellite", "test_client", "prod_client"))]
            uuids = {vm["name"]: f"00000000-0000-4000-8000-{index + 1:012x}"
                     for index, vm in enumerate(vms)}
            created = [vm["name"] for vm in vms if vm["name"] not in retained]
            if actual_created is not None:
                created = actual_created

            def dhcp(selected):
                return "<network><name>fixture</name><ip><dhcp>" + "".join(
                    f'<host mac="{vm["mac"]}" name="{vm["name"]}" ip="{vm["ip"]}"/>'
                    for vm in selected) + "</dhcp></ip></network>"

            before = dhcp([vm for vm in vms if vm["name"] in retained])
            inactive = before
            if collision:
                attributes = {"name": "unrelated", "ip": "192.0.2.99", "mac": "52:54:00:00:00:99"}
                attributes[collision] = vms[0][collision]
                inactive = dhcp([attributes])
            after = dhcp(vms[1:] if missing_dhcp else vms)
            domains = {}
            for vm in vms:
                disk = str(disks / (vm["name"] + ".qcow2"))
                domains[vm["name"]] = (
                    f'<domain><name>{vm["name"]}</name><uuid>{uuids[vm["name"]]}</uuid><devices>'
                    f'<disk type="file" device="disk"><source file="{disk}"/></disk>'
                    f'<interface type="network"><mac address="{vm["mac"]}"/>'
                    '<source network="fixture"/></interface></devices></domain>')
                if vm["name"] in retained:
                    Path(disk).write_text("owned fixture disk")
            if domain_change:
                domains[changed_vm] = domain_change(domains[changed_vm])
            if orphan_disk:
                (disks / "satellite.qcow2").write_text("preexisting unrelated disk")
            prior = {}
            if prior_owned:
                prior = {"schema_version": 1, "producer": "sniper_rhel9",
                    "instance_key": "fixture_aap", "project_label": "sniper_patching", "provider_uuid": PROVIDER_UUID,
                    "complete": True, "effects_complete": True, "external_effects": [], "hooks": {},
                    "deployment_baseline": {"preexisting_vms": [CANARY]},
                    "created_vms": [{"created_by_deploy_usecase": True, "provider_uuid": PROVIDER_UUID, "name": vm["name"],
                        "os": "rhel", "ip": vm["ip"], "uuid": uuids[vm["name"]],
                        "disks": [str(disks / (vm["name"] + ".qcow2"))],
                        "nics": [{"network": "fixture", "mac": vm["mac"], "ip": vm["ip"]}],
                        "inventory_hosts": []} for vm in vms if vm["name"] in prior_owned]}
            previous = directory / "previous.json"
            output = directory / "receipt.json"
            previous.write_text(json.dumps(prior if bad_prior is None else bad_prior))
            output.write_text("{}")
            previous.chmod(0o600)
            output.chmod(0o600)

            provider = yaml.safe_load((TASKS / "lifecycle-provider.yml").read_text())
            for index, task in enumerate(provider):
                if "ansible.builtin.command" in task:
                    provider[index] = {"name": "Fixture actual capabilities read boundary", "ansible.builtin.set_fact": {
                        "sniper_lifecycle_capabilities": {"stdout": "<capabilities><host><uuid>" + provider_uuid + "</uuid></host></capabilities>"}}, "no_log": True}
            provider_file = directory / "provider.yml"
            provider_file.write_text(yaml.safe_dump(provider))
            preflight = yaml.safe_load((TASKS / "lifecycle-preflight.yml").read_text())
            for index, task in enumerate(preflight):
                if task.get("ansible.builtin.include_tasks") == "lifecycle-provider.yml":
                    task["ansible.builtin.include_tasks"] = str(provider_file)
                if "ansible.builtin.command" in task:
                    preflight[index] = {"name": "Fixture native network read boundary",
                        "ansible.builtin.set_fact": {"sniper_lifecycle_before_network": {
                            "results": [{"stdout": before}, {"stdout": inactive}]}}, "no_log": True}
            preflight_file = directory / "preflight.yml"
            preflight_file.write_text(yaml.safe_dump(preflight))
            record = yaml.safe_load((TASKS / "lifecycle-vm-record.yml").read_text())
            for index, task in enumerate(record):
                if "community.libvirt.virt" in task:
                    record[index] = {"name": "Fixture exact native domain read boundary",
                        "ansible.builtin.set_fact": {"sniper_lifecycle_domain": {
                            "get_xml": "{{ fixture_domains[sniper_lifecycle_vm.name] }}"}}, "no_log": True}
            record_file = directory / "record.yml"
            record_file.write_text(yaml.safe_dump(record))
            reference = yaml.safe_load((TASKS / "lifecycle-vm-reference.yml").read_text())
            for index, task in enumerate(reference[0]["block"]):
                if "community.libvirt.virt" in task:
                    reference[0]["block"][index] = {"ansible.builtin.set_fact": {"sniper_reference_domain": {
                        "get_xml": "{{ fixture_domains[sniper_lifecycle_vm.name] }}"}}, "no_log": True}
                elif "ansible.builtin.command" in task:
                    reference[0]["block"][index] = {"ansible.builtin.set_fact": {"sniper_reference_persistent": {
                        "stdout": "{{ fixture_domains[sniper_lifecycle_vm.name] }}"}}, "no_log": True}
            reference_file = directory / "reference.yml"
            reference_file.write_text(yaml.safe_dump(reference))
            source = yaml.safe_load((ROOT / "playbooks/aap-infra.yml").read_text())

            def source_task(name, play=1):
                return copy.deepcopy(next(task for task in source[play]["tasks"] if task.get("name") == name))

            retained_assert = source_task("Verify the retained receipts still match selected VM identities")
            retained_read = source_task("Verify exact retained VM identities without adopting preexisting guests")
            retained_read["ansible.builtin.include_tasks"] = str(record_file)
            created_assert = source_task("Require actual creation facts to agree with the guarded absent-domain selection")
            capture = source_task("Record actual deployment-created VM identities before guest setup")
            capture["ansible.builtin.include_tasks"] = str(record_file)
            reuse_references = source_task("Record selected reused VM consumers without adopting creation ownership")
            reuse_references["ansible.builtin.include_tasks"] = str(reference_file)
            all_references = source_task("Record every selected current VM as a consumer reference")
            all_references["ansible.builtin.include_tasks"] = str(reference_file)
            provider_after = source_task("Recheck the physical provider after the shared role completed")
            provider_after["ansible.builtin.include_tasks"] = str(provider_file)
            complete_references = source_task("Require provider references for every selected created or reused VM", -1)
            finalize = source_task("Mark only the fully completed supported deployment receipt complete", -1)
            steps = [{"ansible.builtin.include_tasks": str(TASKS / "lifecycle-init.yml")},
                {"ansible.builtin.set_fact": {"infra": "{{ fixture_infra | combine({'sniper_lifecycle_receipt': sniper_lifecycle_receipt}) }}"}, "no_log": True},
                {"ansible.builtin.include_tasks": str(preflight_file)}, retained_assert,
                {"ansible.builtin.set_fact": {"sniper_lifecycle_after_network": "{{ sniper_lifecycle_before_network }}"}, "no_log": True},
                retained_read, reuse_references, {"ansible.builtin.debug": {"msg": "VM_CREATION_BOUNDARY_REACHED"}},
                {"ansible.builtin.copy": {"content": "fixture new disk", "dest": "{{ fixture_disk_dir }}/{{ item }}.qcow2", "mode": "0600"},
                 "loop": created, "no_log": True},
                {"ansible.builtin.set_fact": {"rhel_vm_created": created,
                    "sniper_lifecycle_after_network": {"results": [{"stdout": after}, {"stdout": after}]}}, "no_log": True},
                provider_after, created_assert, capture, all_references]
            if fail_setup:
                steps += [{"ansible.builtin.fail": {"msg": "Owned fixture setup failure"}}]
            steps += [{"ansible.builtin.add_host": {"name": "hypervisor",
                        "sniper_lifecycle_receipt": "{{ sniper_lifecycle_receipt }}"}, "no_log": True},
                complete_references, finalize, {"ansible.builtin.debug": {"msg": "DEPLOYMENT_RECEIPT_COMPLETE"}}]
            play = directory / "play.yml"
            play.write_text(yaml.safe_dump([{"hosts": "localhost", "connection": "local",
                "gather_facts": False, "any_errors_fatal": True,
                "vars": {"sniper_vms": vms, "usecase_target_aap": "fixture_aap", "usecase_infra_receipt_file": str(output),
                    "usecase_infra_previous_receipt_file": str(previous), "fixture_domains": domains,
                    "fixture_disk_dir": str(disks), "defined_vms": {"list_vms": list(retained)},
                    "fixture_infra": {"sniper_vms": vms, "sniper_infra_vm_dir": str(disks),
                        "sniper_infra_network": "fixture", "usecase_infra_receipt_file": str(output)}},
                "tasks": steps}]))
            environment = dict(os.environ, ANSIBLE_NOCOLOR="1", ANSIBLE_LOCAL_TEMP=str(directory / "local"),
                               ANSIBLE_REMOTE_TEMP=str(directory / "remote"))
            result = subprocess.run([runner, "-i", "localhost,", str(play)],
                env=environment, capture_output=True, text=True, timeout=60)
            text = result.stdout + result.stderr
            self.assertNotIn(CANARY, text)
            return result.returncode, text, json.loads(output.read_text())

    def test_fresh_deployment_records_only_exact_created_vm_identities(self):
        code, output, receipt = self.run_fixture()
        self.assertEqual(code, 0, output)
        self.assertTrue(receipt["complete"])
        self.assertTrue(receipt["effects_complete"])
        self.assertEqual(len(receipt["created_vms"]), 3)
        self.assertEqual(receipt["provider_uuid"], PROVIDER_UUID)
        self.assertEqual(len(receipt["referenced_vms"]), 3)
        self.assertTrue(all(item["provider_uuid"] == PROVIDER_UUID for item in receipt["created_vms"]))
        self.assertEqual(receipt["external_effects"], [])
        self.assertEqual(receipt["hooks"], {})
        for vm in receipt["created_vms"]:
            self.assertTrue(vm["created_by_deploy_usecase"])
            self.assertEqual(len(vm["disks"]), 1)
            self.assertEqual(vm["nics"][0]["network"], "fixture")
            self.assertTrue(vm["baseline"]["domain_absent"])

    def test_preexisting_satellite_is_preserved_and_excluded_from_receipt(self):
        code, output, receipt = self.run_fixture(retained=("satellite",))
        self.assertEqual(code, 0, output)
        self.assertEqual([x["name"] for x in receipt["created_vms"]], ["test_client", "prod_client"])
        self.assertEqual(receipt["deployment_baseline"]["preexisting_vms"], ["satellite"])
        satellite = next(item for item in receipt["referenced_vms"] if item["name"] == "satellite")
        self.assertFalse(satellite["created_by_deploy_usecase"])
        self.assertEqual(satellite["provider_uuid"], PROVIDER_UUID)
        self.assertEqual(len(receipt["referenced_vms"]), 3)

    def test_repeat_preserves_prior_created_uuid_and_earliest_baseline(self):
        code, output, receipt = self.run_fixture(retained=("satellite",), prior_owned=("satellite",))
        self.assertEqual(code, 0, output)
        self.assertEqual(len(receipt["created_vms"]), 3)
        self.assertEqual(receipt["created_vms"][0]["uuid"], "00000000-0000-4000-8000-000000000001")
        self.assertEqual(receipt["deployment_baseline"], {"preexisting_vms": [CANARY]})

    def test_nil_provider_is_rejected_before_creation(self):
        code, output, receipt = self.run_fixture(provider_uuid="00000000-0000-0000-0000-000000000000")
        self.assertNotEqual(code, 0, output)
        self.assertNotIn("VM_CREATION_BOUNDARY_REACHED", output)
        self.assertFalse(receipt["complete"])

    def test_changed_provider_cannot_rebind_prior_created_guests(self):
        code, output, receipt = self.run_fixture(retained=("satellite",), prior_owned=("satellite",),
            provider_uuid="88888888-1111-4222-8333-444444444444")
        self.assertNotEqual(code, 0, output)
        self.assertNotIn("VM_CREATION_BOUNDARY_REACHED", output)
        self.assertFalse(receipt["complete"])

    def test_reused_satellite_reference_records_actual_overlay_without_creation_upgrade(self):
        code, output, receipt = self.run_fixture(retained=("satellite",),
            domain_change=lambda xml: xml.replace("satellite.qcow2", "satellite-runtime-overlay.qcow2"))
        self.assertEqual(code, 0, output)
        satellite = next(item for item in receipt["referenced_vms"] if item["name"] == "satellite")
        self.assertTrue(satellite["disks"][0].endswith("satellite-runtime-overlay.qcow2"))
        self.assertFalse(satellite["created_by_deploy_usecase"])
        self.assertNotIn("satellite", [item["name"] for item in receipt["created_vms"]])

    def test_preexisting_orphan_disk_stops_before_creation(self):
        code, output, receipt = self.run_fixture(orphan_disk=True)
        self.assertNotEqual(code, 0)
        self.assertNotIn("VM_CREATION_BOUNDARY_REACHED", output)
        self.assertFalse(receipt["complete"])

    def test_persistent_dhcp_name_mac_and_ip_collisions_stop_before_creation(self):
        for field in ("name", "mac", "ip"):
            with self.subTest(field=field):
                code, output, receipt = self.run_fixture(collision=field)
                self.assertNotEqual(code, 0)
                self.assertNotIn("VM_CREATION_BOUNDARY_REACHED", output)
                self.assertFalse(receipt["complete"])

    def test_previous_domain_uuid_change_stops_before_creation(self):
        code, output, receipt = self.run_fixture(retained=("satellite",), prior_owned=("satellite",),
            domain_change=lambda xml: xml.replace("000000000001</uuid>", "000000000099</uuid>"))
        self.assertNotEqual(code, 0)
        self.assertNotIn("VM_CREATION_BOUNDARY_REACHED", output)
        self.assertFalse(receipt["complete"])

    def test_unproven_nvram_or_extra_nic_never_becomes_complete(self):
        for extra in ('<nvram>/unverified.fd</nvram>', '<tpm/>', '<interface type="bridge"/>'):
            with self.subTest(extra=extra):
                code, output, receipt = self.run_fixture(domain_change=lambda xml: xml.replace("</devices>", extra + "</devices>"))
                self.assertNotEqual(code, 0)
                self.assertNotIn("DEPLOYMENT_RECEIPT_COMPLETE", output)
                self.assertFalse(receipt["complete"])

    def test_guest_setup_failure_retains_all_captured_receipts_incomplete(self):
        code, output, receipt = self.run_fixture(fail_setup=True)
        self.assertNotEqual(code, 0)
        self.assertFalse(receipt["complete"])
        self.assertFalse(receipt["effects_complete"])
        self.assertEqual(len(receipt["created_vms"]), 3)

    def test_missing_postcreation_dhcp_or_role_fact_race_cannot_claim_completion(self):
        for arguments in ({"missing_dhcp": True}, {"actual_created": ["test_client", "prod_client"]}):
            with self.subTest(arguments=arguments):
                code, output, receipt = self.run_fixture(**arguments)
                self.assertNotEqual(code, 0)
                self.assertFalse(receipt["complete"])
                self.assertNotIn("DEPLOYMENT_RECEIPT_COMPLETE", output)

    def test_unknown_or_incomplete_previous_receipt_requires_reconciliation(self):
        for prior in ({"producer": "unknown"}, {"producer": "sniper_rhel9", "complete": False}):
            with self.subTest(prior=prior):
                code, output, receipt = self.run_fixture(bad_prior=prior)
                self.assertNotEqual(code, 0)
                self.assertNotIn("VM_CREATION_BOUNDARY_REACHED", output)
                self.assertEqual(receipt, {})

    def test_domain_disk_or_nic_drift_cannot_claim_completion(self):
        for change in (lambda xml: xml.replace('file="', 'file="/unrelated'),
                       lambda xml: xml.replace('address="52:54:00:00:00:01"', 'address="52:54:00:00:00:99"')):
            with self.subTest(change=change):
                code, output, receipt = self.run_fixture(domain_change=change)
                self.assertNotEqual(code, 0)
                self.assertFalse(receipt["complete"])
                self.assertNotIn("DEPLOYMENT_RECEIPT_COMPLETE", output)

    def test_later_capture_failure_preserves_earlier_verified_vm_identity(self):
        code, output, receipt = self.run_fixture(changed_vm="test_client",
            domain_change=lambda xml: xml.replace("</devices>", "<tpm/></devices>"))
        self.assertNotEqual(code, 0)
        self.assertFalse(receipt["complete"])
        self.assertEqual([vm["name"] for vm in receipt["created_vms"]], ["satellite"])

    def test_primary_block_disk_cannot_borrow_a_backing_file_identity(self):
        def block_disk(xml):
            return xml.replace('<disk type="file" device="disk"><source file=',
                '<disk type="block" device="disk"><source dev="/dev/fixture"/><backingStore><source file=').replace(
                '</disk>', '</backingStore></disk>')

        code, output, receipt = self.run_fixture(domain_change=block_disk)
        self.assertNotEqual(code, 0)
        self.assertFalse(receipt["complete"])
        self.assertNotIn("DEPLOYMENT_RECEIPT_COMPLETE", output)


if __name__ == "__main__":
    unittest.main()
