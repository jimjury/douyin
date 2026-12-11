"""Mao cartoon adapter. Shared ledger, dedicated character/config and real source/pose evidence."""
from pathlib import Path
import argparse,datetime,importlib.util,json,sys
SERIES=Path(__file__).resolve().parents[1]
ROOT=SERIES.parents[1]
SID='HXM-MAO-CARTOON-V1'
def base_engine():
 sp=importlib.util.spec_from_file_location('mao_shared_engine',ROOT/'07_工具/engine.py')
 e=importlib.util.module_from_spec(sp);sp.loader.exec_module(e)
 e.ACTIVE_SERIES=SID
 original_read=e.read
 def read(p):
  if Path(p).resolve()==(ROOT/'config.json').resolve():return original_read(SERIES/'config.json')
  return original_read(p)
 e.read=read;return e
def sources(e):
 return {s['id']:s for s in e.read(SERIES/'01_来源/原著核验索引.json')['sources']}
def new(e,tid,worker,date):
 result=e.new(tid,worker,date);w=e.workpath(result['work'])
 d=e.read(e.LEDGER);stamp=e.sha(e.LEDGER);t=e.topic(d,tid);s=sources(e)[t['primary_source_id']]
 plan=e.read(w/'plan.json');plan.update(series_id=SID,character_id='CHAR-XIAOHE-CARTOON-V1',narrative_mode='multi_scene_explanatory_visual_metaphors',primary_source={'id':s['id'],'title':s['title'],'url':s['url'],'volume':s['volume'],'date':s['date'],'locator':t['source_locator']})
 e.save(w/'plan.json',plan)
 e.save(w/'source_review.json',{'status':'pending','manual_read':False,'plan_sha256':None,'primary_source_id':s['id'],'source_url':s['url'],'source_locator':t['source_locator'],'original_context_note':'','paraphrase_note':'','modern_application_note':'','limits_note':'','quote_mode':'no_direct_quotes','direct_quotes':[]})
 e.save(w/'mao_pose_review.json',{'status':'pending','manifest_sha256':None,'pages':[],'scope':'Actual observations only; not generated from prompts.'})
 row=next(x for x in d['works']if x['id']==plan['id']);row['series_id']=SID;row['character_id']=plan['character_id']
 e.update_ledger(d,stamp);return result
def source_gate(e,w):
 p=e.read(w/'plan.json');e.must(p.get('series_id')==SID and p.get('character_id')=='CHAR-XIAOHE-CARTOON-V1','Wrong Mao character')
 e.must(p.get('narrative_mode')=='multi_scene_explanatory_visual_metaphors','Design a coherent explanatory multi-scene issue')
 z=p.get('primary_source',{});cat=sources(e);e.must(z.get('id')in cat,'Source absent from checked catalog')
 s=cat[z['id']];e.must(z.get('url')==s['url'],'Source URL differs from checked catalog; review new source explicitly')
 r=e.read(w/'source_review.json')
 e.must(r.get('status')=='passed'and r.get('manual_read')is True,'Actually read source/context and record review')
 e.must(r.get('plan_sha256')==e.sha(w/'plan.json'),'Source-to-script review stale')
 e.must(r.get('primary_source_id')==z['id']and r.get('source_url')==s['url'],'Source review does not match plan')
 for k in ('source_locator','original_context_note','paraphrase_note','modern_application_note','limits_note'):e.must(e.text(r.get(k)),'Missing original/paraphrase/application distinction: '+k)
 e.must(r.get('quote_mode')in ('no_direct_quotes','verified_short_quotes'),'Quote mode missing')
 if r['quote_mode']=='no_direct_quotes':e.must(not r.get('direct_quotes'),'No-quote review contains quotations')
 else:
  e.must(r.get('direct_quotes'),'Actual quote list required')
  for q in r['direct_quotes']:
   e.must(q.get('checked')is True and q.get('text')and q.get('source_url')==s['url']and q.get('locator'),'Record actual quote verification; never invent quotations')
 return p
def check(e,work):
 w=e.workpath(work);p=source_gate(e,w)
 pose=e.read(w/'mao_pose_review.json');e.must(pose.get('status')=='passed'and pose.get('manifest_sha256')==e.sha(w/'final/manifest.json'),'Mao whole-body observations missing/stale')
 rows=pose.get('pages',[]);n=len(p['pages']);e.must([r.get('page')for r in rows]==list(range(1,n+1)),'Observe every Mao page')
 keys=('head_neck','shoulders_arms','torso_pelvis','knees_feet','ground_support','hand_object_contact','gaze_object_orientation')
 for r in rows:
  e.must(r.get('sha256')==e.sha(w/'final'/f"{r['page']:02}.png"),'Mao body review PNG changed')
  for k in keys:e.must(e.text(r.get(k)),'Actual Mao pose observation missing '+k)
 prompts=e.read(w/'prompts.json')['pages'];cfg=e.read(ROOT/'config.json');ref=cfg['character'];expected=e.sha(ROOT/ref)
 for pg,q in zip(p['pages'],prompts):
  if pg.get('protagonist_visible',True):
   e.must(any(x.get('path')==ref and x.get('sha256')==expected for x in q.get('input_refs',[])),'Actually input the exact Mao reference on character pages')
 return e.check(w)
def main():
 a=argparse.ArgumentParser();a.add_argument('action',choices=['doctor','queue','claim','new','render','check','mark-candidate']);a.add_argument('target',nargs='?');a.add_argument('--worker',default='dot-mao');a.add_argument('--date',default=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).date().isoformat());v=a.parse_args();e=base_engine()
 if v.action=='doctor':out=e.doctor()
 elif v.action=='queue':out=[{k:x.get(k)for k in ('id','title','status','claimed_by')}for x in e.read(e.LEDGER)['topics']if x.get('series_id')==SID]
 elif v.action=='claim':out=e.claim(v.target,v.worker)
 elif v.action=='new':out=new(e,v.target,v.worker,v.date)
 elif v.action=='render':
  w=e.workpath(v.target);source_gate(e,w);out=e.render(w)
 elif v.action=='check':out=check(e,v.target)
 else:
  check(e,v.target);out=e.mark(v.target)
 print(json.dumps(out,ensure_ascii=True))
if __name__=='__main__':
 try:main()
 except (ValueError,FileNotFoundError,KeyError,StopIteration)as err:
  print(json.dumps({'error':str(err)},ensure_ascii=True),file=sys.stderr);sys.exit(1)
