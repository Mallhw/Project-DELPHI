import json,sys,urllib.request,urllib.parse
for d in sys.argv[1:]:
    try:
        w=json.load(urllib.request.urlopen('https://api.openalex.org/works/doi:'+d,timeout=30))
        a=w.get('abstract_inverted_index') or {}
        p=sorted((i,k) for k,v in a.items() for i in v)
        print('\n##',d,w['publication_year'],w['title'],'\n',' '.join(k for _,k in p)[:2300], '\nPMC',w['ids'].get('pmcid'),(w.get('best_oa_location') or {}).get('landing_page_url'))
    except Exception as e: print(d,e)
