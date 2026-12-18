"""Run with Python Playwright and Chromium. No real HA instance or network."""
from pathlib import Path
from shutil import which
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=which("chromium"), headless=True)
    page = browser.new_page(viewport={"width": 390, "height": 830})
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.set_content('<main></main>')
    page.add_script_tag(path=str(Path(__file__).resolve().parents[1] /
                                 'custom_components/ipark_panel/ipark-panel.js'))
    page.evaluate("""() => {
      window.created=[]
      window.loadCardHelpers=async()=>({createCardElement(config){
        created.push(config)
        const el=document.createElement("div")
        el.dataset.camera=config.entity
        el.textContent="시험 영상"
        return el
      }})
      window.h={states:{},entities:{},services:{},callService(){throw Error("unexpected service")}}
      for(const [id,platform] of [["camera.entry","mjpeg"],["camera.b","onvif"],["camera.c","agent_dvr"]]){
        h.states[id]={entity_id:id,state:"idle",attributes:{friendly_name:id}}
        h.entities[id]={platform}
      }
      window.card=document.createElement("ipark-panel")
      window.editor=document.createElement("ipark-panel-editor")
      editor.addEventListener("config-changed", e=>{
        card.setConfig(e.detail.config)
        editor.setConfig(e.detail.config)
      })
      for(const c of [card,editor]) {
        c.setConfig({})
        c.hass=h
        document.querySelector("main").append(c)
      }
    }""")
    video = page.locator('[data-camera]')
    def current(want):
        assert video.evaluate_all("els=>els.map(e=>e.dataset.camera)") == ([want] if want else [])
    current(None)
    selector = page.locator("select").last
    assert selector.locator('option').count() == 3
    selector.select_option("camera.entry")
    current("camera.entry")
    assert page.evaluate("created[0].camera_view") == "live"
    page.get_by_text("에너지", exact=True).click()
    page.evaluate("card.hass={...h}")
    assert page.evaluate("created.length") == 1
    page.get_by_text("현관 영상 숨기기 ×").click()
    page.evaluate("card.hass={...h}")
    current(None)
    page.get_by_text("현관 보기", exact=True).click()
    current("camera.entry")
    for state in ("unavailable", "unknown", "idle"):
        page.evaluate("s=>{h.states['camera.entry'].state=s;card.hass=h}",state)
        current("camera.entry" if state=="idle" else None)
    page.get_by_text("카메라",exact=True).click()
    page.locator('button[title="camera.b"]').click()
    current("camera.b")
    page.get_by_text("제어",exact=True).click()
    current("camera.entry")
    for hidden in (True,False):
        page.evaluate("""x=>{
          Object.defineProperty(document,'hidden',{configurable:true,value:x})
          document.dispatchEvent(new Event('visibilitychange'))
        }""",hidden)
        current(None if hidden else "camera.entry")
    page.locator("input[type=checkbox]").first.uncheck()
    current(None)
    assert selector.input_value() == ""
    page.evaluate("card.setConfig({entry_camera:'camera.c'})")
    current(None)
    page.evaluate("card.setConfig({entry_camera:'camera.entry',cameras:['camera.b']})")
    current(None)
    page.evaluate("""()=>{
      window.loadCardHelpers=()=>new Promise(resolve=>window.later=resolve)
      card.setConfig({entry_camera:'camera.entry'})
      card.remove()
      later({createCardElement(){throw Error("stale request")}})
    }""")
    assert page.evaluate("card.player===null && !card.viewer.firstChild")
    assert not errors,errors
    page.evaluate('''()=>{
      for(const type of ["motion","occupancy","door"]){
        const entity_id="binary_sensor.test_"+type
        h.states[entity_id]={entity_id,state:"off",attributes:{device_class:type}}
      }
      card.setConfig({})
      editor.setConfig({})
      document.body.append(card)
      card.hass=h
      window.previousCount=created.length
    }''')
    motion = page.get_by_label("현관 앞 복도 움직임 센서",exact=False)
    status = page.locator("ipark-panel header [role=status]")
    assert motion.locator("option").count()==3 and status.count()==0
    motion.select_option("binary_sensor.test_occupancy")
    for value,label in [("off","감지 없음"),("on","움직임 감지"),("unavailable","센서 상태 확인 필요"),("unknown","센서 상태 확인 필요")]:
        page.evaluate("s=>{h.states['binary_sensor.test_occupancy'].state=s; card.hass=h}",value)
        assert status.inner_text()=="현관 앞 복도 · "+label
    page.evaluate("delete h.states['binary_sensor.test_occupancy'];card.hass=h;editor.hass=h")
    assert status.inner_text().endswith("센서 상태 확인 필요")
    motion.select_option("")
    assert status.count()==0 and page.evaluate("previousCount===created.length")
    assert not errors, errors
    print('Entry camera and motion UI OK')
    browser.close()
