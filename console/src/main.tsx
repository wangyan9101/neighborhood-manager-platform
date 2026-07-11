import React from 'react'
import ReactDOM from 'react-dom/client'
import { App as AntApp, ConfigProvider } from 'antd'
import zhCN from 'antd/locale/zh_CN'
import { DataProviders } from './components/DataProviders'
import './styles.css'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode><ConfigProvider locale={zhCN} theme={{ token: { colorPrimary:'#15866f', colorInfo:'#2779c7', borderRadius:8, colorBgLayout:'#f4f7f6' } }}><AntApp><DataProviders/></AntApp></ConfigProvider></React.StrictMode>
)
