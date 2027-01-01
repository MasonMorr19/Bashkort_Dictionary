"""Isolated regression checks for Bashkort_Dictionary draft PR #8 candidate."""
import collections, contextlib, csv, io, json, re, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent if HERE.name=='tests' else HERE
# Run in repository tests/ or directly in an isolated candidate scratch copy.
MODULE_DIR=ROOT/'bashkir_memory_palace_enhanced_app'/'modules'
DATA_FILE='./components/memory-palace/data.ts'
if not MODULE_DIR.is_dir():
    MODULE_DIR=ROOT/'after'
    DATA_FILE='./after/data.ts'
sys.path.insert(0,str(MODULE_DIR))
from memory_palace_ufa import MemoryPalaceUfa, VocabularyWord, get_default_palace
class CandidateTests(unittest.TestCase):
    def setUp(self):
        self.p=get_default_palace()
    def test_counts_and_duplicates(self):
        stats=self.p.palace_stats()
        self.assertEqual((stats['total_stations'],stats['total_vocabulary'],stats['verified_words'],stats['unverified_words'],stats['cross_station_words']),(18,204,160,44,9))
        keys=[(s.id,w.bashkir) for s in self.p.stations for w in s.vocabulary_words]
        self.assertEqual(len(keys),len(set(keys)))
        for station,word in [('congress_hall','хоҡуҡ'),('lala_tulpan_mosque','мәсет')]:
            matches=[w for w in self.p.get_station(station).vocabulary_words if w.bashkir==word]
            self.assertEqual(len(matches),1)
            self.assertFalse(matches[0].verified)
        word=next(w for w in self.p.get_station('lala_tulpan_mosque').vocabulary_words if w.bashkir=='мәсет')
        self.assertIn('The mosque itself',word.mnemonic)
        self.assertIn('Sacred architecture',word.mnemonic)
    def test_bridge_links_and_walk_order(self):
        for bw in self.p.get_cross_station_words():
            actual={s.id for s in self.p.stations if any(w.bashkir==bw['bashkir'] for w in s.vocabulary_words)}
            self.assertGreaterEqual(len(actual),2)
            self.assertEqual(set(bw['stations']),actual)
        for layer,count in [('ufa_city',12),('belaya_river',6),('both',18)]:
            selected=[s for s in self.p.stations if layer=='both' or s.layer==layer]
            vocab=[w for s in selected for w in s.vocabulary_words]
            with contextlib.redirect_stdout(io.StringIO()):
                walk=self.p.walk_palace(layer=layer)
            self.assertIn(f'Stations in route: {count}  |  Vocabulary: {len(vocab)}  |  Unverified: {sum(not w.verified for w in vocab)}',walk)
        with self.assertRaises(ValueError): self.p.walk_palace(layer='invalid')
    def test_unreviewed_defaults(self):
        self.assertFalse(VocabularyWord('TEST').verified)
        self.assertFalse(VocabularyWord.from_dict({'bashkir':'TEST'}).verified)
        self.assertTrue(VocabularyWord.from_dict({'bashkir':'TEST','verified':True}).verified)
        self.assertFalse(VocabularyWord.from_dict({'bashkir':'TEST','verified':'true'}).verified)
        self.assertTrue(self.p.add_vocabulary('congress_hall','TEST',english_word='fixture'))
        self.assertFalse(self.p.find_word('TEST')[0][1].verified)
        self.assertFalse(self.p.add_vocabulary('congress_hall','TEST',verified=True))
    def test_search_and_exports(self):
        self.assertGreater(len(self.p.find_word('mosque')),0)
        self.assertEqual(len(self.p.export_to_knightlab_json()['storymap']['slides']),19)
        self.assertEqual(len(self.p.export_to_knightlab_json(layer='ufa_city')['storymap']['slides']),13)
        self.assertEqual(len(self.p.export_to_knightlab_json(layer='belaya_river')['storymap']['slides']),7)
        features=self.p.export_to_arcgis_geojson()['features']
        self.assertEqual(len(features),18)
        self.assertTrue(all(-180<=f['geometry']['coordinates'][0]<=180 and -90<=f['geometry']['coordinates'][1]<=90 for f in features))
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'vocabulary.csv'
            self.assertEqual(self.p.export_to_csv(str(path)),204)
            with path.open(encoding='utf-8') as f: self.assertEqual(len(list(csv.DictReader(f))),204)
            snapshot=Path(tmp)/'palace.json'
            self.p.save(str(snapshot))
            recovered=MemoryPalaceUfa.load(str(snapshot))
            self.assertEqual(recovered.to_dict(),self.p.to_dict())
    @unittest.skipUnless(shutil.which("node"), "Node required for TypeScript parity")
    def test_python_typescript_parity(self):
        version=subprocess.check_output(["node", "--version"], text=True).strip()
        match=re.match(r"v(\d+)\.(\d+)", version)
        if not match or tuple(map(int, match.groups())) < (22, 6):
            self.skipTest("Node >= 22.6 required for TypeScript type stripping")
        # TS uses type-only import; Node evaluates the actual data module.
        data=json.loads(subprocess.check_output(['node','--experimental-strip-types','--input-type=module','-e',f"import {{defaultPalaceData as d}} from '{DATA_FILE}'; console.log(JSON.stringify(d));"], cwd=ROOT))
        pykeys=collections.Counter((s.id,w.bashkir,w.transliteration,w.russian,w.english,w.mnemonic,w.verified) for s in self.p.stations for w in s.vocabulary_words)
        tskeys=collections.Counter((s['id'],w['bashkir'],w['transliteration'],w['russian'],w['english'],w['mnemonic'],w['verified']) for s in data['stations'] for w in s['vocabulary'])
        self.assertEqual(pykeys,tskeys)
        self.assertEqual(set(s.id for s in self.p.stations),set(s['id'] for s in data['stations']))
        self.assertEqual({x['bashkir']:set(x['stations']) for x in self.p.get_cross_station_words()}, {x['bashkir']:set(x['stations']) for x in data['bridgeWords']})
        self.assertEqual(data['walkOrders']['ufa_city'],self.p._UFA_WALK_ORDER)
        self.assertEqual(data['walkOrders']['belaya_river'],self.p._BELAYA_WALK_ORDER)
if __name__=='__main__': unittest.main(verbosity=2)
