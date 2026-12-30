"""Our parts mapped to NIST AI 100-1 (AI RMF 1.0, January 2023), Table 1, GOVERN.
Subcategory text is quoted exactly. The mapping is OURS, not NIST's."""
GOVERN = {
 "1.4": "The risk management process and its outcomes are established through transparent policies, procedures, and other controls based on organizational risk priorities.",
 "1.5": "Ongoing monitoring and periodic review of the risk management process and its outcomes are planned and organizational roles and responsibilities clearly defined, including determining the frequency of periodic review.",
 "1.6": "Mechanisms are in place to inventory AI systems and are resourced according to organizational risk priorities.",
 "2.1": "Roles and responsibilities and lines of communication related to mapping, measuring, and managing AI risks are documented and are clear to individuals and teams throughout the organization.",
 "4.3": "Organizational practices are in place to enable AI testing, identification of incidents, and information sharing.",
}
OURS = [("[people], [duties]", "2.1"), ("[systems]", "1.6"),
        ("change log + check", "1.4"), ("release gate", "4.3"),
        ("incident runbook", "4.3"), ("quarterly review", "1.5")]

def ours():
    for part, sub in OURS:
        print(f"{part:20} GOVERN {sub}")
