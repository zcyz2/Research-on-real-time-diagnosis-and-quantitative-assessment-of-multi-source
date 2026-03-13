import axios from 'axios'

// 自动根据当前访问的域名构建 API 地址
const getApiBaseUrl = () => {
  if (import.meta.env.VITE_API_URL) {
    return import.meta.env.VITE_API_URL
  }
  const hostname = window.location.hostname
  const port = 3000
  return `http://${hostname}:${port}/api/v1`
}

const api = axios.create({
  baseURL: getApiBaseUrl(),
  timeout: 60000
})

export const diagnoseImage = async (imageBase64, environment) => {
  const { data } = await api.post('/diagnose', {
    image_base64: imageBase64,
    environment
  })
  return data.data
}

export const getHistory = async () => {
  const { data } = await api.get('/history')
  return data.data
}
