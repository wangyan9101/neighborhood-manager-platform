import { useState } from 'react'
import { DeleteOutlined, DownloadOutlined, EyeOutlined, PlusOutlined } from '@ant-design/icons'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { App, Button, Card, Input, Modal, Select, Space, Table, Tag, Tooltip } from 'antd'
import { useNavigate } from 'react-router-dom'
import { download, request } from '../api/client'
import { AssetThumbnail } from '../components/AssetThumbnail'
import { AssetUploadModal } from '../components/AssetUploadModal'
import { PageHeader } from '../components/PageHeader'
import type { GameAsset, PageData } from '../types'
import { categoryName, formatBytes, formatTime } from '../utils/format'

export function GameAssetsPage(){
  const[page,setPage]=useState(1),[keyword,setKeyword]=useState(''),[category,setCategory]=useState(''),[tag,setTag]=useState(''),[assetType,setAssetType]=useState(''),[open,setOpen]=useState(false)
  const nav=useNavigate(),qc=useQueryClient(),{message}=App.useApp()
  const q=new URLSearchParams({page:String(page),page_size:'20',...(keyword&&{keyword}),...(category&&{category}),...(tag&&{tag}),...(assetType&&{asset_type:assetType})})
  const{data,isLoading}=useQuery({queryKey:['assets',q.toString()],queryFn:()=>request<PageData<GameAsset>>(`/game-assets?${q}`)})
  const refresh=()=>qc.invalidateQueries({queryKey:['assets']})
  const remove=(x:GameAsset)=>Modal.confirm({title:'确认删除资源？',content:'数据库记录和后端文件会同步删除，操作不可恢复。',okButtonProps:{danger:true},onOk:async()=>{await request(`/game-assets/${x.id}`,{method:'DELETE'});message.success('已删除');refresh()}})
  const columns=[
    {title:'名称 / Key',render:(_:unknown,x:GameAsset)=><div className="asset-name-cell">{x.asset_type==='image'&&<AssetThumbnail id={x.id} name={x.name}/>}<div><a onClick={()=>nav(`/game-assets/${x.id}`)}>{x.name}</a><div className="muted mono">{x.key}</div></div></div>},
    {title:'类型',dataIndex:'asset_type',render:(v:string)=><Tag color="cyan">{categoryName[v]||v}</Tag>},{title:'分类',dataIndex:'category'},{title:'版本',dataIndex:'version'},
    {title:'标签',dataIndex:'tags',render:(tags:string[])=>tags.slice(0,2).map(t=><Tag key={t}>{t}</Tag>)},{title:'大小',dataIndex:'file_size',render:formatBytes},{title:'上传时间',dataIndex:'created_at',render:formatTime},
    {title:'操作',fixed:'right' as const,render:(_:unknown,x:GameAsset)=><Space><Tooltip title="查看 / 预览"><Button type="text" icon={<EyeOutlined/>} onClick={()=>nav(`/game-assets/${x.id}`)}/></Tooltip><Tooltip title="下载"><Button type="text" icon={<DownloadOutlined/>} onClick={()=>download(`/game-assets/${x.id}/download`,x.original_filename).catch(e=>message.error(e.message))}/></Tooltip><Tooltip title="删除"><Button type="text" danger icon={<DeleteOutlined/>} onClick={()=>remove(x)}/></Tooltip></Space>}
  ]
  return <><PageHeader title="游戏资源" description="管理图片、音频、配置与归档文件" extra={<Button type="primary" icon={<PlusOutlined/>} onClick={()=>setOpen(true)}>上传资源</Button>}/><Card><div className="filters"><Input.Search placeholder="搜索名称、Key 或说明" allowClear onSearch={v=>{setKeyword(v);setPage(1)}}/><Input placeholder="分类筛选" allowClear value={category} onChange={e=>{setCategory(e.target.value);setPage(1)}}/><Input placeholder="标签筛选" allowClear value={tag} onChange={e=>{setTag(e.target.value);setPage(1)}}/><Select placeholder="全部类型" allowClear value={assetType||undefined} onChange={v=>{setAssetType(v||'');setPage(1)}} options={['image','audio','config','archive','other'].map(value=>({value,label:categoryName[value]}))}/></div><Table rowKey="id" loading={isLoading} dataSource={data?.items} scroll={{x:1150}} pagination={{current:page,pageSize:20,total:data?.total,onChange:setPage,showTotal:t=>`共 ${t} 条`}} columns={columns}/></Card><AssetUploadModal open={open} onClose={()=>setOpen(false)} onSuccess={refresh}/></>
}
