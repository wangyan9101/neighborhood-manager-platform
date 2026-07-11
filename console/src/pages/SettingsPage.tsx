import { useQuery } from '@tanstack/react-query'
import { Alert, Card, Descriptions, Skeleton } from 'antd'
import { request } from '../api/client'
import { PageHeader } from '../components/PageHeader'
export function SettingsPage(){const{data,isLoading}=useQuery({queryKey:['environment'],queryFn:()=>request<{app_env:string;database:string;storage:string;max_upload_size_mb:number}>('/settings/environment')});return <><PageHeader title="系统设置" description="当前运行环境的只读信息"/><Alert type="info" showIcon message="MVP 阶段暂不提供在线修改配置" description="请通过后端环境变量调整数据库、存储和上传限制。"/><Card className="section-row" title="环境信息">{isLoading?<Skeleton active/>:<Descriptions column={{xs:1,sm:2}} items={[{label:'运行环境',children:data?.app_env},{label:'数据库',children:data?.database},{label:'文件存储',children:data?.storage},{label:'单文件上限',children:`${data?.max_upload_size_mb} MB`}]}/>}</Card></>}

