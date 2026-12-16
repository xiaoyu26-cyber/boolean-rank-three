#!/usr/bin/env python3
"""Independent B.3.1 audit. Python >=3.9, standard library only.
All matrices are tuples of '0'/'1' row strings. No input files, no network.
A proper run writes reproducible JSON and CSV to the specified directory.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from itertools import combinations, permutations, product
from collections import Counter, defaultdict

OUT: Path


def dump(name, obj):
    (OUT/name).write_bytes((json.dumps(obj, sort_keys=True, indent=2, ensure_ascii=False)+"\n").encode())


def table(name, rows):
    with (OUT/name).open('w',encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader(); w.writerows(rows)


def transpose(a):
    return tuple("".join(t) for t in zip(*a))


def words(n):
    for v in product("01",repeat=n):
        yield "".join(v)


def times(a,b):
    assert len(a[0])==len(b)
    bt=transpose(b)
    return tuple("".join("1" if any(x==y=="1" for x,y in zip(r,c)) else "0"
                         for c in bt) for r in a)


def sub(a,b):
    return all(x == "0" or y == "1" for x, y in zip(a, b))


def total(a):
    return sum(r.count("1") for r in a)


def points(r):
    return "".join(str(i+1) for i,b in enumerate(r) if b=="1") or "-"


def profile(s,n):
    return "".join("1" if str(i+1) in s else "0" for i in range(n))


# Output symbols 1..7 agree with the note. Internal representation is textual.
codes={"1":"100","2":"010","3":"110","4":"001","5":"101","6":"011","7":"111"}
labels={a:i for i,a in codes.items()}


def canon(pattern):
    return min("".join(sorted(labels["".join(row[j] for j in order)]
                               for row in pattern)) for order in permutations(range(3)))


def incidence(key):
    return tuple(codes[i] for i in key)


def encodings(u):
    # Multiply U by all eight Boolean column vectors at once.
    v=tuple(words(3))
    images=transpose(times(u,transpose(v)))
    d=defaultdict(list)
    for p,z in zip(images,v):
        d[p].append(z)
    return dict(d)


def unique(u):
    return sorted(p for p,l in encodings(u).items() if len(l)==1)


def generated_by(G, ps):
    # A target is generated iff every 1 coordinate lies in an eligible column.
    return all(all(t=="0" or any(g[i]=="1" and sub(g,p) for g in G)
                   for i,t in enumerate(p)) for p in ps)


def generator_solutions(u):
    # Each potential column is described by the list of demands it satisfies.
    # Search for a size-three cover of the list of (profile, coordinate) demands.
    ps=unique(u)
    demand=[(p,i) for p in ps for i,c in enumerate(p) if c=="1"]
    cands=tuple(r for r in words(len(u)) if "1" in r)
    elig=[tuple(i for i,g in enumerate(cands) if g[j]=="1" and sub(g,p)) for p,j in demand]
    elig.sort(key=len)
    # Nonempty distinct columns suffice when minimum rank is three.
    return [tuple(cands[i] for i in ix) for ix in combinations(range(len(cands)),3)
            if all(any(i in row for i in ix) for row in elig)]


# Earlier witnesses are verified after a separate search for each family.
# They never control candidate generation, pruning or retention.
appendix={
 "125":"1,2,3","127":"1,2,3","135":"1,2,3","136":"1,2,3","137":"1,2,3","356":"1,2,3",
 "1235":"1,23,4","1237":"1,2,4","1257":"1,24,34","1357":"1,24,34",
 "1367":"1,24,34","3567":"1,24,34","12357":"1,235,45"}


def endpoints():
    raw=Counter()
    for n in range(1,8):
        for x in combinations(sorted(labels),n):
            if all(t in x for t in ("100","010","001")):continue
            raw[canon(x)]+=1
    records=[]; survivors=[]; removed=[]
    for k in sorted(raw,key=lambda t:(len(t),t)):
        u=incidence(k); f=transpose(u); ps=unique(u)
        alt=other=check=howmany=""
        if any("1" not in a for a in f): why="empty"
        elif len(set(f))<3: why="equal"
        elif any(all((r[i]=="1")==any(r[j]=="1" for j in range(3) if j!=i) for r in u)
                 for i in range(3)): why="union"
        else:
            answers=generator_solutions(u)
            assert tuple(sorted(f)) in answers
            howmany=len(answers)
            alternatives=[g for g in answers if g!=tuple(sorted(f))]
            if alternatives:
                removed.append(k)
                why="nested" if any(sub(a,b) for a,b in permutations(f,2)) else "no_private"
                alt=",".join(map(points,alternatives[0]))
                other=appendix.get(k,"")
                witness=tuple(profile(s,len(k)) for s in other.split(","))
                check=(len(witness)==3 and len(set(witness))==3 and
                       tuple(sorted(witness)) in alternatives and generated_by(witness,ps))
            else:
                survivors.append(k); why="keep"
        records.append(dict(types=k,orbit=raw[k],columns=",".join(map(points,f)),status=why,
                            unique_profiles=",".join(map(points,ps)),all_triples=howmany,
                            new_alternative=alt,original_alternative=other,original_valid=check))
    table("endpoints.csv",records)
    assert sum(raw.values())==111 and len(raw)==31
    assert set(removed)==set(appendix) and len(removed)+len(survivors)==19
    assert all(r['original_valid'] for r in records if r['types'] in removed)
    assert survivors==["1256","1356","12356","12567","13567","123567"]
    return survivors,dict(Counter(r["status"] for r in records)),sum(raw.values())


def admissible(u,v):
    # Bit-by-bit search of the matrix on a grid. Prune BOTH suffix constraints
    # using the extendible prefixes of the allowed row and column words.
    r=unique(v); c=unique(u)
    pref=lambda ls:{s[:i] for s in ls for i in range(len(s)+1)}
    R,C=pref(r),pref(c)
    n,m=len(u),len(v)
    rows=[""]*n; cols=[""]*m
    def visit(i,j):
        if i==n:
            yield tuple(rows); return
        a,b=rows[i],cols[j]
        for x in "01":
            if a+x in R and b+x in C:
                rows[i],cols[j]=a+x,b+x
                yield from visit(i+(j+1==m),(j+1)%m)
        rows[i],cols[j]=a,b
    yield from visit(0,0)


def cores(u,v):
    # Compute the complete image of all 512 cores.
    d=defaultdict(list)
    for code in words(9):
        h=(code[:3],code[3:6],code[6:])
        d[times(times(u,h),transpose(v))].append(code)
    return d


M0=("0101","1110","0101","1010")
M1=("1100","1100","0000","0000")
standard=("1100","1010","0101") # A, B, C


def relabelings(u):
    # Keep the factor family and the matrix synchronized in the same relabeling.
    return ["".join(str(i+1) for i in p) for p in permutations(range(len(u)))
            if sorted(transpose(tuple(u[i] for i in p)))==sorted(standard)]


def reorder(mat,r,c):
    return tuple("".join(mat[int(i)-1][int(j)-1] for j in c) for i in r)


def classify(keys):
    out=[]; records=[]; bad=[]
    for i,j in combinations_with_diag(len(keys)):
        u,v=incidence(keys[i]),incidence(keys[j])
        image=cores(u,v); counts=Counter()
        found=set()
        for m in admissible(u,v):
            assert m not in found
            found.add(m)
            witness=image.get(m,[])
            counts[len(witness)]+=1
            rid="P%d-P%d-%03d"%(i+1,j+1,len(found))
            out.append(dict(layer_id=rid,left=keys[i],right=keys[j],matrix="/".join(m),
                            weight=total(m),core_count=len(witness),core=";".join(witness)))
            if not witness:
                orders=[(a,b) for a,b in product(relabelings(u),relabelings(v))
                        if reorder(m,a,b)==M0]
                allowed=[n+1 for n in range(9) if all(sub(x,y) for x,y in zip(
                    times(times(u,tuple("".join("1" if 3*k+l==n else "0" for l in range(3))
                                        for k in range(3))),transpose(v)),m))]
                full=tuple("".join("1" if 3*k+l+1 in allowed else "0" for l in range(3)) for k in range(3))
                reachable=times(times(u,full),transpose(v))
                holes=[(a+1,b+1) for a,row in enumerate(m) for b,t in enumerate(row)
                       if t=="1" and reachable[a][b]=="0"]
                bad.append(dict(id=rid,matrix=m,orders_to_standard=orders,
                                allowed_core=full,uncovered=holes))
                assert orders and len(holes)==1 and total(m)==9 and i==j==0
        assert set(counts)<={0,1} and sum(map(len,image.values()))==512
        if i!=j:
            assert {transpose(m) for m in found}==set(admissible(v,u))
        records.append(dict(left=i+1,right=j+1,local=len(found),good=counts[1],bad=counts[0]))
    table("layers.csv",out); table("pairs.csv",records);dump("obstructions.json",bad)
    assert len(records)==21 and len(out)==841 and len(bad)==4
    return records, sum(map(len,image.values()))


def combinations_with_diag(k):
    for i in range(k):
        for j in range(i,k):
            yield i,j


def all_covers(m,cap=3):
    # Independent direct solver. Each rectangle is an arbitrary (not necessarily
    # maximal) pair of nonempty subsets. Recurse on a least-choice uncovered cell.
    n,k=len(m),len(m[0])
    ones=[(i,j) for i in range(n) for j in range(k) if m[i][j]=='1']
    used=defaultdict(list)
    diagram={}
    for u in words(n):
        a=tuple(i for i in range(n) if u[i]=='1')
        if not a:continue
        cols=[j for j in range(k) if all(m[i][j]=='1' for i in a)]
        for size in range(1,len(cols)+1):
            for b in combinations(cols,size):
                key=(u,"".join("1" if j in b else "0" for j in range(k)))
                area=tuple(product(a,b)); diagram[key]=area
                for cell in area:used[cell].append(key)
    def search(missing,picks,budget):
        if not missing:
            yield tuple(sorted(picks));return
        if budget==0:return
        first=min(missing,key=lambda e:len(used[e]))
        for key in used[first]:
            rest=[t for t in missing if t not in diagram[key]]
            yield from search(rest,picks+[key],budget-1)
    for d in range(cap+1):
        answers=sorted(set(search(ones,[],d)))
        if answers:return dict(rank=d,count=len(answers),solutions=answers)
    return dict(rank="above cap",count=0,solutions=[])


def unfold(ms):
    return (tuple("".join(r) for r in zip(*ms)),
            tuple("".join(m) for m in ms),
            tuple("".join(r) for r in zip(*(transpose(m) for m in ms))))


def tucker(U,W,V,K):
    # core has indexing K[s][l][t], ordered as X,Y,Z.
    return tuple(tuple("".join("1" if any(
                    U[x][s]==W[y][l]==V[z][t]==K[s][l][t]=="1"
                    for s in range(len(U[0])) for l in range(len(W[0])) for t in range(len(V[0])))
                    else "0" for z in range(len(V))) for x in range(len(U))) for y in range(len(W)))


def structured_examples():
    result={}
    ms=M0,M1
    u=transpose(standard); I=("1000","0100","0010","0001")
    J=("10","01")
    solutions=[all_covers(t) for t in unfold(ms)]
    assert [(s["rank"],s["count"]) for s in solutions]==[(3,1),(2,1),(3,1)]
    result["unfoldings"]=solutions
    h0=("0100","0101","1010");h1=("1100","0000","0000")
    for tag,L,R,a,b in [("324",u,I,h0,h1),("423",I,u,transpose(h0),transpose(h1))]:
        K=tuple(zip(a,b))
        assert tucker(L,J,R,K)==ms
        result[tag]=dict(U=L,W=J,V=R,core=K)
    image=cores(u,u)
    assert M0 not in image and len(image[M1])==1
    assert sum(map(total,ms))==13
    result['core_count']=[len(image.get(m,[])) for m in ms]
    dump("basic.json",result)
    # Exhaust all extra four-ones layers in a 4 by 4 grid before the
    # K2,2 reduction. Also solve all 9 allowed choices from scratch.
    p=unique(u);inspected=0; tested=[]
    for pos in combinations(range(16),4):
        inspected+=1
        m=tuple("".join("1" if 4*i+j in pos else "0" for j in range(4)) for i in range(4))
        if any(row not in p for row in m+transpose(m)):continue
        X,Y,Z=unfold((M0,m))
        s,t=all_covers(X),all_covers(Z)
        assert s["rank"]==t["rank"]==3
        tested.append(dict(extra="/".join(m),X_count=s["count"],Z_count=t["count"],
                           both_unique=(s["count"]==t["count"]==1)))
    assert inspected==1820 and len(tested)==9
    assert [r['extra'] for r in tested if r['both_unique']]==["/".join(M1)]
    table("equality.csv",tested)
    return dict(unfoldings=[(s["rank"],s["count"]) for s in solutions],
                support=sum(map(total,ms)), tucker=[k for k in result if k.isdigit()],
                L_cores=result["core_count"][0], weight_four=inspected,
                admissible_extra=len(tested), unique_extra=sum(r["both_unique"] for r in tested))


def main():
    global OUT
    if not __debug__:
        raise SystemExit("Run without -O because this certificate uses assertions.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, nargs="?", default=Path("results"),
                        help="empty output directory (default: results)")
    OUT = parser.parse_args().destination
    OUT.mkdir(parents=True, exist_ok=True)
    if any(OUT.iterdir()):
        parser.error("Choose a fresh or empty output directory.")
    families, why, raw = endpoints()
    counts, cores_per_pair = classify(families)
    example = structured_examples()
    basic = sum(why[k] for k in ("nested", "no_private", "keep"))
    totals = {k: sum(row[k] for row in counts) for k in ("local", "good", "bad")}
    assert totals == {"local": 841, "good": 837, "bad": 4}
    assert all(row["local"] == row["good"] + row["bad"] for row in counts)
    data = dict(raw=raw, orbits=sum(why.values()), basic=basic, dispositions=why,
                families=families, pairs=len(counts), cores_per_pair=cores_per_pair,
                layers=totals, example=example)
    dump("results.json", data)
    lines = [
        "Rank-three Boolean factorizations",
        f"Type sets {raw}, orbits {sum(why.values())}, basic survivors {basic}, retained {len(families)}",
        "Endpoint dispositions " + json.dumps(why, sort_keys=True),
        f"Historical alternatives verified {basic - len(families)}",
        "Retained " + ", ".join(families),
        f"Pairs {len(counts)}, cores per pair {cores_per_pair}",
        "P_left P_right admissible covered bad"]
    lines += ["{left} {right} {local} {good} {bad}".format(**r) for r in counts]
    lines += ["Totals " + json.dumps(totals, sort_keys=True),
              "Example " + json.dumps(example, sort_keys=True), "PASS"]
    data="\n".join(lines)+"\n"
    print(data,end="")
    (OUT/"summary.txt").write_bytes(data.encode())
    files=sorted([p for p in OUT.iterdir() if p.suffix in (".json",".txt",".csv") and p.name!="SHA256SUMS.txt"])
    (OUT/"SHA256SUMS.txt").write_bytes("".join(
        hashlib.sha256(p.read_bytes()).hexdigest()+"  "+p.name+"\n" for p in files).encode())


if __name__ == "__main__":
    main()
