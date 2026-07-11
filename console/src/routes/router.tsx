import { createBrowserRouter, Navigate } from 'react-router-dom'
import { LoginPage } from '../pages/LoginPage'
import { DashboardPage } from '../pages/DashboardPage'
import { GameDataPage } from '../pages/GameDataPage'
import { GameDataDetailPage } from '../pages/GameDataDetailPage'
import { GameAssetsPage } from '../pages/GameAssetsPage'
import { GameAssetDetailPage } from '../pages/GameAssetDetailPage'
import { UploadRecordsPage } from '../pages/UploadRecordsPage'
import { SettingsPage } from '../pages/SettingsPage'
import { NotFoundPage } from '../pages/NotFoundPage'
import { ProtectedRoute } from './ProtectedRoute'

export const router = createBrowserRouter([
  { path:'/login', element:<LoginPage/> },
  { element:<ProtectedRoute/>, children:[
    { path:'/', element:<Navigate to="/dashboard" replace/> }, { path:'/dashboard', element:<DashboardPage/> },
    { path:'/game-data', element:<GameDataPage/> }, { path:'/game-data/:id', element:<GameDataDetailPage/> },
    { path:'/game-assets', element:<GameAssetsPage/> }, { path:'/game-assets/:id', element:<GameAssetDetailPage/> },
    { path:'/upload-records', element:<UploadRecordsPage/> }, { path:'/settings', element:<SettingsPage/> },
  ]}, { path:'*', element:<NotFoundPage/> }
])
