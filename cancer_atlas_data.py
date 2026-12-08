"""Aggregate record coverage and conditional descriptive relationships."""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from audit import LABELS, EXPECTED, SOURCE_BLOB, git_blob
from associations import FACTORS, OUTCOMES

def corr(s):
    n,x,y,xx,yy,xy=s
    if n<2: return None
    a=xx-x*x/n; b=yy-y*y/n
    if a<=0 or b<=0: return None
    return max(-1.,min(1.,(xy-x*y/n)/math.sqrt(a*b)))

def centered(groups):
    """Pool within-group centered cross-products, not group correlations."""
    n=xx=yy=xy=0
    for k,x,y,a,b,c in groups:
        if k:
            n+=k;xx+=a-x*x/k; yy+=b-y*y/k; xy+=c-x*y/k
    return corr((n,0,0,xx,yy,xy))

def moments(rows, factor, outcome):
    x=[r[factor] for r in rows];y=[r[outcome] for r in rows]
    return [len(x),math.fsum(x),math.fsum(y),math.fsum(v*v for v in x),
            math.fsum(v*v for v in y),math.fsum(a*b for a,b in zip(x,y))]

MIN_MEAN_ROWS=10

def aggregate_means(cube):
    """Only release means for sufficiently populated, selected filter combinations."""
    sums=defaultdict(lambda:[0,0.,0.,0.])
    for key,values in cube.items():
        for mask in range(16):
            group=tuple(v if mask & (1<<i) else "" for i,v in enumerate(key))
            a=sums[group]
            for i,v in enumerate(values): a[i]+=v
    return [[*k,*[v/a[0] for v in a[1:]]] for k,a in sorted(sums.items()) if a[0]>=MIN_MEAN_ROWS]

def analyse(path):
    cube=defaultdict(lambda:[0,0.,0.,0.])
    by_country=defaultdict(list); all_rows=[]
    with Path(path).open(encoding="utf-8-sig",newline="") as stream:
        reader=csv.DictReader(stream)
        if tuple(reader.fieldnames or ())!=EXPECTED: raise ValueError("Unexpected columns")
        for row in reader:
            key=tuple(row[k].strip() for k in LABELS)
            if not all(key): raise ValueError("Empty label")
            vals={k:float(row[k]) for k in FACTORS+OUTCOMES}
            if not all(map(math.isfinite,vals.values())): raise ValueError("Non-finite record")
            a=cube[key];a[0]+=1
            for i,k in enumerate(OUTCOMES,1): a[i]+=vals[k]
            all_rows.append(vals);by_country[key[0]].append(vals)
    if not all_rows: raise ValueError("Empty dataset")
    relationships=[]
    for f in FACTORS:
        for o in OUTCOMES:
            pooled=moments(all_rows,f,o)
            groups=[(k,moments(v,f,o)) for k,v in sorted(by_country.items())]
            relationships.append({"factor":f,"outcome":o,"pooled":corr(pooled),
                "within":centered([s for _,s in groups]),
                "countries":[{"country":k,"n":s[0],"r":corr(s)} for k,s in groups]})
    labels=[sorted({k[i] for k in cube}) for i in range(4)]
    return {"labels":labels,"cells":[[*k,v[0]] for k,v in sorted(cube.items())], "mean_cells":aggregate_means(cube), "min_mean_rows":MIN_MEAN_ROWS,
        "rows":len(all_rows),"relationships":relationships}

def build(path=Path("global_cancer_predictions.csv"),root=Path("results")):
    audit=json.loads((root/"data_audit.json").read_text())
    geo=json.loads((root/"geography_audit.json").read_text())
    assoc=json.loads((root/"associations.json").read_text())
    if git_blob(path)!=SOURCE_BLOB or audit["source_git_blob"]!=SOURCE_BLOB:
        raise ValueError("Source fingerprint mismatch")
    data=analyse(path)
    if data["rows"]!=audit["rows"] or len(data["cells"])!=audit["distinct_label_combinations"]:
        raise ValueError("Coverage reconciliation failed")
    for i,k in enumerate(LABELS):
        counts=defaultdict(int)
        for row in data["cells"]: counts[row[i]]+=row[4]
        if dict(counts)!=audit["label_counts"][k]: raise ValueError("Label count mismatch")
    means={tuple(c[:4]):c[4:] for c in data["mean_cells"]}
    for v in assoc["risk_label_summaries"]:
        expected=[v[f"mean_recorded_{k.lower()}"] for k in OUTCOMES]
        actual=means[("","","",v["risk_label"])]
        if any(abs(a-b)>5.01e-5 for a,b in zip(actual,expected)):
            raise ValueError("Risk group mean reconciliation failed")
    coverage=json.loads((root/"coverage_summary.json").read_text())
    for v in coverage["cells"]:
        expected=[v[f"mean_recorded_{k.lower()}"] for k in OUTCOMES]
        actual=means[("",v["age_group"],v["cancer_type"],"")]
        if any(abs(a-b)>5.01e-5 for a,b in zip(actual,expected)):
            raise ValueError("Age/cancer mean reconciliation failed")
    existing={(v["factor"],v["outcome"]):v["pearson_r"] for v in assoc["relationships"]}
    for v in data["relationships"]:
        if v["pooled"] is None or abs(v["pooled"]-existing[(v["factor"],v["outcome"])])>5.01e-7:
            raise ValueError("Correlation reconciliation failed")
    with (root/"country_lookup.csv").open(newline="",encoding="utf-8") as stream:
        lookup=list(csv.DictReader(stream))
    if set(v["country"] for v in lookup)!=set(data["labels"][0]): raise ValueError("Lookup mismatch")
    data.update(audit=audit,geography=geo,lookup=lookup)
    return data
