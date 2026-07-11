import { Tag } from 'antd'
import { statusName } from '../utils/format'
const colors:Record<string,string>={active:'green',draft:'gold',archived:'default',success:'green',failed:'red'}
export function StatusTag({status}:{status:string}) { return <Tag color={colors[status]}>{statusName[status]||status}</Tag> }

