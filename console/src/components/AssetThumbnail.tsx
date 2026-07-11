import { useEffect, useState } from 'react'
import { FileImageOutlined } from '@ant-design/icons'
import { API_BASE, auth } from '../api/client'
import './AssetThumbnail.css'

export function AssetThumbnail({id,name}:{id:number;name:string}) {
  const [url,setUrl]=useState('')
  useEffect(()=>{let objectUrl='';fetch(`${API_BASE}/game-assets/${id}/preview`,{headers:{Authorization:`Bearer ${auth.get()}`}}).then(r=>r.ok?r.blob():Promise.reject()).then(blob=>{objectUrl=URL.createObjectURL(blob);setUrl(objectUrl)}).catch(()=>undefined);return()=>{if(objectUrl)URL.revokeObjectURL(objectUrl)}},[id])
  return url?<img className="asset-thumb" src={url} alt={name}/>:<span className="asset-thumb fallback"><FileImageOutlined/></span>
}
