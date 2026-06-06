# 灵山胜境AI数字人导游 - 微信小程序

## 简介

微信小程序是灵山胜境AI数字人导游的游客端应用，提供数字人交互、语音对话、景区导览等功能。

## 功能模块

### 🏠 首页
- 数字人展示区域
- 快捷功能入口
- 热门景点推荐
- 最近对话记录
- 今日故事推荐

### 💬 对话页面
- 文字输入对话
- 语音输入对话
- 数字人实时回复
- 情感状态显示
- 故事卡片展示
- 路线推荐展示

### 🗺️ 景区导览
- 地图展示景点位置
- 景点搜索功能
- 路线推荐
- 景点详情查看
- 导航功能

### 📖 故事详情
- 故事音频播放
- 故事内容展示
- 相关景点推荐
- 相关故事推荐
- 收藏功能

### 👤 个人中心
- 用户信息展示
- 访问统计
- 对话历史
- 收藏管理
- 数字人设置

## 技术栈

- **框架**: 微信小程序原生开发
- **数字人**: Live2D Cubism SDK (WebView集成)
- **音频**: 微信录音API + 音频播放API
- **地图**: 微信小程序地图组件

## 项目结构

```
miniprogram/
├── pages/
│   ├── index/              # 首页
│   │   ├── index.wxml
│   │   ├── index.wxss
│   │   ├── index.js
│   │   └── index.json
│   ├── chat/               # 对话页面
│   │   ├── chat.wxml
│   │   ├── chat.wxss
│   │   ├── chat.js
│   │   └── chat.json
│   ├── map/                # 景区导览
│   │   ├── map.wxml
│   │   ├── map.wxss
│   │   ├── map.js
│   │   └── map.json
│   ├── story/              # 故事详情
│   │   ├── story.wxml
│   │   ├── story.wxss
│   │   ├── story.js
│   │   └── story.json
│   └── profile/            # 个人中心
│       ├── profile.wxml
│       ├── profile.wxss
│       ├── profile.js
│       └── profile.json
├── components/             # 自定义组件
├── utils/                  # 工具函数
├── assets/                 # 资源文件
│   ├── images/            # 图片资源
│   ├── icons/             # 图标资源
│   ├── animations/        # 动画资源
│   └── audio/             # 音频资源
├── app.js                  # 应用入口
├── app.json                # 应用配置
├── app.wxss                # 全局样式
├── project.config.json     # 项目配置
└── sitemap.json            # 站点地图
```

## 快速开始

### 1. 环境准备

- 下载并安装[微信开发者工具](https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html)
- 注册微信小程序账号，获取AppID

### 2. 导入项目

1. 打开微信开发者工具
2. 选择"导入项目"
3. 选择 `miniprogram` 目录
4. 填入AppID
5. 点击"导入"

### 3. 配置后端地址

编辑 `app.js` 文件，修改 `apiBaseUrl` 为你的后端服务地址：

```javascript
globalData: {
  apiBaseUrl: 'http://your-server-ip:8000'
}
```

### 4. 编译运行

1. 点击"编译"按钮
2. 在模拟器中预览效果
3. 点击"预览"生成二维码，在真机上测试

## 开发指南

### 添加新页面

1. 在 `pages` 目录下创建新页面文件夹
2. 创建 `.wxml`、`.wxss`、`.js`、`.json` 四个文件
3. 在 `app.json` 中注册页面路径

### 添加新组件

1. 在 `components` 目录下创建新组件文件夹
2. 创建 `.wxml`、`.wxss`、`.js`、`.json` 四个文件
3. 在需要使用的页面 `.json` 中引入组件

### 调用后端API

使用 `app.request()` 方法调用后端API：

```javascript
const app = getApp();

app.request({
  url: '/api/chat/text',
  method: 'POST',
  data: {
    message: '你好',
    user_id: app.globalData.userId
  }
}).then(data => {
  console.log('响应数据:', data);
}).catch(err => {
  console.error('请求失败:', err);
});
```

### 录音功能

使用微信录音API：

```javascript
const recorderManager = wx.getRecorderManager();

// 开始录音
recorderManager.start({
  format: 'pcm',
  sampleRate: 16000,
  numberOfChannels: 1
});

// 停止录音
recorderManager.stop();

// 监听录音结束
recorderManager.onStop((res) => {
  console.log('录音文件:', res.tempFilePath);
});
```

### 音频播放

使用微信音频播放API：

```javascript
const innerAudioContext = wx.createInnerAudioContext();

innerAudioContext.src = '音频URL';
innerAudioContext.play();

innerAudioContext.onTimeUpdate(() => {
  console.log('当前时间:', innerAudioContext.currentTime);
});

innerAudioContext.onEnded(() => {
  console.log('播放结束');
});
```

## 注意事项

### 1. 域名配置

在微信公众平台配置合法域名：
- request合法域名：你的后端服务域名
- uploadFile合法域名：你的后端服务域名
- downloadFile合法域名：你的CDN域名

### 2. 权限配置

需要申请以下权限：
- 录音权限（scope.record）
- 位置权限（scope.userLocation）
- 用户信息权限（scope.userInfo）

### 3. 包大小限制

- 主包大小限制：2MB
- 总包大小限制：20MB
- 建议使用分包加载

### 4. 性能优化

- 图片资源压缩
- 使用CDN托管静态资源
- 合理使用缓存
- 避免频繁setData

## 常见问题

### Q: 如何获取AppID？
A: 登录微信公众平台，在"开发"->"开发管理"->"开发设置"中获取。

### Q: 如何配置合法域名？
A: 登录微信公众平台，在"开发"->"开发管理"->"服务器域名"中配置。

### Q: 如何在真机上调试？
A: 点击"预览"生成二维码，使用微信扫码即可在真机上预览。

### Q: 如何发布小程序？
A: 点击"上传"按钮，填写版本号和描述，然后在微信公众平台提交审核。

## 更新日志

### v1.0.0 (2026-06-06)
- 初始版本
- 基础对话功能
- 语音交互功能
- 景区导览功能
- 故事播放功能
- 个人中心功能
