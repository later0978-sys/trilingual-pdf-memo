"""Run with Python, Playwright and Edge. No real model, desktop or personal database."""
import tempfile
import threading
from pathlib import Path
from unittest.mock import patch

from playwright.sync_api import expect, sync_playwright
import library
import server


def exercise(page):
    def button(name):
        return page.get_by_role('button', name=name, exact=True)

    def confirm():
        page.click('#ai')
        button('確認並填入').click()

    def empty():
        assert not any(page.evaluate('Object.values(fields())'))
        assert not page.locator('tr.selected').count()
        expect(page.locator('#heading')).to_have_text('新增詞彙')
        expect(page.locator('#en')).to_be_focused()

    page.fill('#en', 'apple')
    page.click('#ai')
    expect(button('確認並填入')).to_be_visible()
    assert page.is_disabled('#save') and not page.input_value('#zh')
    button('捨棄').click()
    assert not page.input_value('#zh')
    confirm()
    assert page.input_value('#zh') == '蘋果'
    page.fill('#en', 'orange')
    assert page.evaluate('fields()') == dict(en='orange', zh='', ja='', kana='', category='')
    page.click('#save')
    expect(page.locator('#msg')).to_contain_text('請填寫')
    assert page.input_value('#en') == 'orange'
    assert not library.rows()

    for en in ('apple', 'orange'):
        page.fill('#en', en)
        confirm()
        page.click('#save')
        expect(page.locator('#msg')).to_contain_text('已新增')
        empty()
    assert [w['en'] for w in library.rows()] == ['apple', 'orange']

    page.fill('#en', 'Where is the station?')
    page.click('#translate')
    expect(page.locator('.translation-item')).to_have_count(2)
    assert not page.input_value('#zh') and not page.input_value('#ja')
    button('翻譯下一句').click()
    empty()

    page.locator('tbody tr').first.click()
    before = page.evaluate('fields()')
    page.click('#translate')
    button('日文').click()
    expect(page.locator('.translation-item')).to_have_count(2)
    assert page.evaluate('fields()') == before
    assert len(library.rows()) == 2
    page.fill('#en', 'apples')
    page.click('#save')
    expect(page.locator('tr.selected')).to_contain_text('apples')
    assert [w['en'] for w in library.rows()] == ['apples', 'orange']


def run():
    def fake_model(prompt, source, targets, limit):
        if source.get('en') == 'orange':
            values = dict(zh='柳橙', ja='オレンジ', kana='おれんじ', category='水果')
        elif source.get('en') == 'Where is the station?':
            assert targets == ['zh', 'ja']
            values = dict(zh='車站在哪裡？', ja='駅はどこですか？')
        else:
            if source.get('ja'):
                assert source == {'ja': 'りんご'} and targets == ['zh', 'en']
            values = dict(zh='蘋果', en='apple', ja='りんご', kana='りんご', category='水果')
        return {key: values[key] for key in targets}

    with tempfile.TemporaryDirectory() as directory:
        db = Path(directory) / 'test.sqlite'
        with (patch.object(library, 'DB', db), patch.object(server, 'DB', db),
              patch.object(library, 'extract', return_value=[]),
              patch.object(server, 'generate', fake_model), patch.object(server, 'qwen', return_value='test'),
              server.ThreadingHTTPServer(('127.0.0.1', 0), server.Handler) as http,
              patch.object(server, 'port', http.server_port), sync_playwright() as pw):
            library.initialize()
            thread = threading.Thread(target=http.serve_forever, daemon=True)
            thread.start()
            try:
                browser = pw.chromium.launch(channel='msedge', headless=True)
                page = browser.new_page()
                page.goto(f'http://127.0.0.1:{http.server_port}/')
                page.wait_for_load_state('networkidle')
                exercise(page)
                browser.close()
            finally:
                http.shutdown()
                thread.join()


if __name__ == '__main__':
    run()
    print('Editor checks passed.')
