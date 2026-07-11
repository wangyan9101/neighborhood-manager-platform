import dayjs from 'dayjs'
export const formatBytes = (value:number) => { if (!value) return '0 B'; const units=['B','KB','MB','GB']; const i=Math.min(Math.floor(Math.log(value)/Math.log(1024)),3); return `${(value/1024**i).toFixed(i ? 1 : 0)} ${units[i]}` }
export const formatTime = (value:string) => dayjs(value).format('YYYY-MM-DD HH:mm')
export const categoryName:Record<string,string> = {facility:'设施配置',event:'事件配置',balance:'数值平衡',system:'系统配置',localization:'本地化',image:'图片',audio:'音频',config:'配置',archive:'压缩包',other:'其他'}
export const statusName:Record<string,string> = {draft:'草稿',active:'生效',archived:'已归档',success:'成功',failed:'失败'}
