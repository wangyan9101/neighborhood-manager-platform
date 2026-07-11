import { useState } from 'react'
import { QueryCache, QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { App } from 'antd'
import { RouterProvider } from 'react-router-dom'
import { router } from '../routes/router'

export function DataProviders() {
  const { message } = App.useApp()
  const [queryClient] = useState(() => new QueryClient({
    queryCache: new QueryCache({ onError: error => message.error(error.message || '数据加载失败') }),
    defaultOptions: { queries: { staleTime: 20_000, retry: 1, refetchOnWindowFocus: false } },
  }))
  return <QueryClientProvider client={queryClient}><RouterProvider router={router}/></QueryClientProvider>
}
