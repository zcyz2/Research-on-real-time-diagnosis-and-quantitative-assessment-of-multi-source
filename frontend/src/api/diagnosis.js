import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:3000/api/v1'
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
