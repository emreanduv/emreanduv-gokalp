# App Store sayfasını doldurur (CI). İncelemeye GÖNDERMEZ: gönderim Emre'nin kararıdır (hesap güvenliği, tek tek gönderim).
# Kategori, yaş derecesi, ad/alt başlık/gizlilik, sürüm metinleri, ekran görüntüleri, inceleme bilgisi, derleme, Tam Sürüm ürününü sürüme hazırlar.
import jwt, time, json, os, glob, hashlib, urllib.request, urllib.error
KID=os.environ['ASC_KEY_ID']; ISS=os.environ['ASC_ISSUER_ID']; BUNDLE='com.anduv.gokalp'
KEY=open(os.path.expanduser(f'~/private_keys/AuthKey_{KID}.p8')).read()
SITE='https://emreanduv.github.io/gokalp/'; GIZ=SITE+'gizlilik.html'
log=[]; out={}
def tok(): return jwt.encode({'iss':ISS,'exp':int(time.time())+900,'aud':'appstoreconnect-v1'},KEY,algorithm='ES256',headers={'kid':KID})
def api(m,p,b=None):
    r=urllib.request.Request(p if p.startswith('http') else 'https://api.appstoreconnect.apple.com/'+p,method=m,data=json.dumps(b).encode() if b is not None else None,headers={'Authorization':'Bearer '+tok(),'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(r) as f: t=f.read(); return json.loads(t) if t else {}
    except urllib.error.HTTPError as e: log.append(f'{m} {p.split("?")[0]} -> {e.code} {e.read().decode()[:800]}'); return None
def ok(k,v=True): out[k]=v; print('::notice::',k,v)
meta=json.load(open('store/asc-metadata.json'))
AID=api('GET',f'v1/apps?filter[bundleId]={BUNDLE}')['data'][0]['id']
api('PATCH',f'v1/apps/{AID}',{'data':{'type':'apps','id':AID,'attributes':{'contentRightsDeclaration':'DOES_NOT_USE_THIRD_PARTY_CONTENT'}}})
infos=api('GET',f'v1/apps/{AID}/appInfos')['data']; IID=[i for i in infos if i['attributes'].get('appStoreState')!='READY_FOR_SALE'][0]['id']
r=api('PATCH',f'v1/appInfos/{IID}',{'data':{'type':'appInfos','id':IID,'relationships':{
    'primaryCategory':{'data':{'type':'appCategories','id':'GAMES'}},
    'primarySubcategoryOne':{'data':{'type':'appCategories','id':'GAMES_ACTION'}},
    'primarySubcategoryTwo':{'data':{'type':'appCategories','id':'GAMES_ADVENTURE'}}}}}); ok('kategori',r is not None)
locs={l['attributes']['locale']:l['id'] for l in api('GET',f'v1/appInfos/{IID}/appInfoLocalizations')['data']}
for loc,m in meta.items():
    a={'name':m['name'],'subtitle':m['subtitle'],'privacyPolicyUrl':GIZ}
    r=api('PATCH',f'v1/appInfoLocalizations/{locs[loc]}',{'data':{'type':'appInfoLocalizations','id':locs[loc],'attributes':a}}) if loc in locs else \
      api('POST','v1/appInfoLocalizations',{'data':{'type':'appInfoLocalizations','attributes':{'locale':loc,**a},'relationships':{'appInfo':{'data':{'type':'appInfos','id':IID}}}}})
    ok('uygulama bilgisi '+loc,r is not None)
ar=api('GET',f'v1/appInfos/{IID}/ageRatingDeclaration')
if ar:
    cur=ar['data']['attributes']; new={}
    BOOL={'advertising','gambling','lootBox','messagingAndChat','parentalControls','ageAssurance','healthOrWellnessTopics','unrestrictedWebAccess','userGeneratedContent','socialMedia','socialMediaAgeRestricted','datingAndRelationships','sharedLocation'}
    ATLA={'ageRatingOverride','ageRatingOverrideV2','koreaAgeRatingOverride','kidsAgeBand','developerAgeRatingInfoUrl','gracRatingClassificationNumber'}
    for k,v in cur.items():
        if k in ATLA: continue
        new[k]=False if k in BOOL or isinstance(v,bool) else 'NONE'
    if 'violenceCartoonOrFantasy' in new: new['violenceCartoonOrFantasy']='INFREQUENT_OR_MILD'   # kılıçla gölge ve kuyruklu yıldız kesme
    r=api('PATCH',f'v1/ageRatingDeclarations/{ar["data"]["id"]}',{'data':{'type':'ageRatingDeclarations','id':ar['data']['id'],'attributes':new}}); ok('yaş derecesi',r is not None)
V=[x for x in api('GET',f'v1/apps/{AID}/appStoreVersions?filter[platform]=IOS')['data'] if x['attributes']['appStoreState'] in ('PREPARE_FOR_SUBMISSION','DEVELOPER_REJECTED','REJECTED','METADATA_REJECTED')][0]; VID=V['id']
api('PATCH',f'v1/appStoreVersions/{VID}',{'data':{'type':'appStoreVersions','id':VID,'attributes':{'copyright':'2026 Mr. Anduv!','releaseType':'MANUAL'}}})
vl={l['attributes']['locale']:l['id'] for l in api('GET',f'v1/appStoreVersions/{VID}/appStoreVersionLocalizations')['data']}
for loc,m in meta.items():
    a={'description':m['description'],'keywords':m['keywords'],'promotionalText':m['promotionalText'],'supportUrl':SITE,'marketingUrl':'https://emreanduv.github.io/'}
    if loc in vl: r=api('PATCH',f'v1/appStoreVersionLocalizations/{vl[loc]}',{'data':{'type':'appStoreVersionLocalizations','id':vl[loc],'attributes':a}})
    else:
        r=api('POST','v1/appStoreVersionLocalizations',{'data':{'type':'appStoreVersionLocalizations','attributes':{'locale':loc,**a},'relationships':{'appStoreVersion':{'data':{'type':'appStoreVersions','id':VID}}}}})
        if r: vl[loc]=r['data']['id']
    ok('sürüm metni '+loc,r is not None)
def yukle(lid,disp,files):
    sets=api('GET',f'v1/appStoreVersionLocalizations/{lid}/appScreenshotSets')['data']; s=[x for x in sets if x['attributes']['screenshotDisplayType']==disp]
    if s:
        SID=s[0]['id']
        for x in api('GET',f'v1/appScreenshotSets/{SID}/appScreenshots')['data']: api('DELETE',f'v1/appScreenshots/{x["id"]}')
    else:
        r=api('POST','v1/appScreenshotSets',{'data':{'type':'appScreenshotSets','attributes':{'screenshotDisplayType':disp},'relationships':{'appStoreVersionLocalization':{'data':{'type':'appStoreVersionLocalizations','id':lid}}}}})
        if not r: return 0
        SID=r['data']['id']
    n=0
    for f in files:
        b=open(f,'rb').read()
        r=api('POST','v1/appScreenshots',{'data':{'type':'appScreenshots','attributes':{'fileName':os.path.basename(f),'fileSize':len(b)},'relationships':{'appScreenshotSet':{'data':{'type':'appScreenshotSets','id':SID}}}}})
        if not r: continue
        for op in r['data']['attributes']['uploadOperations']:
            q=urllib.request.Request(op['url'],method=op['method'],data=b[op['offset']:op['offset']+op['length']],headers={h['name']:h['value'] for h in op['requestHeaders']}); urllib.request.urlopen(q).read()
        if api('PATCH',f'v1/appScreenshots/{r["data"]["id"]}',{'data':{'type':'appScreenshots','id':r['data']['id'],'attributes':{'uploaded':True,'sourceFileChecksum':hashlib.md5(b).hexdigest()}}}) is not None: n+=1
    return n
for loc,lid in vl.items():
    k='tr' if loc=='tr' else 'en'
    ok(f'{loc} iPhone görsel',yukle(lid,'APP_IPHONE_67',sorted(glob.glob(f'store/screenshots-ios/{k}-iphone-*.png'))))
    ok(f'{loc} iPad görsel',yukle(lid,'APP_IPAD_PRO_3GEN_129',sorted(glob.glob(f'store/screenshots-ios/{k}-ipad-*.png'))))
# inceleme bilgisi: iletişim Malazgirt'ten
src=None
for x in (api('GET','v1/apps/6822718671/appStoreVersions?limit=5') or {}).get('data',[]):
    d=api('GET',f'v1/appStoreVersions/{x["id"]}/appStoreReviewDetail')
    if d and d.get('data'): src=d['data']['attributes']; break
NOT=("Gökalp is an offline retro pixel action-platformer. Drag-free classic controller: D-pad to move, A to jump, B to swing the sword (keyboard and Bluetooth gamepads also work). "
"Choose a language, tap Sky Map, then Temir Kazık. Reach the gate at the end of each world; each world has its own gravity. No login, no ads, no data collection.\n\n"
"In-app purchase: one non-consumable product, com.anduv.gokalp.tamsurum (Full Version, USD 1.99). The first world, Temir Kazık, is free. Starting any later world shows a Full Version card with Buy, Restore and Not now; "
"it never appears in the middle of a level. Full Version and Restore Purchases are also in the main menu and Settings. To reach the card quickly: Sky Map, then tap the second world after clearing Temir Kazık.\n\n"
"Characters such as Yelbegen, Tepegöz and the Lake Van Monster come from public-domain Turkish epics and folk tales and are drawn as original cartoon characters; all art and music are original.")
if src:
    a={k:src.get(k) for k in ('contactFirstName','contactLastName','contactPhone','contactEmail')}; a.update({'demoAccountRequired':False,'notes':NOT})
    d=api('GET',f'v1/appStoreVersions/{VID}/appStoreReviewDetail')
    r=api('PATCH',f'v1/appStoreReviewDetails/{d["data"]["id"]}',{'data':{'type':'appStoreReviewDetails','id':d['data']['id'],'attributes':a}}) if d and d.get('data') else \
      api('POST','v1/appStoreReviewDetails',{'data':{'type':'appStoreReviewDetails','attributes':a,'relationships':{'appStoreVersion':{'data':{'type':'appStoreVersions','id':VID}}}}})
    ok('inceleme bilgisi',r is not None)
b=[x for x in api('GET',f'v1/builds?filter[app]={AID}&filter[preReleaseVersion.version]=1.0&sort=-uploadedDate&limit=3')['data'] if x['attributes']['processingState']=='VALID']
if b:
    api('PATCH',f'v1/builds/{b[0]["id"]}',{'data':{'type':'builds','id':b[0]['id'],'attributes':{'usesNonExemptEncryption':False}}})
    r=api('PATCH',f'v1/appStoreVersions/{VID}/relationships/build',{'data':{'type':'builds','id':b[0]['id']}}); ok('derleme bağlandı '+b[0]['attributes']['version'],r is not None)
# fiyat: ücretsiz indirme (Tam Sürüm oyun içinde)
pp=api('GET',f'v1/apps/{AID}/appPricePoints?filter[territory]=USA&limit=200')
fr=[p for p in (pp or {}).get('data',[]) if float(p['attributes']['customerPrice'])==0]
if fr:
    r=api('POST','v1/appPriceSchedules',{'data':{'type':'appPriceSchedules','relationships':{'app':{'data':{'type':'apps','id':AID}},'baseTerritory':{'data':{'type':'territories','id':'USA'}},'manualPrices':{'data':[{'type':'appPrices','id':'${p0}'}]}}},
        'included':[{'type':'appPrices','id':'${p0}','attributes':{'startDate':None},'relationships':{'appPricePoint':{'data':{'type':'appPricePoints','id':fr[0]['id']}}}}]}); ok('indirme ücretsiz',r is not None)
out['hatalar']=log; print(json.dumps(out,ensure_ascii=False,indent=1))
