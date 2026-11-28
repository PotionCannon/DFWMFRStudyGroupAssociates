import urllib.request,zipfile,io,csv,json,pathlib
p=pathlib.Path('data');p.mkdir(exist_ok=True)
def get(url):
    return urllib.request.urlopen(url,timeout=90).read()
def gaz(kind):
    url=f'https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_Gaz_{kind}_national.zip'
    with zipfile.ZipFile(io.BytesIO(get(url))) as z:
        with z.open(z.namelist()[0]) as f:
            for row in csv.DictReader(io.TextIOWrapper(f,encoding='utf-8-sig'),delimiter='\t'):
                yield {k.strip():v.strip() for k,v in row.items()}
cities={}
for r in gaz('place'):
    state=r['USPS'];name=r['NAME']
    if state in ('PR','AS','GU','MP','VI'):continue
    for suffix in (' city and borough',' municipality',' CDP',' city',' town',' village',' borough'):
        if name.endswith(suffix):name=name[:-len(suffix)];break
    cities[(state,name)]={'city':name,'state':state,'lat':float(r['INTPTLAT']),'lon':float(r['INTPTLONG'])}
zips={r['GEOID']:{'lat':float(r['INTPTLAT']),'lon':float(r['INTPTLONG'])} for r in gaz('zcta')}
assert len(cities)>10000 and len(zips)>25000
(p/'locations.json').write_text(json.dumps({'cities':list(cities.values()),'zips':zips},separators=(',',':')))
(p/'states.json').write_bytes(get('https://cdn.jsdelivr.net/npm/us-atlas@3.0.1/states-10m.json'))
