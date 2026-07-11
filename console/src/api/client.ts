import type { ApiResponse } from '../types'

export const API_BASE = (import.meta.env.VITE_API_BASE_URL || '/api/v1').replace(/\/$/, '')
const TOKEN_KEY = 'nm_admin_token'
export const auth = { get: () => localStorage.getItem(TOKEN_KEY), set: (token:string) => localStorage.setItem(TOKEN_KEY, token), clear: () => localStorage.removeItem(TOKEN_KEY) }

export class ApiError extends Error { constructor(message:string, public status:number) { super(message) } }

export async function request<T>(path:string, options:RequestInit = {}):Promise<T> {
  const headers = new Headers(options.headers)
  const token = auth.get(); if (token) headers.set('Authorization', `Bearer ${token}`)
  if (options.body && !(options.body instanceof FormData)) headers.set('Content-Type', 'application/json')
  const response = await fetch(`${API_BASE}${path}`, { ...options, headers })
  const payload = await response.json().catch(() => ({ message: '服务器响应格式错误' })) as ApiResponse<T>
  if (!response.ok) { if (response.status === 401) { auth.clear(); if (location.pathname !== '/login') location.assign('/login') } throw new ApiError(payload.message || '请求失败', response.status) }
  return payload.data
}

export function upload<T>(path:string, form:FormData, onProgress:(percent:number)=>void):Promise<T> {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest(); xhr.open('POST', `${API_BASE}${path}`)
    const token = auth.get(); if (token) xhr.setRequestHeader('Authorization', `Bearer ${token}`)
    xhr.upload.onprogress = event => { if (event.lengthComputable) onProgress(Math.round(event.loaded / event.total * 100)) }
    xhr.onerror = () => reject(new ApiError('网络连接失败', 0))
    xhr.onload = () => { let payload:ApiResponse<T>; try { payload = JSON.parse(xhr.responseText) as ApiResponse<T> } catch { reject(new ApiError('服务器响应格式错误', xhr.status)); return } if (xhr.status >= 200 && xhr.status < 300) resolve(payload.data); else reject(new ApiError(payload.message || '上传失败', xhr.status)) }
    xhr.send(form)
  })
}

export async function download(path:string, filename:string) {
  const response = await fetch(`${API_BASE}${path}`, { headers: auth.get() ? { Authorization: `Bearer ${auth.get()}` } : {} })
  if (!response.ok) { const p = await response.json().catch(()=>null); throw new ApiError(p?.message || '下载失败', response.status) }
  const url = URL.createObjectURL(await response.blob()); const a = document.createElement('a'); a.href=url; a.download=filename; a.click(); URL.revokeObjectURL(url)
}
