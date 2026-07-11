import { useState } from 'react'
import { Form, Input, Modal, Progress, Select, Upload, App } from 'antd'
import { InboxOutlined } from '@ant-design/icons'
import { upload } from '../api/client'
import type { GameData } from '../types'
export function DataUploadModal({open,onClose,onSuccess}:{open:boolean;onClose:()=>void;onSuccess:()=>void}) {
  const [form]=Form.useForm(); const [file,setFile]=useState<File>(); const [loading,setLoading]=useState(false); const [progress,setProgress]=useState(0); const {message}=App.useApp()
  const reset=()=>{form.resetFields();setFile(undefined);setProgress(0)}
  const close=()=>{if(loading)return;reset();onClose()}
  const submit=async()=>{try{const values=await form.validateFields();if(!file){message.error('请选择文件');return}setLoading(true);const fd=new FormData();fd.append('file',file);Object.entries(values).forEach(([k,v])=>fd.append(k,String(v??'')));await upload<GameData>('/game-data/upload',fd,setProgress);message.success('游戏数据上传成功');reset();onClose();onSuccess()}catch(e){if(e instanceof Error && !('errorFields' in e))message.error(e.message)}finally{setLoading(false)}}
  return <Modal title="上传游戏数据" open={open} onCancel={close} onOk={submit} confirmLoading={loading} okText="上传" destroyOnClose>
    <Form form={form} layout="vertical"><Form.Item label="文件" required><Upload.Dragger accept=".json,.csv" maxCount={1} beforeUpload={f=>{setFile(f);return false}} onRemove={()=>{setFile(undefined)}} fileList={file?[file as never]:[]}><p className="ant-upload-drag-icon"><InboxOutlined/></p><p>拖拽或点击选择 JSON / CSV 文件</p></Upload.Dragger></Form.Item>
    {loading&&<Progress percent={progress} size="small"/>}<Form.Item name="key" label="Key" rules={[{required:true,message:'请输入 key'},{pattern:/^[a-zA-Z0-9._-]+$/,message:'仅支持字母、数字、点、下划线和短横线'}]}><Input placeholder="facility.elevator"/></Form.Item><Form.Item name="name" label="名称" rules={[{required:true,message:'请输入名称'}]}><Input/></Form.Item><Form.Item name="category" label="分类" rules={[{required:true,message:'请选择分类'}]}><Select options={[['facility','设施配置'],['event','事件配置'],['balance','数值平衡'],['system','系统配置'],['localization','本地化']].map(([value,label])=>({value,label}))}/></Form.Item><Form.Item name="version" label="版本" rules={[{required:true,message:'请输入版本'}]}><Input placeholder="1.0.0"/></Form.Item><Form.Item name="description" label="说明"><Input.TextArea rows={3}/></Form.Item></Form>
  </Modal>
}
