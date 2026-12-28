import json,os,re,sys,glob,csv
import xml.etree.ElementTree as ET
D=sys.argv[1]; rows=[]
def add(n,ents,atts,defd,size,chars,card,note): rows.append(dict(model=n,entities_or_types=ents,fields_or_elements=atts,pct_defined=round(100*defd/max(1,ents+atts),1),bytes=size,tokens_file_div4=chars//4,tokens_card_div4=card//4,note=note)); print(rows[-1])
# CDM: unversioned entity files in core/applicationCommon
def cdm(sub,label):
    fs=[f for f in glob.glob(f"{D}/cdm/schemaDocuments/{sub}/**/*.cdm.json",recursive=True) if not re.search(r'\.\d+(\.\d+)*\.cdm\.json$',f) and not f.endswith('manifest.cdm.json')]
    seen={};size=chars=0
    for f in fs:
        t=open(f,encoding='utf-8-sig').read(); 
        try:j=json.loads(t)
        except Exception: continue
        size+=os.path.getsize(f);chars+=len(t)
        for d in j.get('definitions',[]):
            if 'entityName' in d:
                A={}; desc=d.get('description') or d.get('displayName')
                def walk(m):
                    if isinstance(m,list):
                        for x in m: walk(x)
                    elif isinstance(m,dict):
                        if 'name' in m and ('dataType' in m or 'purpose' in m or 'entity' in m or 'resolutionGuidance' in m): A[m['name']]=m.get('description') or ''
                        for k in('hasAttributes','members','attributeGroupReference'): 
                            if k in m: walk(m[k])
                walk(d.get('hasAttributes',[]))
                seen[d['entityName']]=(desc or '',A)
    na=sum(len(a) for _,a in seen.values()); de=sum(1 for x,_ in seen.values() if x)+sum(1 for _,a in seen.values() for v in a.values() if v)
    card=sum(len(k)+len(x)+4+sum(len(n)+len(v)+3 for n,v in a.items()) for k,(x,a) in seen.items())
    add(label,len(seen),na,de,size,chars,card,f"{len(fs)} unversioned *.cdm.json files; entities deduplicated by name (last one kept)")
    return seen
c=cdm('core/applicationCommon','Microsoft CDM core/applicationCommon')
print('CDM has',[x for x in ('Account','Contact','Contract','Invoice','SalesOrder','Order','Product','ProductPriceLevel','PriceLevel','Lead','Case','Incident','Employee','Worker','Vendor','Payment','Address','CustomerAddress','Opportunity','Quote','Entitlement') if x in c])
# CIM
ents=props=de=size=chars=card=0
for f in glob.glob(f"{D}/cim2/src/**/*.jsonld",recursive=True):
    t=open(f,encoding='utf-8').read(); size+=os.path.getsize(f);chars+=len(t)
    try:j=json.loads(t)
    except Exception as e: print('badcim',f[-50:],e); continue
    def w(o):
        global ents,props,de,card
        if isinstance(o,list):
            for x in o:w(x)
        elif isinstance(o,dict):
            ty=o.get('@type')
            if ty in('Class','Property'):
                if ty=='Class': ents+=1
                else: props+=1
                de+=bool(o.get('description')); card+=len(str(o.get('@id')))+len(o.get('description') or '')+4
            for v in o.values(): w(v)
    w(j)
add('Salesforce-led Cloud Information Model',ents,props,de,size,chars,card,'JSON-LD concept files read as plain JSON; @type Class / Property nodes')
# XSD
X='{http://www.w3.org/2001/XMLSchema}'
def xsd(files,label,note):
    T=E=d=size=chars=card=0
    for f in files:
        t=open(f,encoding='utf-8',errors='replace').read(); size+=os.path.getsize(f);chars+=len(t); r=ET.parse(f).getroot()
        for x in r.iter(X+'complexType'):
            if x.get('name'):
                T+=1; doc=x.find(f'{X}annotation'); s=''.join(doc.itertext()).strip() if doc is not None else ''; d+=bool(s); card+=len(x.get('name'))+3
        for x in r.iter(X+'element'):
            if x.get('ref') or x.get('name'):
                E+=1; doc=x.find(f'{X}annotation'); s=' '.join(''.join(doc.itertext()).split()) if doc is not None else ''; d+=bool(s); card+=len(x.get('ref') or x.get('name'))+len(s)+3
    add(label,T,E,d,size,chars,card,note)
xsd(glob.glob(f"{D}/ublzip/x/xsd/common/*Aggregate*.xsd")+glob.glob(f"{D}/ublzip/x/xsd/common/*UBL-CommonBasic*.xsd")+glob.glob(f"{D}/ublzip/x/xsd/maindoc/*.xsd"),'UBL 2.4 (common parts + 93 main documents)','XSD complexTypes and element uses, annotated schemas')
print('UBL main docs',len(glob.glob(f"{D}/ublzip/x/xsd/maindoc/*.xsd")), [os.path.basename(x) for x in glob.glob(f"{D}/ublzip/x/xsd/maindoc/*.xsd") if re.search('Invoice|Order-|Catalogue-|Contract',x)])
print('UBL agg', [m for m in re.findall(r'complexType name="(\w+)"',open(glob.glob(f"{D}/ublzip/x/xsd/common/*Aggregate*.xsd")[0]).read()) if re.search('^(Party|Person|Customer|Supplier|Address|Contract|Price|Payment|Item|Location|Event|Document|Invoice|Order|Period|Clause|Contact|PartyId)',m)])
xsd([f for f in glob.glob(f"{D}/r_B2MML-BatchML/Schema/B2MML*.xsd")],'B2MML 0700 (ISA-95)','XSD complexTypes and element uses')
# OCDS
f=f"{D}/ocds/schema/release-schema.json"; t=open(f).read(); j=json.loads(t); F=d=card=0; 
def w2(o):
    global F,d,card
    for k,v in (o.get('properties') or {}).items():
        F+=1; d+=bool(v.get('description')); card+=len(k)+len(v.get('description') or '')+4; w2(v)
        if isinstance(v.get('items'),dict): w2(v['items'])
w2(j)
for k,v in j['definitions'].items(): w2(v)
add('OCDS release schema (1.2-dev branch)',len(j['definitions'])+1,F,d+len(j['definitions']),os.path.getsize(f),len(t),card,'JSON Schema definitions and properties; definitions counted as defined'); print(list(j['definitions']))
with open(sys.argv[2],'w',newline='') as fo:
    q=csv.DictWriter(fo,fieldnames=list(rows[0]));q.writeheader();q.writerows(rows)
