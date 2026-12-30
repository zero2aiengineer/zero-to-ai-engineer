"""Build rmf_1_0.json from the text of NIST AI 100-1 and AI 600-1 (pdftotext -layout).
Usage: python make_ids.py a.txt g.txt  -> writes rmf_1_0.json beside this file."""
import json, re, sys, pathlib
a = pathlib.Path(sys.argv[1]).read_text()
g = pathlib.Path(sys.argv[2]).read_text()
subs = sorted(set(re.findall(r"\b((?:GOVERN|MAP|MEASURE|MANAGE) \d+\.\d+):", a)),
              key=lambda s: (["GOVERN", "MAP", "MEASURE", "MANAGE"].index(s.split()[0]),
                             *map(int, s.split()[1].split("."))))
TAG = {"GV": "GOVERN", "MP": "MAP", "MS": "MEASURE", "MG": "MANAGE"}
ids = set(re.findall(r"\b(GV|MP|MS|MG)-(\d+\.\d+)-\d{3}\b", g)) | {("GV", "4.3")}  # 'GV4.3--001' typo row
genai = sorted({f"{TAG[f]} {n}" for f, n in ids}, key=subs.index)
out = {
 "source": "NIST AI 100-1 (AI RMF 1.0, January 2023); NIST AI 600-1 (July 2024)",
 "traits": ["Valid and Reliable", "Safe", "Secure and Resilient", "Accountable and Transparent",
            "Explainable and Interpretable", "Privacy-Enhanced", "Fair – with Harmful Bias Managed"],
 "subcategories": subs,
 "genai_profile_subcategories": genai,
 "genai_risks": ["CBRN Information or Capabilities", "Confabulation",
   "Dangerous, Violent, or Hateful Content", "Data Privacy", "Environmental Impacts",
   "Harmful Bias or Homogenization", "Human-AI Configuration", "Information Integrity",
   "Information Security", "Intellectual Property", "Obscene, Degrading, and/or Abusive Content",
   "Value Chain and Component Integration"],
}
for t in out["traits"]: assert t.split(" – ")[0].lower() in a.lower(), t
(pathlib.Path(__file__).parent / "rmf_1_0.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
print(len(subs), len(genai))
