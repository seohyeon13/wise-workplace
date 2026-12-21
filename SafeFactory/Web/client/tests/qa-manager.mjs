import assert from 'node:assert/strict'
import {randomUUID} from 'node:crypto'

// Exercise the same login requirement as the published app on a private test server.
export async function prepareManager(ctx, root){
  assert.match(root,/^http:\/\/127\.0\.0\.1:879[1-9]$/)
  const session=await (await ctx.request.get(root+'/api/session')).json()
  if(session.user){
    assert.equal(session.user.role,'manager')
    return
  }
  const post=async (path,data,csrf)=>{
    const result=await ctx.request.post(root+'/api/'+path,{headers:{'X-CSRFToken':csrf},data})
    assert.ok(result.ok(),path+' failed with '+result.status())
    return result.json()
  }
  const account=await post('auth/signup',{role:'manager',username:'qa_'+randomUUID().slice(0,12),
    password:randomUUID(),name:'테스트 관리자',company:'교육 검증'},session.csrf)
  await post('company/types',{types:Object.keys(session.catalogue.types)},account.csrf)
}
