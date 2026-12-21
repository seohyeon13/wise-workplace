<script setup>
import {ref,computed} from 'vue'
import {api} from './api'
import './titleScreen.css'
import './roles.css'

const emit=defineEmits(['done'])
const mode=ref('login')        // login | signup
const role=ref('trainee')      // manager | trainee
const form=ref({username:'',password:'',confirm:'',name:'',company:'',code:''})
const error=ref(''),busy=ref(false)
const title=computed(()=>mode.value==='login'?'로그인':role.value==='manager'?'관리자 회원가입':'교육생 회원가입')

function switchMode(next){mode.value=next;error.value=''}
function check(){
  const f=form.value
  if(!/^[A-Za-z0-9_.-]{4,30}$/.test(f.username))return '아이디는 영문, 숫자, _ . - 로 4~30자입니다.'
  if(mode.value==='login')return f.password?'':'비밀번호를 입력해 주세요.'
  if(f.password.length<8)return '비밀번호는 8자 이상입니다.'
  if(f.password!==f.confirm)return '비밀번호 확인이 일치하지 않습니다.'
  if(!f.name.trim())return '이름을 입력해 주세요.'
  if(role.value==='manager'&&!f.company.trim())return '회사명을 입력해 주세요.'
  if(role.value==='trainee'&&!f.code.trim())return '관리자에게 받은 초대코드를 입력해 주세요.'
  return ''
}
async function submit(){
  if(busy.value)return
  error.value=check()
  if(error.value)return
  busy.value=true
  const f=form.value
  try{
    if(mode.value==='login')await api('auth/login',{username:f.username,password:f.password})
    else await api('auth/signup',{role:role.value,username:f.username,password:f.password,name:f.name,
      ...(role.value==='manager'?{company:f.company}:{code:f.code})})
    emit('done')
  }catch(e){error.value=e.message}
  finally{busy.value=false}
}
</script>

<template>
  <main class="factory-title auth-screen">
    <div class="assembly-scene" aria-hidden="true"/>
    <section class="title-content">
      <h1>슬기로운<br>현장생활</h1>
      <p class="auth-lead">안전 관리자는 회사의 교육 유형을 정하고,<br>교육생은 그 유형의 현장 5곳을 점검합니다.</p>
    </section>
    <form class="role-card auth-card" @submit.prevent="submit" novalidate>
      <h2>{{title}}</h2>
      <div v-if="mode==='signup'" class="role-tabs" role="tablist" aria-label="가입 유형">
        <button type="button" role="tab" :aria-selected="role==='trainee'" @click="role='trainee';error=''">교육생</button>
        <button type="button" role="tab" :aria-selected="role==='manager'" @click="role='manager';error=''">안전 관리자</button>
      </div>
      <label>아이디<input v-model.trim="form.username" autocomplete="username" maxlength="30" required></label>
      <label>비밀번호<input v-model="form.password" type="password" :autocomplete="mode==='login'?'current-password':'new-password'" maxlength="128" required></label>
      <template v-if="mode==='signup'">
        <label>비밀번호 확인<input v-model="form.confirm" type="password" autocomplete="new-password" maxlength="128" required></label>
        <label>이름<input v-model="form.name" autocomplete="name" maxlength="40" required></label>
        <label v-if="role==='manager'">회사명<input v-model="form.company" autocomplete="organization" maxlength="60" required></label>
        <label v-else>초대코드<input v-model.trim="form.code" maxlength="12" placeholder="관리자에게 받은 8자리 코드" required></label>
        <p v-if="role==='manager'" class="role-note">가입하면 회사가 만들어지고, 교육생에게 나눠 줄 초대코드가 발급됩니다.</p>
      </template>
      <p v-if="error" class="role-error" role="alert">{{error}}</p>
      <button class="role-primary" type="submit" :disabled="busy">{{busy?'확인 중…':mode==='login'?'로그인':'가입하기'}}</button>
      <p class="auth-switch">
        <template v-if="mode==='login'">처음이신가요? <button type="button" @click="switchMode('signup')">회원가입</button></template>
        <template v-else>이미 계정이 있나요? <button type="button" @click="switchMode('login')">로그인</button></template>
      </p>
    </form>
  </main>
</template>
