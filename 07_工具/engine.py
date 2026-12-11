"""Portable file/evidence tools. No model calls, no automatic visual approval."""
from pathlib import Path
import argparse, datetime, hashlib, json, shutil, sys
ROOT=Path(__file__).resolve().parents[1]
LEDGER=ROOT/'01_全局规则/作品选题总台账.json'
DEFAULT_SERIES='HXM-XIAOYAN-V1'
ACTIVE_SERIES=DEFAULT_SERIES
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def save(p,d):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 tmp=p.with_name(p.name+'.tmp');tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');tmp.replace(p)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def must(v,msg):
 if not v: raise ValueError(msg)
def inside(p):
 p=Path(p);p=(ROOT/p).resolve() if not p.is_absolute() else p.resolve()
 must(p.is_relative_to(ROOT.resolve()),'Path must stay inside checkout');return p
def workpath(p):
 p=inside(p);must(p.is_relative_to((ROOT/'04_每日创作').resolve()),'Work must be inside 04_每日创作');return p
def text(v):return isinstance(v,str) and len(v.strip())>=8
def allrows(d):
 return d.get('history',[])+d.get('prior_manuscript_topics',[])+d.get('topics',[])+d.get('works',[])
def dedup_ids_sha256(ids):
 return hashlib.sha256('\n'.join(sorted(set(ids))).encode('utf-8')).hexdigest()
def reviewed_topics(d,r,p):
 own=(p['id'],p['source_topic_id'])
 compared=set(r.get('compared_ids',[]))
 archive=d.get('dedup_baseline')
 if not archive:
  return compared=={x['id']for x in allrows(d)if x['id']not in own}
 current={x['id']for x in d['topics']if x['id']not in own}
 works=[x['id']for x in d['works']]
 prior=set(works[:works.index(p['id'])]) if p['id'] in works else set(works)
 known=current|set(works)|{p['source_topic_id']}
 if not (current|prior)<=compared or set(own)&compared:
  return False
 evidence=r.get('archive_review')
 if evidence is not None:
  return compared<=known and evidence==archive
 # Legacy reviews already committed before the public ledger was minimized.
 archived=compared-known
 return len(archived)==archive['count'] and dedup_ids_sha256(archived)==archive['ids_sha256']
def topic(d,tid):
 xs=[x for x in d['topics'] if x['id']==tid];must(len(xs)==1,'Unknown topic')
 must((xs[0].get('series_id') or DEFAULT_SERIES)==ACTIVE_SERIES,'Wrong series entry point; use the matching series engine')
 return xs[0]
def update_ledger(d,before):
 must(sha(LEDGER)==before,'Ledger changed concurrently; reread before retry')
 save(LEDGER,d)
def doctor():
 import PIL
 cfg=read(ROOT/'config.json')
 for k in ('character','profile','font','font_license'): must(inside(cfg[k]).is_file(),'Missing asset '+k)
 return {'local_assets':'ok','pillow':PIL.__version__,'generation_backend':'dot native image tool; not verified here','git_write':'requires actual push','visual_review':'requires actual image inspection'}
def validate_plan(plan):
 must((plan.get('series_id') or DEFAULT_SERIES)==ACTIVE_SERIES,'Wrong character/series route; use its dedicated engine')
 pages=plan.get('pages',[]);must(isinstance(pages,list) and 8<=len(pages)<=20,'Need 8..20 substantive pages; count follows content')
 must([x.get('page') for x in pages]==list(range(1,len(pages)+1)),'Pages must be ordered')
 for x in pages:
  ls=x.get('lines',[]);must(isinstance(ls,list) and 2<=len(ls)<=4 and all(isinstance(s,str) and 0<len(s)<=19 for s in ls),'Use 2..4 caption lines, <=19 characters each')
  must(not any(name in ''.join(ls) for name in ('小砚','小禾','阿砚')),'No internal character name in public captions')
  must(text(x.get('scene')),'Write actual scene/action for every page')
 return pages
def claim(tid,worker):
 d=read(LEDGER);before=sha(LEDGER);t=topic(d,tid)
 must(t['status']=='draft_available' and not t.get('claimed_by'),'Topic already claimed/unavailable')
 must(worker and len(worker)<80,'Set a short worker identity, not credentials')
 t.update(status='claimed',claimed_by=worker);update_ledger(d,before)
 return {'topic':tid,'status':'claimed_locally','next':'Commit and push claim before generating. Rejected push requires checking remote ownership.'}
def new(tid,worker,date):
 d=read(LEDGER);before=sha(LEDGER);t=topic(d,tid)
 must(t['status']=='claimed' and t['claimed_by']==worker and not t.get('work_id'),'Claim this topic first; do not create duplicate work')
 datetime.date.fromisoformat(date)
 wid='HXM-CLOUD-'+tid
 must(not any(x.get('title')==t['title'] for x in d.get('history',[])+d.get('prior_manuscript_topics',[])),'Known title already occupied; review core-topic duplication')
 w=workpath(Path('04_每日创作')/date/wid);must(not w.exists(),'Work exists, resume it')
 w.mkdir(parents=True)
 for f in (ROOT/'05_模板/单作品').iterdir():
  if f.is_file():shutil.copy2(f,w/f.name)
 p=read(w/'plan.json');p.update(id=wid,title=t['title'],source_topic_id=tid)
 p['editorial'].update(topic_key=tid,reader_problem=t['reader_problem'],central_claim=t['central_claim'],mechanism=t['mechanism'],boundary=t['boundary'])
 save(w/'plan.json',p)
 save(w/'topic_review.json',{'status':'pending','manual_read':False,'compared_ids':[],'difference_evidence':[]})
 for n in ('raw','runs','final'): (w/n).mkdir()
 (w/'NEXT.md').write_text('状态：草稿。下一步：实际全局语义去重，展开文案、钩子、场景和分镜。未生图、未审图、未发布。\n',encoding='utf-8')
 t.update(status='in_production',work_id=wid)
 d['works'].append({'id':wid,'topic_id':tid,'title':t['title'],'path':w.relative_to(ROOT).as_posix(),'status':'draft','published':False,'visual_world':{}})
 update_ledger(d,before);return {'work':w.relative_to(ROOT).as_posix(),'status':'draft'}
def render(work):
 from PIL import Image,ImageDraw,ImageFont,ImageOps
 w=workpath(work);p=read(w/'plan.json');pages=validate_plan(p);cfg=read(ROOT/'config.json')
 font=ImageFont.truetype(str(inside(cfg['font'])),72);W,H=cfg['width'],cfg['height'];maxlines=max(len(x['lines'])for x in pages)
 probe=ImageDraw.Draw(Image.new('RGB',(W,H)))
 for x in pages:
  must(all(probe.textlength(s,font=font)<=990 for s in x['lines']),'Caption exceeds actual font width; edit wording/line break, do not silently shrink')
  must((w/'raw'/f"{x['page']:02}.png").is_file(),'Missing raw image')
 line_step=int(cfg.get('line_height',92))
 top=36+maxlines*line_step+24;bottom=H-110;box=(990,bottom-top)
 must(box[1]>400,'Insufficient illustration area')
 final=w/'final'
 if (final/'manifest.json').exists():
  stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%f')
  shutil.copytree(final,w/'revisions'/('layout-'+stamp))
 final.mkdir(exist_ok=True);records=[]
 for x in pages:
  im=Image.new('RGB',(W,H),cfg['background']);dr=ImageDraw.Draw(im)
  dr.rectangle((12,12,W-13,H-13),outline=cfg.get('frame_color','#a6a49b'),width=1)
  for j,line in enumerate(x['lines']):
   tw=dr.textlength(line,font=font);dr.text(((W-tw)/2,36+j*line_step),line,font=font,fill=cfg['accent']if j==len(x['lines'])-1 else cfg['ink'],stroke_width=0)
  raw=w/'raw'/f"{x['page']:02}.png"
  with Image.open(raw)as source: art=ImageOps.contain(source.convert('RGB'),box)
  im.paste(art,((W-art.width)//2,top))
  mark=ImageFont.truetype(str(inside(cfg['font'])),26)
  dr.text((W/2-dr.textlength('画小漫',font=mark)/2,H-58),'画小漫',font=mark,fill=cfg['accent'])
  out=final/f"{x['page']:02}.png";im.save(out)
  records.append({'page':x['page'],'file':out.name,'sha256':sha(out),'raw_sha256':sha(raw)})
 save(final/'manifest.json',{'plan_sha256':sha(w/'plan.json'),'files':records,'layout':{'font_size':72,'line_step':line_step,'top':top,'frame':12},'scope':'Layout/file records, not actual visual approval'})
 return {'rendered':len(pages),'status':'needs_actual_review'}
def check(work):
 from PIL import Image
 w=workpath(work);p=read(w/'plan.json');pages=validate_plan(p);n=len(pages)
 sr=p.get('story_review',{});must(sr.get('status')=='passed' and sr.get('manual_read')is True,'Actual script reading required')
 for k in ('default_belief','mechanism','boundary'):must(text(sr.get('depth_review',{}).get(k)),'Missing depth reasoning '+k)
 tr=sr.get('depth_review',{}).get('transfer_test',{});must(text(tr.get('different_context'))and text(tr.get('application')),'Record transfer test')
 chain=sr.get('depth_review',{}).get('evidence_chain',[]);must(len(chain)>=2,'Need page-specific observation/inference evidence')
 for c in chain:must(c.get('pages')and all(type(i)is int and 1<=i<=n for i in c['pages'])and text(c.get('observation'))and text(c.get('inference')),'Invalid depth evidence')
 budget=sr.get('page_budget',{});must(budget.get('page_count')==n and all(text(budget.get(k))for k in ('why_this_length','merge_check','expansion_check')),'Actual page budget/reasons required')
 hooks=sr.get('hook_candidates',[]);must(len(hooks)>=3 and len({tuple(h.get('lines',[]))for h in hooks})==len(hooks),'Three distinct written hook candidates required')
 selected=[h for h in hooks if h.get('id')==sr.get('selected_hook_id')];must(len(selected)==1 and selected[0].get('lines')==pages[0]['lines'],'Selected hook must match cover')
 beats=sr.get('beats',[]);must([b.get('page')for b in beats]==list(range(1,n+1)) and all(all(text(b.get(k))for k in ('reader_gain','next_reason','deletion_cost'))for b in beats),'Review every page gain/reason/deletion cost')
 d=read(LEDGER);r=read(w/'topic_review.json')
 must(r.get('status')=='passed' and r.get('manual_read')is True and reviewed_topics(d,r,p) and r.get('difference_evidence'),'Actual complete topic comparison required')
 must(any(x.get('id')==p['id']for x in d['works']),'Work not registered')
 mf=w/'final/manifest.json';m=read(mf);must(m['plan_sha256']==sha(w/'plan.json')and len(m['files'])==n,'Stale layout manifest')
 prompts=read(w/'prompts.json');pr=prompts.get('pages',[])
 must([x.get('page')for x in pr]==list(range(1,n+1)),'Record adopted generation prompt for every page')
 for x in m['files']:
  i=x['page'];out=w/'final'/x['file'];raw=w/'raw'/f'{i:02}.png'
  must(sha(out)==x['sha256']and sha(raw)==x['raw_sha256'],'Final/raw file changed')
  with Image.open(out)as im:must(im.size==(1086,1448),'Final dimensions wrong')
  q=pr[i-1];must(q.get('adopted')is True and text(q.get('prompt')) and q.get('tool')and q.get('output_sha256')==sha(raw),'Missing true generation evidence')
  refs=q.get('input_refs',[]);must(refs,'Record actual input references')
  for ref in refs:must(sha(inside(ref['path']))==ref['sha256'],'Reference hash mismatch')
 rv=read(w/'review.json');must(rv.get('status')=='passed'and rv.get('actual_images_viewed')is True,'Actual final large-image review required')
 must(rv.get('plan_sha256')==sha(w/'plan.json')and rv.get('manifest_sha256')==sha(mf),'Review hash stale')
 rows=rv.get('pages',[]);must([x.get('page')for x in rows]==list(range(1,n+1)),'Review every final page')
 for row in rows:
  must(row.get('sha256')==sha(w/'final'/f"{row['page']:02}.png")and text(row.get('observation'))and text(row.get('physical_evidence')),'Actual per-page evidence missing')
 transitions=rv.get('transitions',[]);must([(x.get('from'),x.get('to'))for x in transitions]==[(i,i+1)for i in range(1,n)]and all(text(x.get('observation'))for x in transitions),'Review each adjacent transition')
 for key in ('depth','hook','payoff','anatomy','physical','continuity','typography','novelty'):
  c=rv.get('criteria',{}).get(key,{});must(isinstance(c,dict)and c.get('status')=='passed'and text(c.get('evidence')),'Actual criterion missing '+key)
 must(all(x.get('status')=='closed'and text(x.get('resolution'))for x in rv.get('defects',[])),'Unresolved defects')
 report={'status':'file_and_record_checks_passed','scope':'Evidence structure and hashes only; not automatic semantic/visual proof, platform or music approval','plan_sha256':sha(w/'plan.json'),'manifest_sha256':sha(mf),'pages':m['files'],'published':False}
 save(w/'checksums.json',report);return report
def mark(work):
 w=workpath(work);check(w);p=read(w/'plan.json');d=read(LEDGER);before=sha(LEDGER)
 row=next(x for x in d['works']if x['id']==p['id']);row['status']='candidate_unpublished';row['published']=False
 row['visual_world']=p.get('visual_world',{})
 topic(d,p['source_topic_id'])['status']='candidate_unpublished';update_ledger(d,before)
 return {'work':p['id'],'status':'candidate_unpublished','scope':'Not published to Douyin'}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('action',choices=['doctor','queue','claim','new','render','check','mark-candidate']);ap.add_argument('target',nargs='?');ap.add_argument('--worker',default='dot');ap.add_argument('--date',default=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).date().isoformat());a=ap.parse_args()
 if a.action=='doctor':out=doctor()
 elif a.action=='queue':out=[{k:t.get(k)for k in ('id','title','status','claimed_by')}for t in read(LEDGER)['topics']if (t.get('series_id')or DEFAULT_SERIES)==ACTIVE_SERIES]
 elif a.action=='claim':out=claim(a.target,a.worker)
 elif a.action=='new':out=new(a.target,a.worker,a.date)
 elif a.action=='render':out=render(a.target)
 elif a.action=='check':out=check(a.target)
 else:out=mark(a.target)
 print(json.dumps(out,ensure_ascii=True))
if __name__=='__main__':
 try:main()
 except (ValueError,FileNotFoundError,KeyError,StopIteration)as e:
  print(json.dumps({'error':str(e)},ensure_ascii=True),file=sys.stderr);sys.exit(1)
