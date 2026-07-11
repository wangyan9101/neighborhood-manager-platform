import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Card, Select, Table, Tag, Typography } from 'antd'
import { request } from '../api/client'
import { PageHeader } from '../components/PageHeader'
import { StatusTag } from '../components/StatusTag'
import type { PageData, UploadRecord } from '../types'
import { formatBytes, formatTime } from '../utils/format'
export function UploadRecordsPage(){const[page,setPage]=useState(1);const[result,setResult]=useState<string>();const q=new URLSearchParams({page:String(page),page_size:'20',...(result&&{result})});const{data,isLoading}=useQuery({queryKey:['records',q.toString()],queryFn:()=>request<PageData<UploadRecord>>(`/upload-records?${q}`)});return <><PageHeader title="上传记录" description="追踪成功和失败的文件上传操作"/><Card><div className="filters compact"><Select placeholder="全部结果" allowClear value={result} onChange={v=>{setResult(v);setPage(1)}} options={[{value:'success',label:'成功'},{value:'failed',label:'失败'}]}/></div><Table rowKey="id" loading={isLoading} dataSource={data?.items} scroll={{x:850}} pagination={{current:page,pageSize:20,total:data?.total,onChange:setPage}} columns={[{title:'文件名',dataIndex:'filename'},{title:'对象',dataIndex:'object_type',render:v=><Tag>{v==='game_data'?'游戏数据':'游戏资源'}</Tag>},{title:'大小',dataIndex:'file_size',render:formatBytes},{title:'结果',dataIndex:'result',render:v=><StatusTag status={v}/>},{title:'错误信息',dataIndex:'error_message',render:v=><Typography.Text type="danger">{v||'—'}</Typography.Text>},{title:'操作管理员',dataIndex:'operator'},{title:'操作时间',dataIndex:'created_at',render:formatTime}]}/></Card></>}

