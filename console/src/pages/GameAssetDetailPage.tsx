import { ArrowLeftOutlined, DownloadOutlined } from '@ant-design/icons'
import { useQuery } from '@tanstack/react-query'
import { Button, Card, Descriptions, Skeleton, Space, Tag, Typography } from 'antd'
import { useNavigate, useParams } from 'react-router-dom'
import { download, request } from '../api/client'
import { AssetPreview } from '../components/AssetPreview'
import { PageHeader } from '../components/PageHeader'
import type { GameAsset } from '../types'
import { categoryName, formatBytes, formatTime } from '../utils/format'
export function GameAssetDetailPage(){const{id}=useParams();const nav=useNavigate();const{data,isLoading}=useQuery({queryKey:['asset-detail',id],queryFn:()=>request<GameAsset>(`/game-assets/${id}`)});if(isLoading)return <Skeleton active/>;if(!data)return null;return <><PageHeader title={data.name} description={data.key} extra={<Space><Button icon={<ArrowLeftOutlined/>} onClick={()=>nav('/game-assets')}>返回</Button><Button type="primary" icon={<DownloadOutlined/>} onClick={()=>download(`/game-assets/${id}/download`,data.original_filename)}>下载原文件</Button></Space>}/><Card title="资源预览"><AssetPreview asset={data}/></Card><Card title="文件信息" className="section-row"><Descriptions column={{xs:1,sm:2,lg:3}} items={[{label:'资源类型',children:categoryName[data.asset_type]||data.asset_type},{label:'分类',children:data.category},{label:'版本',children:data.version},{label:'原始文件名',children:data.original_filename},{label:'MIME',children:data.mime_type},{label:'大小',children:formatBytes(data.file_size)},{label:'上传时间',children:formatTime(data.created_at)},{label:'标签',span:2,children:data.tags.map(t=><Tag key={t}>{t}</Tag>)},{label:'SHA-256',span:3,children:<Typography.Text className="mono" copyable>{data.sha256}</Typography.Text>},{label:'说明',span:3,children:data.description||'—'}]}/></Card></>}

