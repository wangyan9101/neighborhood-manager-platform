import { Navigate, Outlet } from 'react-router-dom'
import { auth } from '../api/client'
import { AppLayout } from '../layouts/AppLayout'

export function ProtectedRoute() {
  return auth.get() ? <AppLayout><Outlet/></AppLayout> : <Navigate to="/login" replace/>
}
