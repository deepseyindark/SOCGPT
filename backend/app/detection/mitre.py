"""
Static rule -> MITRE ATT&CK technique mapping.

This is fixed reference data tied to the detection rules themselves (not
something users edit), so it lives in code rather than a database table.
Technique IDs/names/tactics verified against attack.mitre.org — several
rules map to a *sub-technique* rather than the parent technique, since
that's what the rule actually detects (e.g. credential_dumping targets
LSASS specifically via Mimikatz's sekurlsa module, which is T1003.001,
not the broader T1003).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class MitreTechnique:
    technique_id: str
    name: str
    tactic: str
    url: str


MITRE_MAPPING: dict[str, MitreTechnique] = {
    "brute_force_login": MitreTechnique(
        technique_id="T1110",
        name="Brute Force",
        tactic="Credential Access",
        url="https://attack.mitre.org/techniques/T1110/",
    ),
    "encoded_powershell": MitreTechnique(
        technique_id="T1059.001",
        name="Command and Scripting Interpreter: PowerShell",
        tactic="Execution",
        url="https://attack.mitre.org/techniques/T1059/001/",
    ),
    "credential_dumping": MitreTechnique(
        technique_id="T1003.001",
        name="OS Credential Dumping: LSASS Memory",
        tactic="Credential Access",
        url="https://attack.mitre.org/techniques/T1003/001/",
    ),
    "audit_log_cleared": MitreTechnique(
        technique_id="T1070.001",
        name="Indicator Removal: Clear Windows Event Logs",
        tactic="Defense Evasion",
        url="https://attack.mitre.org/techniques/T1070/001/",
    ),
    "suspicious_service_install": MitreTechnique(
        technique_id="T1543.003",
        name="Create or Modify System Process: Windows Service",
        tactic="Persistence",
        url="https://attack.mitre.org/techniques/T1543/003/",
    ),
}


def get_technique(rule_name: str) -> MitreTechnique | None:
    return MITRE_MAPPING.get(rule_name)
