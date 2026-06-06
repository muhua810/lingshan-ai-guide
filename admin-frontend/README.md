# 灵山胜境AI数字人导游 - 管理后台

## 简介

管理后台是灵山胜境AI数字人导游的管理端应用，提供数据大屏、知识库管理、数字人配置等功能。

## 功能模块

### 📊 数据大屏
- 实时访问统计
- 情感分布分析
- 热门问题TOP10
- 热门景点TOP10
- 实时对话监控

### 📚 知识库管理
- 文档管理（上传、查看、删除）
- 问答对管理（添加、编辑、删除、批量导入）
- 知识图谱可视化

### 📍 景点管理
- 景点列表
- 景点详情编辑
- 景点分类管理

### 📖 故事管理
- 故事列表
- 故事内容编辑
- 故事分类管理

### 🤖 数字人配置
- 配置列表管理
- 性格设置
- 语音配置
- 外观配置

### 👥 用户管理
- 用户列表
- 用户画像查看
- 用户行为分析

### 📈 数据分析
- 满意度分析
- 情感趋势分析
- 消费行为分析

## 技术栈

- **框架**: Vue.js 3
- **UI组件**: Element Plus
- **图表**: ECharts
- **状态管理**: Pinia
- **路由**: Vue Router
- **构建工具**: Vite
- **HTTP客户端**: Axios

## 项目结构

```
admin-frontend/
├── src/
│   ├── api/                # API接口
│   │   └── index.js
│   ├── assets/             # 资源文件
│   │   ├── icons/
│   │   ├── images/
│   │   └── styles/
│   │       ├── main.scss
│   │       └── _variables.scss
│   ├── components/         # 公共组件
│   ├── layouts/            # 布局组件
│   │   └── MainLayout.vue
│   ├── router/             # 路由配置
│   │   └── index.js
│   ├── store/              # 状态管理
│   │   └── index.js
│   ├── views/              # 页面组件
│   │   ├── dashboard/
│   │   ├── knowledge/
│   │   ├── attractions/
│   │   ├── stories/
│   │   ├── digital-human/
│   │   ├── users/
│   │   └── analytics/
│   ├── App.vue
│   └── main.js
├── public/
├── index.html
├── package.json
├── vite.config.js
└── README.md
```

## 快速开始

### 1. 安装依赖

```bash
cd admin-frontend
npm install
```

### 2. 配置后端地址

编辑 `vite.config.js` 文件，修改代理配置：

```javascript
server: {
  proxy: {
    '/api': {
      target: 'http://your-server-ip:8000',
      changeOrigin: true
    }
  }
}
```

### 3. 启动开发服务器

```bash
npm run dev
```

访问 http://localhost:3000

### 4. 构建生产版本

```bash
npm run build
```

## 默认账号

- 用户名：admin
- 密码：admin123

## 页面说明

### 数据大屏 (/dashboard)
展示系统运行的核心指标，包括：
- 今日访问量
- 总对话数
- 平均满意度
- 总用户数
- 访问趋势图表
- 情感分布饼图
- 热门问题排行
- 热门景点排行
- 实时对话监控

### 文档管理 (/knowledge/documents)
管理知识库中的文档：
- 上传文档（支持txt、pdf、docx、md格式）
- 查看文档详情
- 删除文档
- 按分类筛选
- 搜索文档

### 问答对管理 (/knowledge/qa-pairs)
管理知识库中的问答对：
- 添加问答对
- 编辑问答对
- 删除问答对
- 批量导入
- 按分类筛选
- 搜索问答对

### 知识图谱 (/knowledge/graph)
可视化展示景区知识关系网络：
- 力导向图布局
- 圆形布局
- 节点缩放
- 节点和关系列表

### 数字人配置 (/digital-human)
管理数字人的各项配置：
- 配置列表管理
- 性格设置（活泼/知性/幽默/温柔）
- 语音配置（语音/语速/音调）
- 外观配置（服装/发型/配饰）
- 语音测试
- 效果预览

## 开发指南

### 添加新页面

1. 在 `src/views` 目录下创建新页面组件
2. 在 `src/router/index.js` 中添加路由配置
3. 在 `src/layouts/MainLayout.vue` 中添加菜单项

### 添加新API

在 `src/api/index.js` 中添加新的API接口：

```javascript
export const newApi = {
  list: (params) => api.get('/new', { params }),
  get: (id) => api.get(`/new/${id}`),
  create: (data) => api.post('/new', data),
  update: (id, data) => api.put(`/new/${id}`, data),
  delete: (id) => api.delete(`/new/${id}`)
}
```

### 添加新图表

使用 ECharts 和 vue-echarts：

```vue
<template>
  <v-chart :option="chartOption" autoresize />
</template>

<script setup>
import { computed } from 'vue'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { LineChart } from 'echarts/charts'
import VChart from 'vue-echarts'

use([CanvasRenderer, LineChart])

const chartOption = computed(() => ({
  // ECharts配置
}))
</script>
```

## 常见问题

### Q: 如何修改端口？
A: 编辑 `vite.config.js` 文件，修改 `server.port` 配置。

### Q: 如何配置HTTPS？
A: 在 `vite.config.js` 中添加 `server.https` 配置。

### Q: 如何部署到生产环境？
A: 运行 `npm run build`，将 `dist` 目录部署到Web服务器。

## 更新日志

### v1.0.0 (2026-06-06)
- 初始版本
- 数据大屏功能
- 知识库管理功能
- 数字人配置功能
- 景点管理功能
- 故事管理功能
