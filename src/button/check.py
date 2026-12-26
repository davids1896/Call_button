from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[2]/'hardware'/'圆形版'
with sync_playwright() as p:
    b=p.chromium.launch(args=['--enable-unsafe-swiftshader'])
    page=b.new_page(viewport=dict(width=1200,height=795))
    errors=[]
    page.on("pageerror",lambda x:errors.append(str(x)))
    page.on("console",lambda x:errors.append(x.text[:350]) if x.type=='error' else None)
    page.goto((root/'椰岛按钮.html').as_uri())
    print('loading',errors)
    page.wait_for_function("typeof ready!=='undefined'&&ready", timeout=15000)
    for i in [0,1,2,3]:
        page.locator('nav button').nth(i).click()
        assert page.evaluate('mode')==i
        assert page.evaluate('Object.values(objs).filter(m=>m.visible).length')==[15,15,12,9][i]
        if i<2:
            page.screenshot(path=root/['外观预览.png','分解预览.png'][i])
    page.locator('#push').click()
    assert page.evaluate('mode')==0
    page.wait_for_function('hold===0')
    page.set_viewport_size(dict(width=390,height=840))
    assert page.evaluate('document.documentElement.scrollWidth<=390')
    print(errors)
    assert not errors
    b.close()
