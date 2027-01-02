from pathlib import Path
from zipfile import ZipFile
import copy,json,unittest
from igfb_agent.copa_do_brasil_semifinal_acceptance import EXPECTED,YEARS,RECEIPT,ZIP,load_accepted_copa_semifinals,reconcile
from igfb_agent.copa_do_brasil_semifinal_documentary import build_semifinal_review
from igfb_agent.m07_accepted_results_audit import audit_batch
from igfb_agent.scoring import Result
from igfb_agent.public_export import build_public_data
ROOT=Path(__file__).resolve().parents[1]
class CopaSemiAcceptance(unittest.TestCase):
 def setUp(self):
  d=ROOT/'docs/evidence';self.r=json.loads((d/RECEIPT).read_bytes());c=json.loads((ROOT/'config/observatory.json').read_text());self.cat={x['id']:x for x in c['clubs']};self.src={x['id']:x['url'] for x in c['sources']};self.doc=build_semifinal_review()
  with ZipFile(d/ZIP) as z:self.raw={y:z.read(f'rsssf-cbr{y}.html') for y in YEARS}
 def check(self):return reconcile(self.r,self.doc,self.cat,self.src,self.raw)
 def test_all_74(self):
  r=load_accepted_copa_semifinals();self.assertEqual(len(r),74);self.assertEqual({(x.year,x.club) for x in r},{(year,club) for year,clubs in EXPECTED.items() for club in clubs})
 def test_wrong_phase_or_missing_source(self):
  self.doc['editions'].pop()
  with self.assertRaises(ValueError):self.check()
 def test_archive_hash(self):
  self.raw[1994]+=b'x'
  with self.assertRaises(ValueError):self.check()
 def test_original_vs_extracted(self):
  self.r['sources'][0]['original']=False
  with self.assertRaises(ValueError):self.check()
 def test_wrong_team(self):
  self.r['semifinalists']['1994'][1]='ceara'
  with self.assertRaises(ValueError):self.check()
 def test_shootout_2015(self):
  self.r['penalties_orientation_exceptions']['2015_palmeiras']='flipped'
  with self.assertRaises(ValueError):self.check()
 def test_wrong_identity_linhares(self):
  self.r['isolated_links']['1994']['canonical_id']='linhares_fc'
  with self.assertRaises(ValueError):self.check()
 def test_ipatinga_scoped(self):
  self.r['isolated_links']['2006']['scope']='global_alias'
  with self.assertRaises(ValueError):self.check()
 def test_wrong_uf(self):
  self.cat['quinze_novembro_campo_bom']['state']='SC'
  with self.assertRaises(ValueError):self.check()
 def test_canonical_audit_two_eliminated_and_finalists(self):
  y=2025;eid=f'copa_do_brasil:{y}'
  rr=[x for x in load_accepted_copa_semifinals() if x.year==y]
  final=[Result('corinthians',y,'copa_do_brasil','champion','ev-a',True,eid),Result('vasco',y,'copa_do_brasil','runner_up','ev-b',True,eid)]
  ids={'corinthians','vasco','cruzeiro','fluminense'}
  self.assertEqual(audit_batch([],rr+final,ids)['internal_approved'],4)
  with self.assertRaisesRegex(ValueError,'dois eliminados'):audit_batch([],rr[:1]+final,ids)
  with self.assertRaisesRegex(ValueError,'finalistas aceitos'):audit_batch([],rr,ids)
  with self.assertRaisesRegex(ValueError,'repetido'):audit_batch([],rr+rr[:1]+final,ids)
 def test_public_still_closed(self):
  p=build_public_data(current_year=2026);self.assertEqual(p['manifest.json']['approved_results'],54);self.assertEqual(p['ranking.json']['ranking'],[]);self.assertFalse(p['ranking.json']['publication_authorized'])
  c={x['id']:x for x in p['clubs.json']['clubs']};self.assertEqual(len(c),145)
  self.assertNotIn('linhares_fc',c)
  for cid in ('linhares_esporte_clube_es','quinze_novembro_campo_bom'):
   self.assertIsNone(c[cid]['score']);self.assertIsNone(c[cid]['crest'])
