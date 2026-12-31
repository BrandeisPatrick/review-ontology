"""Optional offline UI check. Needs Playwright (Apache 2.0) and Chromium (BSD and third-party licences).
Only artificial data is used. No snapshots or private inputs.
"""
from pathlib import Path
import os
import shutil
import sys
import tempfile
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parent))
import prepare_review as r
from check_replies import check_replies
os.environ['TMPDIR']=str(r.m.ROOT/'.git')
tempfile.tempdir=None
assert (r.m.ROOT/'.git').is_dir()
src=r.render([('contracts_finder',[('Reference ABC','07654321987','-42')]),('payments',[('Payment','01234567890',' includes fake'),('Example','1','a'),('Example','2','b')] )],[(f'Fictional Supplier {i} <img src=fail> & Co','artificial label') for i in range(321)])
with sync_playwright() as pl:
    browser=pl.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--disable-background-networking'])
    for w,h in [(1230,880),(375,760),(320,650)]:
        page=browser.new_page(viewport={'width':w,'height':h},offline=True)
        page.set_default_timeout(2500)
        events=[];errors=[]
        page.on("request",lambda e:events.append(e.resource_type))
        page.on("pageerror",lambda e:errors.append(e.name))
        page.set_content(src)
        def safe():
            assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
            assert page.locator('img').count()==0
            result=page.locator('#result').input_value()
            assert all(word not in result for word in ['Fictional','Reference','01234567890','07654321987','Payment','Supplier','fake'])
        safe()
        assert page.locator('#reviewed').is_disabled()
        assert page.locator('#result').input_value()==''
        page.get_by_label('Review P01').select_option('check')
        page.get_by_label('Review P02').select_option('clear')
        page.get_by_label('Review P03').select_option('clear')
        page.get_by_label('Review P04').select_option('clear')
        page.locator('#next').click()
        assert page.locator('tbody tr:visible').count()==20
        page.get_by_label('Review N002').select_option('mask')
        page.get_by_label('Review N003').select_option('check')
        page.locator('#reviewed').click()
        assert page.locator('#stats').inner_text()=='6 / 325 checked'
        assert '18 remaining' in page.locator('#reviewed').inner_text()
        page.locator('#reviewed').click()
        assert page.locator('#stats').inner_text()=='24 / 325 checked'
        page.locator('#undo').click()
        assert page.locator('#stats').inner_text()=='6 / 325 checked'
        assert 'Mask 1 · N002' in page.locator('#result').input_value()
        assert 'Unsure 2 · P01, N003' in page.locator('#result').input_value()
        safe()
        partial=page.locator('#result').input_value()
        assert 'Incomplete' in partial
        assert check_replies(src, r.VERSION, partial).counts()['Pending'] == 319
        page.evaluate('''() => {
            const mark=document.querySelector('#reviewed'), next=document.querySelector('#next');
            for(let i=0; i<17;i++){mark.click();mark.click(); if(!next.disabled)next.click()}
        }''')
        safe()
        assert page.locator('#stats').inner_text()=='325 / 325 checked'
        assert 'Clear 322 · P02–P04, N001, N004–N321' in page.locator('#result').input_value()
        assert '3 open' in page.locator('#open').inner_text()
        assert 'Unsure 2 · P01, N003' in page.locator('#result').input_value()
        checked=check_replies(src,r.VERSION,partial,page.locator('#result').input_value())
        assert checked.outstanding() == ('P01','N002','N003')
        assert not errors and not events
        print(w,'synthetic coverage, privacy and flag preservation passed')
        page.close()
    browser.close()
