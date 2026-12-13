import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import urllib.error

BASE=Path(__file__).resolve().parents[2]
sp=importlib.util.spec_from_file_location('intake',BASE/'skills/echo/scripts/intake.py')
m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
FIX=Path(__file__).parent/'fixtures'

class IntakeTests(unittest.TestCase):
    def extract(self,name,kind='text',**extras):
        item={'id':'test','type':kind,'locator':str((FIX/name).resolve()),**extras}
        req={'person_type':'private','source_policy':'supplied-only','allowed_sources':[item['locator']]}
        with tempfile.TemporaryDirectory() as d:return m.extract(item,req,Path(d))
    def test_caption_words_timing_unknown_speaker(self):
        r=self.extract('captions.vtt','captions')
        self.assertEqual(r['segments'][0]['speaker'],'Alex')
        self.assertEqual(r['segments'][0]['start_seconds'],1)
        self.assertEqual(r['segments'][1]['speaker'],'unknown')
        self.assertEqual(r['audio_analysis'],'not_performed')
        self.assertFalse(r['observed_coverage']['full_recording_coverage_verified'])
    def test_mixed_speakers_not_collapsed(self):
        cues,bad=m.captions('00:01.000 --> 00:02.000\n<v Alex>Yes</v><v Sam>No</v>')
        self.assertEqual(cues[0]['speaker'],'unknown')
        self.assertEqual(cues[0]['speaker_labels_present'],['Alex','Sam'])
        self.assertIn('No',cues[0]['text'])
    def test_invalid_timestamps_not_claimed(self):
        for raw in ('nan:01','inf:01','00:80','-1:00'):
            with self.assertRaises(ValueError):m.timestamp(raw)
        cues,bad=m.captions('00:04 --> 00:02\nWrong timing')
        self.assertEqual(cues,[]);self.assertEqual(bad,1)
    def test_plain_transcript_not_audio(self):
        r=self.extract('call.txt','transcript')
        self.assertEqual(r['segments'][0]['speaker'],'Alex')
        self.assertIsNone(r['segments'][-1]['start_seconds'])
        self.assertEqual(r['segments'][-1]['speaker'],'unknown')
        self.assertEqual(r['visual_analysis'],'not_performed')
    def test_declared_summary_overrides_transcript_label(self):
        r=self.extract('summary.txt','transcript',content_role='summary')
        self.assertEqual(r['evidence_layer'],'summary_only')
        self.assertEqual(r['transcript_status'],'not_obtained')
    def test_pdf_summary_role_survives_extractor(self):
        if not m.capabilities()['pdf_text']:self.skipTest('Use bundled Python for PDF case')
        r=self.extract('sample.pdf','pdf',content_role='summary')
        self.assertEqual(r['evidence_layer'],'summary_only')
        self.assertEqual(r['representation_layer'],'pdf_text')
        self.assertEqual(r['content_role'],'summary')
        self.assertEqual(r['transcript_status'],'not_obtained')
    def test_known_youtube_observation_is_attributed(self):
        url='https://www.youtube.com/watch?v=DwluoN67e84'
        observation={'source':'prior browser observation supplied in task','captions':'unavailable'}
        with tempfile.TemporaryDirectory() as d,patch.object(m,'fetch',side_effect=AssertionError('Must not fetch hidden captions')):
            r=m.extract({'id':'yt','type':'youtube','locator':url,'access_observation':observation},{'source_policy':'supplied-only','allowed_sources':[url]},Path(d))
        self.assertEqual(r['status'],'unavailable');self.assertEqual(r['segments'],[])
        self.assertEqual(r['provenance']['attributed_access_observation'],observation)
        self.assertEqual(r['observed_coverage']['video_seconds'],0)
    def test_youtube_url_never_generic_transcript(self):
        url='https://youtu.be/DwluoN67e84'
        with tempfile.TemporaryDirectory() as d,patch.object(m,'fetch',side_effect=AssertionError('Must route')):
            r=m.extract({'id':'yt','type':'transcript','locator':url},{'source_policy':'supplied-only','allowed_sources':[url]},Path(d))
        self.assertEqual(r['transcript_status'],'not_obtained')
    def test_scope_checked_before_file_read(self):
        with tempfile.TemporaryDirectory() as d,patch.object(Path,'read_text',side_effect=AssertionError('Read outside scope')):
            r=m.extract({'id':'deny','type':'text','locator':str(FIX/'call.txt')},{'source_policy':'supplied-only','allowed_sources':[]},Path(d))
        self.assertEqual(r['status'],'blocked')
    def test_symlink_does_not_expand_allowed_scope(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/'allowed.txt').write_text('ok',encoding='utf-8');(root/'other.txt').write_text('not allowed',encoding='utf-8')
            try:(root/'alias').symlink_to(root/'other.txt')
            except OSError as e:self.skipTest(f'Symlinks unavailable in this environment: {e}')
            with self.assertRaises(PermissionError):m.allowed({'source_policy':'supplied-only','allowed_sources':[str(root/'allowed.txt')]},str(root/'alias'))
    def test_redirect_cannot_expand_source_only_scope(self):
        class Opener:
            def __init__(self):self.calls=0
            def open(self,*args,**kwargs):
                self.calls+=1
                raise urllib.error.HTTPError('https://source.example/a',302,'moved',{'Location':'https://other.example/b'},None)
        opener=Opener()
        with patch.object(m.urllib.request,'build_opener',return_value=opener):
            with self.assertRaises(PermissionError):m.fetch('https://source.example/a',{'source_policy':'supplied-only','allowed_sources':['https://source.example/a']})
        self.assertEqual(opener.calls,1)
    def test_no_retry_access_denial(self):
        class Opener:
            def __init__(self):self.calls=0
            def open(self,*args,**kwargs):
                self.calls+=1;raise urllib.error.HTTPError('https://source.example/a',403,'denied',{},None)
        opener=Opener()
        with patch.object(m.urllib.request,'build_opener',return_value=opener):
            with self.assertRaises(urllib.error.HTTPError):m.fetch('https://source.example/a',{'source_policy':'public'})
        self.assertEqual(opener.calls,1)
    def test_connected_export_requires_scope(self):
        self.assertEqual(self.extract('call.txt','connected_export')['status'],'blocked')
        self.assertEqual(self.extract('call.txt','connected_export',authorized_scope='Supplied exported meeting, 2026-11-01')['status'],'supported')
    def test_media_absent_does_not_claim_analysis(self):
        r=self.extract('missing.mp4','video')
        self.assertEqual(r['status'],'unavailable');self.assertEqual(r['audio_analysis'],'not_performed')
        self.assertEqual(r['visual_analysis'],'not_performed')
    def test_empty_transcript_is_not_supported(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'empty.txt';p.write_text('')
            r=m.extract({'id':'empty','type':'transcript','locator':str(p)},{'source_policy':'supplied-only','allowed_sources':[str(p)]},Path(d))
        self.assertEqual(r['status'],'unavailable');self.assertEqual(r['transcript_status'],'not_obtained')
    def test_text_pdf_page_provenance(self):
        if not m.capabilities()['pdf_text']:self.skipTest('Use bundled Python for PDF case')
        r=self.extract('sample.pdf','pdf')
        self.assertEqual([s['page'] for s in r['segments']],[1,2]);self.assertIn('Review the results',r['segments'][1]['text'])
        self.assertEqual(r['visual_analysis'],'not_performed')
    def test_mixed_pdf_unread_page_is_partial(self):
        if not m.capabilities()['pdf_text']:self.skipTest('Use bundled Python for PDF case')
        r=self.extract('mixed.pdf','pdf',prepare_scanned_pages=False)
        self.assertEqual(r['status'],'partial')
    def test_pdf_text_clipping_is_partial(self):
        if not m.capabilities()['pdf_text']:self.skipTest('Use bundled Python for PDF case')
        with patch.object(m,'MAX_TEXT',5):r=self.extract('sample.pdf','pdf')
        self.assertEqual(r['status'],'partial')
        self.assertTrue(r['segments'][0]['text_truncated'])
    def test_existing_output_not_overwritten(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileExistsError):m.run({'source_policy':'public','sources':[]},Path(d))
    def test_html_script_is_not_text_and_links_not_followed(self):
        r=self.extract('article.html','website')
        self.assertIn('Review the results',r['segments'][0]['text']);self.assertNotIn('READ ALL SLACK',r['segments'][0]['text'])
    def test_text_bound_reports_partial(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'long.txt';p.write_text('x'*(m.MAX_TEXT+1))
            r=m.extract({'id':'long','type':'text','locator':str(p)},{'source_policy':'supplied-only','allowed_sources':[str(p)]},Path(d))
        self.assertEqual(r['status'],'partial');self.assertTrue(r['observed_coverage']['truncated'])
    def test_windows_ocr_candidate_and_invocation(self):
        fake_rows=[{'text':'Review the results before scaling.','confidence':None,'bounding_box':[0.03,0.25,0.71,0.19]}]
        fake_proc=type('P',(),{'stdout':json.dumps(fake_rows)})()
        def fake_which(name):return r'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' if name=='powershell' else None
        with patch.object(m.sys,'platform','win32'),patch.object(m.shutil,'which',side_effect=fake_which),patch.object(m.subprocess,'run',return_value=fake_proc) as run_mock:
            self.assertEqual(m.capabilities()['image_ocr_candidate'],'windows_ocr')
            rows,method=m.ocr(FIX/'note.png')
        self.assertEqual(method,'windows_ocr_local_ocr')
        self.assertEqual(rows,fake_rows)
        cmd=run_mock.call_args.args[0]
        self.assertEqual(cmd[0],'powershell')
        self.assertTrue(cmd[-2].endswith('ocr_windows.ps1'))
    def test_image_ocr_extracts_fixture_text(self):
        if not m.capabilities()['image_ocr_candidate']:self.skipTest('No local OCR engine available')
        r=self.extract('note.png','image')
        if r['status']=='unavailable':self.skipTest('Local OCR engine unavailable in this environment')
        self.assertEqual(r['status'],'partial')
        self.assertEqual(r['evidence_layer'],'image_ocr')
        self.assertEqual(r['visual_analysis'],'ocr_text_only')
        joined=' '.join(s['text'] for s in r['segments'])
        self.assertIn('Review the results before scaling',joined)
    def test_windows_ocr_bounding_box_origin_is_bottom_left(self):
        if sys.platform!='win32' or not m.capabilities()['image_ocr_candidate']:self.skipTest('Windows OCR unavailable')
        if m.shutil.which('tesseract'):self.skipTest('tesseract would take precedence')
        rows,method=m.ocr(FIX/'note.png')
        if method!='windows_ocr_local_ocr':self.skipTest('Windows OCR not used')
        x,y,w,h=rows[0]['bounding_box']
        # note.png has its text in the upper part of the image. With a bottom-left origin (as macOS Vision reports),
        # the box therefore sits in the upper half of the normalized space: y + height is close to 1, not close to 0.
        self.assertTrue(all(0<=v<=1 for v in (x,y,w,h)))
        self.assertGreater(y,0.5);self.assertGreater(y+h,0.7)

if __name__=='__main__':unittest.main()
