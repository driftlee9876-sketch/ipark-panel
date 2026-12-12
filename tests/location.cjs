const assert=require('node:assert/strict')
const vm=require('node:vm')
const src=require('node:fs').readFileSync(require('node:path').join(__dirname,'../custom_components/ipark_panel/ipark-panel.js'),'utf8')
const context={window:{},HTMLElement:class{},customElements:{get:()=>true}}
vm.runInNewContext(src,context)
const loc=context.iparkLocation
assert.equal(loc('異쒖감','exited'),'출차')
assert.equal(loc('�낆감','entered'),'입차 (추정)')
assert.equal(loc('�낆감','exited'),'위치 판독 불가')
assert.equal(loc('�낆감'),'위치 판독 불가')
assert.equal(loc('지하 2층 동문','entered'),'지하 2층 동문')
assert.equal(loc('입차','entered'),'입차')
assert.equal(loc(null,'entered'),'')
