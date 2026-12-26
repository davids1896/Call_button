from playwright.sync_api import sync_playwright
from pathlib import Path
root=Path(__file__).resolve().parent.parent
with sync_playwright() as p:
    b=p.chromium.launch()
    q=b.new_page(viewport={'width':1200,'height':820})
    errors=[]
    q.on('pageerror',lambda e: errors.append(str(e)))
    q.on('console',lambda m: errors.append(m.text[:160]) if m.type=='error' else None)
    q.goto((root/'demo'/'按键模拟.html').as_uri())
    for i,how in enumerate(['click','dblclick','long']):
        btn=q.locator('#pad')
        if i<2: getattr(btn,how)()
        else: btn.click(delay=1260)
        q.wait_for_timeout(980)
        print(q.locator('#msg').text_content())
        assert ['想你','抱抱','声音'][i] in q.locator('#msg').text_content()
        if i==0:q.screenshot(path=root/'demo/样机模拟.png')
        q.locator('.respond button').nth(i).click()
        assert '已回信' in q.locator('#msg').text_content()
    q.set_viewport_size({'width':375,'height':810})
    q.locator('#offline').check()
    btn.click()
    q.wait_for_timeout(950)
    assert '断网' in q.locator('#state').text_content()
    assert q.evaluate('document.documentElement.scrollWidth<=innerWidth')
    q.goto((root/'demo'/'四芯接线.html').as_uri())
    q.locator('button[data-mode=wire]').click()
    assert q.locator('#ik-wiring').is_visible()
    assert 'GPIO32' in q.locator('#ik-wiring').text_content()
    q.locator('button[data-mode=assembly]').click()
    assert q.locator('#ik-assembly').is_visible()
    print(errors)
    assert not errors
    b.close()
