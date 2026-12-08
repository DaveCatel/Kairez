import {defineConfig} from 'vite';
export default defineConfig(({command})=>({base:command==='build'?'/static/build/':'/',publicDir:false,server:{port:5173,proxy:{'/api':{target:'http://127.0.0.1:8000',changeOrigin:false},'/health':'http://127.0.0.1:8000'}},build:{outDir:'dist',emptyOutDir:true}}));
