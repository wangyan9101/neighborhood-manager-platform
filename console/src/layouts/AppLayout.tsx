import { useState, type ReactNode } from 'react'
import { BarChartOutlined, CloudUploadOutlined, DatabaseOutlined, FileOutlined, LogoutOutlined, MenuFoldOutlined, MenuUnfoldOutlined, SettingOutlined } from '@ant-design/icons'
import { Avatar, Breadcrumb, Button, Drawer, Dropdown, Layout, Menu, Space, Typography } from 'antd'
import { useLocation, useNavigate } from 'react-router-dom'
import { auth } from '../api/client'
const { Header, Sider, Content } = Layout
const items=[{key:'/dashboard',icon:<BarChartOutlined/>,label:'仪表盘'},{key:'/game-data',icon:<DatabaseOutlined/>,label:'游戏数据'},{key:'/game-assets',icon:<FileOutlined/>,label:'游戏资源'},{key:'/upload-records',icon:<CloudUploadOutlined/>,label:'上传记录'},{key:'/settings',icon:<SettingOutlined/>,label:'系统设置'}]
const names:Record<string,string>={dashboard:'仪表盘','game-data':'游戏数据','game-assets':'游戏资源','upload-records':'上传记录',settings:'系统设置'}
export function AppLayout({children}:{children:ReactNode}) {
  const [collapsed,setCollapsed]=useState(false); const [mobile,setMobile]=useState(false); const nav=useNavigate(); const loc=useLocation()
  const menu=<Menu theme="dark" mode="inline" selectedKeys={[`/${loc.pathname.split('/')[1]}`]} items={items} onClick={({key})=>{nav(key);setMobile(false)}}/>
  const crumbs=loc.pathname.split('/').filter(Boolean).map((part,i,all)=>({title:i===0?(names[part]||part):(all[0]==='game-data'?'数据详情':'资源详情')}))
  const logout=()=>{auth.clear();nav('/login',{replace:true})}
  return <Layout className="app-shell">
    <Sider className="desktop-sider" collapsible collapsed={collapsed} trigger={null} width={224}><div className="brand"><span className="brand-mark">邻</span>{!collapsed&&<span>小区经理</span>}</div>{menu}</Sider>
    <Drawer className="mobile-drawer" placement="left" open={mobile} onClose={()=>setMobile(false)} styles={{body:{padding:0,background:'#11352f'}}} width={224}><div className="brand"><span className="brand-mark">邻</span><span>小区经理</span></div>{menu}</Drawer>
    <Layout><Header className="topbar"><Button type="text" className="desktop-toggle" icon={collapsed?<MenuUnfoldOutlined/>:<MenuFoldOutlined/>} onClick={()=>setCollapsed(!collapsed)}/><Button type="text" className="mobile-toggle" icon={<MenuUnfoldOutlined/>} onClick={()=>setMobile(true)}/><Typography.Text className="top-title">游戏数据与资源管理平台</Typography.Text><Dropdown menu={{items:[{key:'logout',icon:<LogoutOutlined/>,label:'退出登录',onClick:logout}]}}><Space className="account"><Avatar size="small">管</Avatar><span>管理员</span></Space></Dropdown></Header>
    <Content className="main-content"><Breadcrumb items={crumbs} className="breadcrumb"/>{children}</Content></Layout>
  </Layout>
}

