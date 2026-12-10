"""Isolated synthetic checks only; no generation or genuine visual approval."""
from pathlib import Path
import copy,importlib.util,json,shutil,tempfile
P=Path(__file__).resolve().parents[1]
sp=importlib.util.spec_from_file_location('cloud_engine',P/'07_工具/engine.py')
e=importlib.util.module_from_spec(sp);sp.loader.exec_module(e)
from PIL import Image
tests=[]
def ok(name):tests.append(name)
def fail(name,fn):
 try:fn()
 except ValueError:ok(name);return
 raise AssertionError('Unexpected acceptance: '+name)
e.doctor();ok('assets_and_dependency')
legacy={'ARCHIVE-FIXTURE-A','ARCHIVE-FIXTURE-B'}
archive={'count':len(legacy),'ids_sha256':e.dedup_ids_sha256(legacy)}
active={'dedup_baseline':archive,'topics':[{'id':'OWN'},{'id':'OTHER'}],'works':[{'id':'FIRST'},{'id':'W-OWN'},{'id':'LATER'}]}
own={'id':'W-OWN','source_topic_id':'OWN'}
ids=['OTHER','FIRST']
assert e.reviewed_topics(active,{'compared_ids':ids,'archive_review':archive},own)
assert e.reviewed_topics(active,{'compared_ids':ids+sorted(legacy)},own)
assert not e.reviewed_topics(active,{'compared_ids':['OTHER'],'archive_review':archive},own)
assert not e.reviewed_topics(active,{'compared_ids':ids,'archive_review':dict(archive,count=0)},own)
assert not e.reviewed_topics(active,{'compared_ids':ids+sorted(legacy),'archive_review':archive},own)
assert not e.reviewed_topics(active,{'compared_ids':ids+['ARCHIVE-FIXTURE-A']},own)
ok('public_ledger_dedup_and_legacy_review')

base=P/'_test_tmp';base.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory(prefix='fixture-',dir=base)as t:
 root=Path(t).resolve();assert root.is_relative_to(base.resolve())
 for rel in ['config.json','05_模板/单作品/plan.json','05_模板/单作品/review.json','05_模板/单作品/发布说明.md','05_模板/单作品/prompts.template.json','02_资产库/04_字体/FONT-YOZAI-MEDIUM-V1/font.ttf','02_资产库/04_字体/FONT-YOZAI-MEDIUM-V1/OFL.txt','02_资产库/01_人物/CHAR-XIAOYAN-YOUNG-V2/reference.png','02_资产库/01_人物/CHAR-XIAOYAN-YOUNG-V2/profile.json']:
  out=root/rel;out.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(P/rel,out)
 e.ROOT=root;e.LEDGER=root/'01_全局规则/作品选题总台账.json'
 e.save(e.LEDGER,{'history':[],'prior_manuscript_topics':[],'topics':[{'id':'TEST-001','title':'隔离测试不是作品','reader_problem':'合成测试的主题，绝不作为实际选题','central_claim':'合成测试的判断，绝不作为实际审阅','mechanism':'合成测试的机制，绝不当作事实','boundary':'合成测试的边界，不提供真实效果保证','status':'draft_available','claimed_by':None}], 'works':[]})
 e.claim('TEST-001','fixture');ok('claim')
 fail('reject_repeated_claim',lambda:e.claim('TEST-001','other'))
 result=e.new('TEST-001','fixture','2026-12-10');w=root/result['work'];ok('create_draft_only')
 fail('reject_path_escape',lambda:e.inside('../outside'))
 plan=e.read(w/'plan.json')
 for n in (8,10,12):
  plan['pages']=[{'page':i,'lines':['这是合成结构测试，','不是实际发布作品。'],'scene':'Synthetic fixture with no genuine art or visual approval.'}for i in range(1,n+1)]
  e.validate_plan(plan);ok('accept_dynamic_'+str(n))
 p=copy.deepcopy(plan);p['pages']=p['pages'][:7];fail('reject_under_eight',lambda:e.validate_plan(p))
 p=copy.deepcopy(plan);p['pages'][0]['lines']=['主角名字是小砚','这是公开正文。'];fail('reject_internal_public_name',lambda:e.validate_plan(p))
 plan['pages']=plan['pages'][:8];e.save(w/'plan.json',plan)
 fail('reject_missing_raw_images',lambda:e.render(w))
 for i in range(1,9):Image.new('RGB',(16,16),(i*20,40,60)).save(w/'raw'/f'{i:02}.png')
 e.render(w);ok('render_synthetic_eight')
 with Image.open(w/'final/01.png')as im:assert im.size==(1086,1448)
 ok('actual_final_dimensions')
 fail('reject_unread_script',lambda:e.check(w))
 sr=plan['story_review'];sr.update(status='passed',manual_read=True,selected_hook_id='H1')
 sr['hook_candidates']=[{'id':'H1','lines':plan['pages'][0]['lines']},{'id':'H2','lines':['合成测试第二种切口','仅验证结构并非作品']},{'id':'H3','lines':['合成测试第三种切口','仅验证结构并非作品']}]
 sr['depth_review']={'default_belief':'合成测试默认理解不是正式脚本','mechanism':'合成测试机制不是事实证明','boundary':'合成测试边界不是实际创作判断','transfer_test':{'different_context':'合成测试的另一情境并非真实应用','application':'合成测试的迁移方式并非真实作品'},'evidence_chain':[{'pages':[2],'observation':'合成测试观察不是实际看图','inference':'合成测试推断不是内容通过'},{'pages':[3],'observation':'合成测试观察不是实际看图','inference':'合成测试推断不是内容通过'}]}
 sr['page_budget']={'page_count':8,'why_this_length':'合成结构样本不是实际页数论证','merge_check':'合成删并字段不是实际编辑记录','expansion_check':'合成扩展字段不是实际编辑记录'}
 sr['beats']=[{'page':i,'reader_gain':f'第{i}页独立合成增量不是实际审阅','next_reason':'合成字段不代表真实翻页效果','deletion_cost':'合成字段不代表实际删页分析'}for i in range(1,9)]
 e.save(w/'plan.json',plan);e.render(w);ok('rerender_preserves_old_layout')
 assert list((w/'revisions').iterdir())
 e.save(w/'topic_review.json',{'status':'passed','manual_read':True,'compared_ids':[],'difference_evidence':['Isolated synthetic no-other-topics fixture']})
 cfg=e.read(root/'config.json');ref=cfg['character']
 e.save(w/'prompts.json',{'pages':[{'page':i,'tool':'synthetic-fixture-not-imagegen','prompt':'Synthetic color block fixture, not generated artwork or an actual production prompt.','input_refs':[{'path':ref,'sha256':e.sha(root/ref)}],'adopted':True,'output_sha256':e.sha(w/'raw'/f'{i:02}.png')}for i in range(1,9)]})
 mf=w/'final/manifest.json'
 review={'status':'passed','actual_images_viewed':True,'plan_sha256':e.sha(w/'plan.json'),'manifest_sha256':e.sha(mf),'pages':[{'page':i,'sha256':e.sha(w/'final'/f'{i:02}.png'),'observation':'Synthetic evidence for a color block, not actual visual approval.','physical_evidence':'Synthetic schema evidence only, no real character scene was examined.'}for i in range(1,9)],'transitions':[{'from':i,'to':i+1,'observation':'Synthetic adjacent-row schema, not genuine art inspection.'}for i in range(1,8)],'criteria':{k:{'status':'passed','evidence':'Synthetic record only; this is not production art or real approval.'}for k in ('depth','hook','payoff','anatomy','physical','continuity','typography','novelty')},'defects':[]}
 e.save(w/'review.json',review);e.check(w);ok('complete_synthetic_evidence_schema')
 bad=copy.deepcopy(review);bad['pages'][0]['physical_evidence']='';e.save(w/'review.json',bad);fail('reject_missing_page_evidence',lambda:e.check(w))
 bad=copy.deepcopy(review);bad['defects']=[{'status':'open','resolution':''}];e.save(w/'review.json',bad);fail('reject_open_defect',lambda:e.check(w))
 bad=copy.deepcopy(review);bad['manifest_sha256']='stale';e.save(w/'review.json',bad);fail('reject_stale_review_hash',lambda:e.check(w))
 e.save(w/'review.json',review);out=w/'final/01.png';saved=out.read_bytes();out.write_bytes(saved+b'changed');fail('reject_changed_final_png',lambda:e.check(w));out.write_bytes(saved)
 e.mark(w);assert e.read(e.LEDGER)['works'][0]['published']is False;ok('candidate_is_not_published')
print(json.dumps({'tests':len(tests),'all_passed':True,'names':tests,'scope':'Isolated synthetic schema/layout checks. No actual generated work or visual approval. No dot runtime verified.'},ensure_ascii=True))
