// Only repair the displayed location. Do not change the event or its history.
function iparkLocation(raw, eventType){
  const location=typeof raw==="string"?raw.trim():""
  if(location==="異쒖감")return "출차"
  if(/^�[가-힣]감$/u.test(location)&&eventType==="entered")return "입차 (추정)"
  if(location.includes("�"))return "위치 판독 불가"
  return location
}

function iparkCameras(h,config){
  const ids=Array.isArray(config.cameras)?config.cameras:Object.keys(h.states)
  return [...new Set(ids)].filter(id=>typeof id==="string"&&/^camera\.[a-z0-9_]+$/.test(id)
    &&h.states[id]&&!["agent_dvr","agentdvr"].includes(h.entities?.[id]?.platform))
}

class IParkPanel extends HTMLElement {
  static getStubConfig(){return {type:"custom:ipark-panel",title:"아이파크"}}
  static getConfigElement(){return document.createElement("ipark-panel-editor")}
  constructor(){super();this.attachShadow({mode:"open"})
    this.viewer=document.createElement("div")
    this.body=document.createElement("div")
    this.shadowRoot.append(this.viewer)
    this.shadowRoot.append(this.body)
    this.tab="제어"}
  setConfig(c){this.c=c;this.render()}
  getCardSize(){return this.selected?15:10}
  disconnectedCallback(){this.closeCamera()}
  closeCamera(){
    this.selected=null
    this.player=null
    this.viewer.innerHTML=""
    this.last=null
  }
  async openCamera(id){
    this.closeCamera()
    this.selected=id
    this.render()
    if(this.selected!==id)return
    const box=document.createElement("ha-card")
    this.viewer.append(box)
    const close=document.createElement("button")
    close.textContent="영상 닫기 ×"
    close.style.cssText="width:100%;padding:12px;color:var(--primary-text-color);background:var(--secondary-background-color);border:0;cursor:pointer"
    close.onclick=()=>{this.closeCamera();this.render()}
    box.append(close)
    const status=document.createElement("div")
    status.textContent="카메라 연결 중…"
    box.append(status)
    try{
      const helpers=await window.loadCardHelpers()
      if(this.viewer.firstChild!==box)return
      const player=helpers.createCardElement({type:"picture-entity",entity:id,camera_view:"live",show_state:false,tap_action:{action:"more-info"}})
      player.hass=this.h
      this.player=player
      status.textContent=""
      box.append(player)
    }catch{
      status.textContent="영상 카드를 열지 못했어요. 아래 상세 보기를 눌러 주세요."
    }
  }
  set hass(h){this.h=h;this.render()}
  render(){
    const h=this.h,c=this.c,r=this.body
    if(!h||!c)return
    const cameras=iparkCameras(h,c)
    if(this.selected&&(!cameras.includes(this.selected)||h.states[this.selected].state==="unavailable"||this.tab!=="카메라"))this.closeCamera()
    if(this.player)this.player.hass=h
    const cameraInfo=cameras.map(id=>[id,h.states[id].attributes.friendly_name,h.states[id].state])
    const names=["제어","에너지","외출설정","자동차","방문자","택배","커뮤니티","관리사무소"]
    const groups=Object.fromEntries([...names,"E/V","공동현관","기타"].map(k=>[k,[]]))
    const manual=c.groups||{},seen=new Set()
    for(const [key,ids] of Object.entries(manual)){
      if(!Object.hasOwn(groups,key)||!Array.isArray(ids))continue
      for(const id of ids)if(h.states[id]&&!seen.has(id)){groups[key].push(id);seen.add(id)}
    }
    for(const [id,e] of Object.entries(h.entities||{})){
      if(seen.has(id)||!h.states[id]||!/^bestin($|_)/.test(e.platform||""))continue
      if(c.entry_id&&e.config_entry_id!==c.entry_id)continue
      const a=h.states[id].attributes,t=id+" "+(a.friendly_name||""),d=id.split(".")[0]
      const key=d==="button"&&a.device_type==="lobby"?"공동현관":
        d==="button"&&/^elevator(:up)?$/.test(a.device_type)?"E/V":
        d==="button"&&!a.device_type&&/elevat|엘리베이터|승강기|lift/i.test(t)?"E/V":
        d==="alarm_control_panel"||/외출|away_mode/i.test(t)?"외출설정":
        d==="event"&&(a.device_type==="car"||Object.hasOwn(a,"plate"))?"자동차":
        /차량|입차|출차|자동차|vehicle|parking|\bcar_|_car\b|_car_/i.test(t)?"자동차":
        /택배|parcel|delivery/i.test(t)?"택배":/방문자|visitor/i.test(t)?"방문자":
        ["light","switch","fan","climate","cover","lock","valve","water_heater","select","number"].includes(d)?"제어":
        /energy|hems|사용량|전력|가스량|수도|온수|평균|usage|consumption/i.test(t+" "+a.device_class)?"에너지":"기타"
      groups[key].push(id)
    }
    const w=h.states[c.weather]||Object.values(h.states).find(x=>x.entity_id.startsWith("weather."))
    const sig=JSON.stringify([c,this.tab,this.selected,cameraInfo,w,groups,Object.values(groups).flat().map(i=>h.states[i]),Object.keys(h.services.notify||{})])
    if(sig===this.last)return
    this.last=sig
    r.innerHTML='<style>:host{display:block}ha-card{padding:16px;overflow:hidden}header{padding:20px;border-radius:18px;background:linear-gradient(115deg,#10334c,#156c80);color:white;margin-bottom:12px}strong{font-size:21px}small{display:block;opacity:.8;font-size:12px;line-height:1.6;margin-top:4px;overflow-wrap:anywhere}.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-bottom:8px}.pair{grid-template-columns:1fr 1fr}button{font:inherit;font-weight:600;cursor:pointer;border:none;color:var(--primary-text-color);background:var(--secondary-background-color);padding:13px 5px;border-radius:14px;min-height:60px;overflow-wrap:anywhere}button:hover,button.active{background:#12677b;color:white}ha-icon{display:block;margin:0 auto 7px}.row{display:flex;align-items:center;justify-content:space-between;width:100%;margin:6px 0;text-align:left;padding:10px 14px;gap:10px}.row small{text-align:right}h3{margin:18px 0 8px}p{line-height:1.55;font-size:14px}aside{color:var(--error-color);overflow-wrap:anywhere}</style><ha-card></ha-card>'
    const card=r.querySelector("ha-card")
    const add=(p,tag,txt,cl)=>{const el=document.createElement(tag);if(txt!=null)el.textContent=txt;if(cl)el.className=cl;p.append(el);return el}
    const head=add(card,"header")
    add(head,"strong",c.title||"아이파크  ·  우리 집")
    const a=w?.attributes||{}
    add(head,"small",[a.temperature!=null?a.temperature+(a.temperature_unit||"°C"):"",a.humidity!=null?"습도 "+a.humidity+"%":"",a.wind_speed!=null?"풍속 "+a.wind_speed+(a.wind_speed_unit||""):""].filter(Boolean).join("   ·   ")||"날씨 정보 없음")
    const choose=k=>{this.tab=k;this.render()}
    const btn=(p,label,icon,hint,fn,active=false)=>{
      const b=add(p,"button",null,active?"active":"")
      if(icon)add(b,"ha-icon").setAttribute("icon","mdi:"+icon)
      add(b,"span",label);add(b,"small",hint);b.onclick=fn;return b
    }
    const top=add(card,"div",null,"grid pair"),grid=add(card,"div",null,"grid")
    const icons=["elevator","door","tune","lightning-bolt","walk","car","account-group","package-variant-closed","message-text","phone"]
    const app=async k=>{
      const service=(c.tablet_notify||"").replace(/^notify\./,"")
      const err=msg=>{r.querySelector("aside").textContent=msg}
      if(!service.startsWith("mobile_app_")||!h.services.notify?.[service])return err("카드 편집에서 갤탭을 선택해 주세요.")
      if(!confirm("등록된 갤탭에서 스마트홈 2.0을 실행할까요? 앱에서 직접 ‘"+k+"’ 메뉴를 눌러 주세요."))return
      try{await h.callService("notify",service,{message:"command_launch_app",data:{package_name:"com.mobiletalk.valley"}});err("앱 실행 요청을 보냈어요. 갤탭에서 확인해 주세요.")}catch(e){err(e.message||"앱 실행 요청 실패")}
    }
    ;["E/V","공동현관",...names].forEach((k,i)=>{
      const n=groups[k].length,phone=k==="관리사무소"&&/^[0-9+-]{5,18}$/.test(c.phone||"")
      const external=!n&&(k==="공동현관"||i>=6)
      btn(i<2?top:grid,i===0?"엘리베이터":k,icons[i],phone?"전화 앱":external?"공식 앱":n?(k==="E/V"?"호출 선택":n+"개 연결"):"연결 확인",()=>phone?location.assign("tel:"+c.phone):external?app(k):choose(k),!external&&this.tab===k)
    })
    btn(card,"카메라","cctv",cameras.length?cameras.length+"개 · 선택해서 보기":"연결 안내",()=>choose("카메라"),this.tab==="카메라").classList.add("row")
    add(card,"aside").setAttribute("role","status")
    if(groups["기타"].length)btn(card,"기타 센서",null,groups["기타"].length+"개",()=>choose("기타"),this.tab==="기타").classList.add("row")
    add(card,"h3",this.tab==="E/V"?"엘리베이터 호출":this.tab)
    if(this.tab==="카메라"){
      if(!cameras.length)add(card,"p","설정 → 기기 및 서비스에서 MJPEG IP Camera, ONVIF 또는 Generic Camera로 카메라를 직접 등록하세요. 카드 편집에서 표시할 카메라도 확인하세요.")
      for(const id of cameras){
        const s=h.states[id],name=s.attributes.friendly_name||id
        const info=()=>this.dispatchEvent(new CustomEvent("hass-more-info",{bubbles:true,composed:true,detail:{entityId:id}}))
        const active=id===this.selected,offline=s.state==="unavailable"
        const b=btn(card,name,null,offline?"연결 끊김":active?"상세 보기":"영상 보기",active||offline?info:()=>this.openCamera(id),active)
        b.classList.add("row")
        b.title=id
      }
      add(card,"small","한 번에 한 대만 엽니다. 실시간 영상 지원 여부는 카메라 연결 방식에 따라 달라요.")
      return
    }
    if(this.tab==="외출설정")add(card,"p","외출 해제는 세대 월패드에서 진행하세요.")
    if(!groups[this.tab].length)add(card,"p","연결된 항목이 없어요. BESTIN 설정과 카드의 groups를 확인하세요.")
    for(const id of groups[this.tab]){
      const s=h.states[id],label=s.attributes.friendly_name||id
      const info=()=>this.dispatchEvent(new CustomEvent("hass-more-info",{bubbles:true,composed:true,detail:{entityId:id}}))
      const door=this.tab==="공동현관"
      const press=(door?s.attributes.device_type==="lobby"&&h.entities?.[id]?.platform==="bestin":this.tab==="E/V"&&s.attributes.device_type!=="lobby")&&id.startsWith("button.")&&s.state!=="unavailable"
      if(door&&!press){add(card,"p",label+" · 사용할 수 없음");continue}
      const act=async()=>{if(confirm(door?"공동현관 ‘"+label+"’을 지금 열까요?":label+" 버튼을 누를까요?"))try{await h.callService("button","press",{entity_id:id})}catch(e){r.querySelector("aside").textContent=e.message}}
      const vehicle=this.tab==="자동차"&&id.startsWith("event.")&&s.state!=="unavailable"
      const locationText=vehicle?iparkLocation(s.attributes.location,s.attributes.event_type):""
      const b=btn(card,locationText?label+" · 위치 "+locationText:label,null,press?(door?"열기":"호출"):h.formatEntityState?.(s)||s.state,press?act:info)
      b.classList.add("row");b.title=id
    }
    btn(card,"스마트홈 2.0 실행",null,"갤탭에서 직접 선택",()=>app(this.tab)).classList.add("row")
    add(card,"small","공식 앱 버튼은 앱만 실행합니다. 공동현관은 BESTIN 버튼이 있을 때만 직접 열 수 있습니다.")
  }
}
if(!customElements.get("ipark-panel"))customElements.define("ipark-panel",IParkPanel)

class IParkEditor extends HTMLElement {
  setConfig(config){this.config=config;this.draw()}
  set hass(hass){this.h=hass;this.draw()}
  draw(){
    if(!this.config||!this.h)return
    const services=Object.keys(this.h.services.notify||{}).filter(s=>s.startsWith("mobile_app_")).sort()
    const available=iparkCameras(this.h,{})
    const key=JSON.stringify([services,this.config.tablet_notify,this.config.cameras,available.map(id=>[id,this.h.states[id].attributes.friendly_name])])
    if(this.key===key)return
    this.key=key
    const label=document.createElement("label")
    label.textContent="스마트홈 2.0을 실행할 Android 기기"
    const select=document.createElement("select")
    select.style.cssText="display:block;width:100%;padding:12px;margin:12px 0"
    select.append(new Option("앱 실행 사용 안 함",""))
    services.forEach(s=>select.append(new Option(s,"notify."+s)))
    select.value=this.config.tablet_notify||""
    select.onchange=()=>{
      this.config={...this.config,tablet_notify:select.value}
      this.dispatchEvent(new CustomEvent("config-changed",{detail:{config:this.config},bubbles:true,composed:true}))
    }
    label.append(select)
    this.replaceChildren(label)
    if(available.length){
      const group=document.createElement("fieldset")
      const legend=document.createElement("legend")
      legend.textContent="표시할 카메라"
      group.append(legend)
      const chosen=new Set(this.config.cameras??available)
      for(const id of available){
        const row=document.createElement("label")
        row.style.cssText="display:block;padding:8px"
        const toggle=document.createElement("input")
        toggle.type="checkbox"
        toggle.checked=chosen.has(id)
        toggle.onchange=()=>{
          if(toggle.checked)chosen.add(id)
          else chosen.delete(id)
          this.config={...this.config,cameras:[...chosen]}
          this.dispatchEvent(new CustomEvent("config-changed",{detail:{config:this.config},bubbles:true,composed:true}))
        }
        row.append(toggle,document.createTextNode(this.h.states[id].attributes.friendly_name||id))
        group.append(row)
      }
      this.append(group)
    }
  }
}
if(!customElements.get("ipark-panel-editor"))customElements.define("ipark-panel-editor",IParkEditor)
window.customCards=window.customCards||[]
if(!window.customCards.some(c=>c.type==="ipark-panel"))window.customCards.push({
  type:"ipark-panel",name:"IPARK Panel",description:"BESTIN 기기와 스마트홈 2.0 앱을 한 카드에서 사용합니다."
})

