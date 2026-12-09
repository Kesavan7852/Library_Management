import axios from 'axios';
export const api = axios.create({baseURL:import.meta.env.VITE_DJANGO_API_URL || 'http://127.0.0.1:8000/api'});
export const aiApi = axios.create({baseURL:import.meta.env.VITE_AI_API_URL || 'http://127.0.0.1:8001'});
api.interceptors.request.use(config=>{const token=localStorage.getItem('library_access');if(token)config.headers.Authorization=`Bearer ${token}`;return config;});
export const rows = data => Array.isArray(data)?data:(data?.results||[]);
export const message = e => {const d=e?.response?.data;if(!d)return e.message||'Request failed';if(d.detail)return d.detail;return Object.entries(d).map(([k,v])=>`${k}: ${Array.isArray(v)?v.join(', '):v}`).join(' | ');};
export async function signIn(username,password){const {data}=await api.post('/token/',{username,password});localStorage.setItem('library_access',data.access);if(data.refresh)localStorage.setItem('library_refresh',data.refresh);}
