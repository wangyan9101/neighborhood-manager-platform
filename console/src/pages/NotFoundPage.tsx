import { Button, Result } from 'antd'
import { useNavigate } from 'react-router-dom'
export function NotFoundPage(){const nav=useNavigate();return <Result status="404" title="404" subTitle="你访问的页面不存在" extra={<Button type="primary" onClick={()=>nav('/dashboard')}>返回仪表盘</Button>}/>}
