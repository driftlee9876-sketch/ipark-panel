const assert=require('node:assert/strict')
class Element {
  constructor(){this.style={};this.children=[];this.classList={add(){}}}
  attachShadow(){return this.shadowRoot=new Element()}
  set innerHTML(v){this.children=[]}
  get firstChild(){return this.children[0]}
  append(el){this.children.push(el)}
  setAttribute(){}
  querySelector(){return this}
}
global.HTMLElement=Element
global.document={createElement:()=>new Element()}
global.customElements={get(){},define(name,c){if(name==='ipark-panel')global.Panel=c}}
const made=[]
const helpers={createCardElement(cfg){made.push(cfg);return new Element()}}
global.window={loadCardHelpers:async()=>helpers}
require('../custom_components/ipark_panel/ipark-panel.js')
async function test(){
  const panel=new Panel()
  const h={states:{},entities:{},services:{}}
  for(const [name,platform] of [['a','mjpeg'],['b','onvif'],['old','agent_dvr']]){
    const id='camera.'+name
    h.states[id]={entity_id:id,attributes:{friendly_name:name},state:'idle'}
    h.entities[id]={platform}
  }
  panel.setConfig({});panel.hass=h;panel.tab='카메라'
  await panel.openCamera('camera.old');assert.equal(made.length,0)
  await panel.openCamera('camera.a')
  assert.equal(made[0].camera_view,'live')
  const first=panel.player
  panel.hass={...h};assert.equal(panel.player,first)
  await panel.openCamera('camera.b')
  assert.notEqual(panel.player,first);assert.equal(panel.viewer.children.length,1)
  panel.tab='제어';panel.render();assert.equal(panel.viewer.children.length,0)
  panel.tab='카메라';panel.setConfig({cameras:['camera.a']})
  await panel.openCamera('camera.b');assert.equal(panel.player,null)
  const task=panel.openCamera('camera.a')
  panel.disconnectedCallback();await task
  assert.equal(panel.player,null)
  await panel.openCamera('camera.a')
  h.states['camera.a'].state='unavailable'
  panel.hass=h
  assert.equal(panel.player,null)
  console.log('Camera tests OK')
}
test().catch(e=>{console.error(e);process.exitCode=1})
