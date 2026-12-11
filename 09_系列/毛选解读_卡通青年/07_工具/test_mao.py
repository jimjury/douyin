"""Isolated Mao adapter checks; not production art or original-source approval."""
from pathlib import Path
import importlib.util,json,shutil,tempfile
ROOT=Path(__file__).resolve().parents[3]
SERIES=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('mao_adapter',SERIES/'07_工具/engine.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
tests=[]
def ok(n):tests.append(n)
def reject(n,f):
 try:f()
 except ValueError:ok(n);return
 raise AssertionError('Unexpected acceptance: '+n)
tmp=ROOT/'_test_tmp';tmp.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory(prefix='mao-',dir=tmp)as folder:
 r=Path(folder).resolve();assert r.is_relative_to(tmp.resolve())
 for rel in ['07_工具/engine.py','config.json','05_模板/单作品/plan.json','05_模板/单作品/review.json','05_模板/单作品/prompts.template.json','05_模板/单作品/发布说明.md','02_资产库/04_字体/FONT-YOZAI-MEDIUM-V1/font.ttf','02_资产库/04_字体/FONT-YOZAI-MEDIUM-V1/OFL.txt','02_资产库/01_人物/CHAR-XIAOYAN-YOUNG-V2/reference.png','02_资产库/01_人物/CHAR-XIAOYAN-YOUNG-V2/profile.json']:
  o=r/rel;o.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/rel,o)
 rs=r/'09_系列/毛选解读_卡通青年'
 for rel in ['config.json','01_来源/原著核验索引.json','00_系列规则/人物设定.json','02_资产/人物/CHAR-XIAOHE-CARTOON-V1/reference.png']:
  o=rs/rel;o.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(SERIES/rel,o)
 m.ROOT=r;m.SERIES=rs;e=m.base_engine()
 d={'topics':[{'id':'MAO-DOT-TEST','series_id':m.SID,'title':'合成毛选测试不是作品','status':'draft_available','claimed_by':None,'reader_problem':'合成结构问题不是真实选题','central_claim':'合成结构观点不是真实内容','mechanism':'合成机制不当作原著原意','boundary':'合成范围不当作效果保证','primary_source_id':'S01','source_locator':'合成定位只测试字段不作引用核验'},{'id':'DOT-TEST','title':'主系列合成测试','status':'draft_available'}],'works':[]}
 e.save(e.LEDGER,d)
 e.doctor();ok('mao_character_and_font_available')
 reject('mao_rejects_main_topic',lambda:e.topic(d,'DOT-TEST'))
 root_spec=importlib.util.spec_from_file_location('root_route',r/'07_工具/engine.py');root_engine=importlib.util.module_from_spec(root_spec);root_spec.loader.exec_module(root_engine)
 reject('root_rejects_mao_topic',lambda:root_engine.topic(d,'MAO-DOT-TEST'))
 e.claim('MAO-DOT-TEST','test-mao');out=m.new(e,'MAO-DOT-TEST','test-mao','2026-12-11');w=r/out['work'];p=e.read(w/'plan.json')
 assert p['character_id']=='CHAR-XIAOHE-CARTOON-V1'and p['series_id']==m.SID and p['primary_source']['id']=='S01';ok('new_uses_mao_character_and_source')
 p['pages']=[{'page':i,'lines':['这是合成结构测试，','不是实际发布作品。'],'scene':'Synthetic fixture, no artwork or real source approval.'}for i in range(1,9)];e.save(w/'plan.json',p)
 reject('root_rejects_mao_plan',lambda:root_engine.validate_plan(p));e.validate_plan(p);ok('mao_accepts_own_plan_route')
 reject('source_unread_blocks_production_layout',lambda:m.source_gate(e,w))
 sr=e.read(w/'source_review.json');sr.update(status='passed',manual_read=True,plan_sha256=e.sha(w/'plan.json'))
 for k in ('original_context_note','paraphrase_note','modern_application_note','limits_note'):sr[k]='Synthetic fixture field, not actual source reading or approved interpretation.'
 e.save(w/'source_review.json',sr);m.source_gate(e,w);ok('source_schema_complete_synthetic')
 bad=dict(sr);bad['source_url']='https://example.invalid';e.save(w/'source_review.json',bad);reject('reject_wrong_source_url',lambda:m.source_gate(e,w))
 bad=dict(sr);bad['direct_quotes']=[{'text':'invented'}];e.save(w/'source_review.json',bad);reject('reject_quotes_in_noquote_mode',lambda:m.source_gate(e,w))
 bad=dict(sr);bad['plan_sha256']='stale';e.save(w/'source_review.json',bad);reject('reject_stale_source_review',lambda:m.source_gate(e,w))
 e.save(w/'source_review.json',sr)
 from PIL import Image
 for i in range(1,9):Image.new('RGB',(16,16),(i*20,30,40)).save(w/'raw'/f'{i:02}.png')
 e.render(w);manifest=e.read(w/'final/manifest.json');assert manifest['layout']['line_step']==89;ok('mao_layout_keeps_89_line_step')
 reject('missing_actual_pose_observations_blocks',lambda:m.check(e,w))
 pose={'status':'passed','manifest_sha256':e.sha(w/'final/manifest.json'),'pages':[{'page':i,'sha256':e.sha(w/'final'/f'{i:02}.png'),**{k:'Synthetic record for a color block only; no real pose examined.'for k in ('head_neck','shoulders_arms','torso_pelvis','knees_feet','ground_support','hand_object_contact','gaze_object_orientation')}}for i in range(1,9)]};e.save(w/'mao_pose_review.json',pose)
 ref=e.read(r/'config.json')['character'];e.save(w/'prompts.json',{'pages':[{'page':i,'input_refs':[{'path':ref,'sha256':e.sha(r/ref)}]}for i in range(1,9)]})
 shared=e.check;e.check=lambda work:{'scope':'Stub only after specialized gates; root gate covered by separate suite'}
 m.check(e,w);ok('seven_observations_and_exact_mao_reference')
 pp=e.read(w/'prompts.json');pp['pages'][0]['input_refs']=[];e.save(w/'prompts.json',pp)
 reject('reject_missing_mao_reference_input',lambda:m.check(e,w))
 pp['pages'][0]['input_refs']=[{'path':ref,'sha256':e.sha(r/ref)}];e.save(w/'prompts.json',pp)
 pose['pages'][0]['ground_support']='';e.save(w/'mao_pose_review.json',pose)
 reject('reject_empty_ground_support_observation',lambda:m.check(e,w))
print(json.dumps({'tests':len(tests),'all_passed':True,'names':tests,'scope':'Isolated synthetic source/route/pose records and layout; no real generation, source reading, visual approval or dot runtime is claimed.'},ensure_ascii=True))
