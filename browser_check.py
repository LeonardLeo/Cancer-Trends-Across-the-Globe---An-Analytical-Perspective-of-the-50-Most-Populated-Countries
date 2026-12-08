import base64,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
root=Path("results").resolve()
d=json.loads((root/"atlas.json").read_text())
print("ATLAS_NUMBERS "+json.dumps({"max_within":max(d["relationships"],key=lambda x:abs(x["within"]))|{"countries":[]}, "obesity":next(x for x in d["relationships"] if x["factor"]=="Obesity_%" and x["outcome"]=="Prevalence")|{"countries":[]}}),flush=True)
with sync_playwright() as p:
    browser=p.chromium.launch()
    for device,w,h in [("desktop",1366,900),("mobile",390,844)]:
        page=browser.new_page(viewport={"width":w,"height":h})
        errors=[]
        page.on("pageerror",lambda error:errors.append(str(error)))
        page.route("http**/*",lambda route:route.abort())
        page.goto((root/"atlas.html").as_uri())
        expect(page.locator("#coverage-strip")).to_contain_text("160,000")
        for view in ("coverage","relationships","quality"):
            page.locator(f'[data-view="{view}"]').click()
            expect(page.locator(".view:not([hidden])")).to_have_count(1)
            if view=="coverage":
                expect(page.locator("#matrix button")).to_have_count(50)
                page.locator("#filter-0").select_option("United Kingdom")
                n=sum(c[4] for c in d["cells"] if c[0]=="United Kingdom")
                expect(page.locator("#coverage-strip")).to_contain_text(f"{n:,}")
                page.locator("#matrix button").first.click()
                expect(page.locator("#matrix button[aria-pressed=true]")).to_have_count(1)
                page.locator("#reset").click()
                expect(page.locator("#coverage-strip")).to_contain_text("160,000")
                page.locator("#next").click()
                assert not page.locator("#prev").is_disabled()
                page.locator("#prev").click()
            if view=="relationships":
                expect(page.locator("#rel-table tr")).to_have_count(16)
                page.locator("#factor").select_option("Family_History_%")
                page.locator("#outcome").select_option("Incidence")
                q=next(x for x in d["relationships"] if x["factor"]=="Family_History_%" and x["outcome"]=="Incidence")
                expect(page.locator("#rel-strip")).to_contain_text(f'{q["pooled"]:.4f}')
                page.locator("#rel-country").select_option("United Kingdom")
                expect(page.locator("#country-chart circle")).to_have_count(51)
                page.locator("#factor").select_option("Obesity_%")
                page.locator("#outcome").select_option("Prevalence")
            if view=="quality":
                expect(page.locator("#audit-grid")).to_contain_text("20,389")
                expect(page.locator("#geo")).to_contain_text("13")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),(device,view)
            assert not errors,errors
            page.evaluate("document.activeElement.blur();window.scrollTo(0,0)")
            shot=page.screenshot(full_page=True,type="jpeg",quality=85)
            (root/f"atlas_{device}_{view}.jpg").write_bytes(shot)
            enc=base64.b64encode(shot).decode()
            for i in range(0,len(enc),6000):print(f"CANCER_SHOT_{device}_{view}_{i//6000} "+enc[i:i+6000],flush=True)
        page.close()
    browser.close()
print("CANCER_BROWSER_PASS")
