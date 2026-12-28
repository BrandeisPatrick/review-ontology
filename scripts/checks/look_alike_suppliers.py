exec(open('../main/closed.py').read().split("for lab,x in")[0])
# suppliers = one brand under look-alike spellings: 2+ names in one VAT number that look alike, and no look-alike outside it
def fam(x):
    ns=sorted(set(x)); best=0
    for a in ns:
        k=[b for b in ns if core(a)==core(b) or fuzz.ratio(core(a),core(b))>=88 or (len(core(a).split())>1 and core(a).split()[:2]==core(b).split()[:2]) or core(a).split()[:1]==core(b).split()[:1] and len(core(a).split()[0])>=5]
        best=max(best,len(k))
    return best
al=S[S.v.notna()].groupby('v').BeneficiaryName.agg(fam)
g['alike']=al; m=g[g.names>1]
print('groups with 2+ names',len(m),'| closed',int(m.closed.sum()),'| closed and 2+ names look alike',int((m.closed&(m.alike>1)).sum()),'| closed and ALL names look alike',int((m.closed&(m.alike==m.names)).sum()))
