import re,sys
t=open(sys.argv[1],encoding="utf-8").read()
ids=set(re.findall(r"^--- !u!\d+ &(-?\d+)",t,re.M))
miss=[r for r in re.findall(r"\{fileID: (-?\d+)\}",t) if r!="0" and r not in ids]
# every child listed by a parent points back to that parent
blocks={m.group(1):m.group(0) for m in re.finditer(r"(?ms)^--- !u!4 &(-?\d+).*?(?=^--- |\Z)",t)}
bad=[c for p,b in blocks.items() for c in re.findall(r"^  - \{fileID: (-?\d+)\}",b,re.M) if c in blocks and f"m_Father: {{fileID: {p}}}" not in blocks[c]]
print("missing",len(miss),"bad children",len(bad))
