from pathlib import Path
from playwright.sync_api import sync_playwright
from shutil import which

with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=which('chromium'))
    page=browser.new_page(viewport=dict(width=1050,height=760))
    page.set_content('<main></main>')
    page.add_script_tag(path=str(Path('custom_components/ipark_panel/ipark-panel.js').resolve()))
    page.evaluate("""()=>{
      window.requests=[]
      window.loadCardHelpers=async()=>({createCardElement(c){
        requests.push(c.entity)
        return document.createElement("div")
      }})
      window.panel=document.createElement("ipark-panel")
      document.body.append(panel)
      panel.setConfig({entry_camera:"camera.ipark_playground_1"})
      window.h={states:{},entities:{},services:{}}
      for(let i=1;i<=4;i++){
        const id='camera.ipark_playground_'+i
        h.states[id]={entity_id:id,state:'idle',attributes:{friendly_name:id}}
      }
      panel.hass=h
    }""")
    page.locator("button").filter(has_text="카메라").first.click()
    assert page.evaluate('requests.length')==0
    for i in range(1,5):
        page.locator("button").filter(has_text=f"놀이터 {i}").click()
        assert page.evaluate("requests.at(-1)")==f'camera.ipark_playground_{i}'
        assert page.evaluate("panel.viewer.children.length")==1
    page.evaluate("Object.defineProperty(document,'hidden',{value:true});panel.render()")
    assert page.evaluate('panel.player===null')
    browser.close()
    print('Playground tests OK')
